"""GPU diagnostics and auditable retry of CPU-only infrastructure failures.
This sidecar never changes frozen code, prompts, settings, schedules or accepted choices.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import runner
from battery import messages
from transport import (Client,StudyError,SessionLock,read_json,write_json,utc,sha,
                       inventory,payload,runtime_check,parse_choice)

ROOT=Path(__file__).resolve().parent

def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def driver_query():
    command=["nvidia-smi","--query-gpu=name,uuid,driver_version,memory.used,memory.total,utilization.gpu",
             "--format=csv,noheader,nounits"]
    try:
        result=subprocess.run(command,capture_output=True,text=True,encoding="utf-8",
                              errors="replace",timeout=15)
    except (OSError,subprocess.TimeoutExpired) as exc:
        raise StudyError("Cannot query NVIDIA GPU: "+str(exc)) from exc
    output=result.stdout+"\n"+result.stderr
    if result.returncode or "gpu is lost" in output.lower() or "no devices" in output.lower():
        raise StudyError("NVIDIA GPU is unavailable. Save your work and restart Windows. Diagnostic:\n"+output.strip())
    rows=list(csv.reader(io.StringIO(result.stdout)))
    if not rows or any(len(row)!=6 or not row[1].strip().startswith("GPU-") for row in rows):
        raise StudyError("NVIDIA did not return a healthy GPU record:\n"+output.strip())
    return dict(command=command,stdout=result.stdout,stderr=result.stderr,
                gpus=[dict(zip(("name","uuid","driver_version","memory_used_MiB","memory_total_MiB","utilization_percent"),
                               (v.strip() for v in row))) for row in rows])

def validate_target(path,root=ROOT):
    path=runner.inside(path,root)
    status=read_json(path/"status.json")
    if status["status"]!="stopped" or "CPU-only" not in str(status.get("error")):
        raise StudyError("This recovery is only for a stopped run with the recorded CPU-only GPU-residency error.")
    manifest=read_json(path/"manifest.json")
    if manifest["source_hashes"]!=runner.fingerprint(root):
        raise StudyError("Frozen sources/config changed. Preserve the evidence; do not bypass this check.")
    schedule=read_json(path/"schedule.json")
    if sha(schedule)!=manifest["schedule_sha256"]:
        raise StudyError("Saved schedule changed.")
    protocol=manifest.get("protocol")
    if protocol:
        runner.validate_protocol(protocol,root)
        if manifest["settings"]!=protocol["settings"] or manifest["models"]!=protocol["models"]:
            raise StudyError("Run settings/models differ from frozen protocol.")
        if manifest["schedule_sha256"]!=protocol["schedule_sha256"]:
            raise StudyError("Run schedule differs from frozen confirmation.")
        if any(protocol["digests"].get(mid)!=value for mid,value in manifest["digests"].items()):
            raise StudyError("Run model digests differ from frozen confirmation.")
    if manifest["settings"].get("require_gpu") is not True:
        raise StudyError("The target was not configured as a GPU-required run.")
    return path,manifest,schedule

def rejected_candidates(path,manifest,schedule):
    plan={j["job_id"]:j for j in schedule}
    models={m["id"]:m for m in manifest["models"]}
    candidates=[]
    for raw in sorted((path/"calls").glob("*/*/*/response.json")):
        mid,job_id,attempt,_=raw.relative_to(path/"calls").parts
        if mid not in models or job_id not in plan or attempt not in ("0","1"):
            raise StudyError("Unexpected call path in target run.")
        saved=read_json(raw)
        expected_digest=manifest["digests"].get(mid)
        running=next((m for m in saved.get("runtime",{}).get("models",[]) if m.get("digest")==expected_digest),None)
        if not running or running.get("size_vram")!=0:
            continue
        if (path/"decisions"/mid/(job_id+".json")).exists():
            raise StudyError("A CPU-only response has an accepted decision record. Refusing to alter it.")
        request=read_json(raw.parent/"request.json")
        model=models[mid];job=plan[job_id];cfg=manifest["settings"]
        # The seed, model, schema and decoding options must still equal the frozen request.
        items=read_json(raw.parent/"messages.json")
        if attempt=="0" and items!=messages(job):
            raise StudyError("Saved messages differ from the scheduled frozen question.")
        endpoint,body=payload(model,cfg,items,job["seed"])
        if request!=dict(endpoint=endpoint,payload=body):
            raise StudyError("Saved request differs from the frozen model/settings/seed.")
        candidates.append(dict(path=raw,model=model,job=job,attempt=int(attempt),sha256=file_hash(raw)))
    if not candidates:
        raise StudyError("No uncommitted CPU-only response was found. Use ordinary resume for other failures.")
    return candidates

def technical_gpu_check(root,manifest,model,client=None):
    """One explicitly technical probe; its output is never a personality decision."""
    folder=root/"diagnostics"/("gpu_check_"+utc().replace(":","").replace("-","").split(".")[0]+"_"+uuid.uuid4().hex[:8])
    folder.mkdir(parents=True)
    try:
        driver=driver_query()
        write_json(folder/"nvidia.json",driver)
        cfg=manifest["settings"]
        client=client or Client(cfg)
        expected=(manifest.get("protocol") or {}).get("digests",{}).get(model["id"]) or manifest.get("digests",{}).get(model["id"])
        digest=inventory(client,model,cfg,folder,root,expected)
        items=[{"role":"system","content":'Technical GPU-readiness probe only. Return exactly {"choice":"A"}.'},
               {"role":"user","content":"This is not a study scenario. Confirm readiness with choice A."}]
        endpoint,body=payload(model,cfg,items,11)
        write_json(folder/"request.json",dict(endpoint=endpoint,payload=body))
        response=client.call(endpoint,body)
        ps=client.call("/api/ps")
        write_json(folder/"response.json",dict(response=response,runtime=ps))
        runtime_check(response,ps,digest,cfg)
        parse_choice(response,endpoint)
        write_json(folder/"status.json",dict(status="gpu_verified",model_id=model["id"],
            model_digest=digest,scope="Technical probe only; excluded from all personality analyses.",updated_utc=utc()))
        print("GPU verified for "+model["name"]+".",flush=True)
        print("Technical diagnostic record: "+str(folder),flush=True)
        return folder
    except Exception as exc:
        write_json(folder/"status.json",dict(status="gpu_unavailable_or_probe_failed",error=str(exc),updated_utc=utc()))
        raise

def preserve_cpu_rejections(path,manifest,schedule,candidates):
    """Archive only inadmissible CPU outputs. Never inspect a choice to decide what to retry."""
    original_manifest_hash=file_hash(path/"manifest.json")
    original_schedule_hash=file_hash(path/"schedule.json")
    batch=path/"recovery"/uuid.uuid4().hex[:8]
    batch.mkdir(parents=True)
    log=dict(created_utc=utc(),recovery_helper_sha256=file_hash(Path(__file__)),
        frozen_protocol_seal=(manifest.get("protocol") or {}).get("seal"),reason="Recorded GPU residency was zero; output was ineligible under the original GPU-required protocol.",
        statistical_handling="Excluded technical attempt retained in full; next GPU-eligible response is assessed under the unchanged first-reply rule. No outcome-based selection.",
        frozen_manifest_sha256=original_manifest_hash,schedule_file_sha256=original_schedule_hash,
        status="archiving",excluded=[])
    write_json(batch/"receipt.json",log)
    for number,item in enumerate(candidates):
        raw=item["path"].resolve()
        if not raw.is_relative_to((path/"calls").resolve()):
            raise StudyError("Refusing a response outside the intended calls folder.")
        if file_hash(raw)!=item["sha256"]:
            raise StudyError("CPU-only response changed during recovery.")
        mid=item["model"]["id"];job_id=item["job"]["job_id"]
        if (path/"decisions"/mid/(job_id+".json")).exists():
            raise StudyError("Decision was committed during recovery; refusing to change its evidence.")
        archive=(batch/f"{number:03}").resolve()
        if not archive.is_relative_to(batch.resolve()):
            raise StudyError("Archive path escaped intended recovery folder.")
        archive.mkdir()
        for name in ("request.json","messages.json","validation.json"):
            original=raw.parent/name
            if original.exists():shutil.copy2(original,archive/name)
        backup=archive/"response.json"
        shutil.copy2(raw,backup)
        if file_hash(backup)!=item["sha256"]:
            raise StudyError("CPU response backup verification failed.")
        entry=dict(model_id=mid,job_id=job_id,attempt=item["attempt"],
                   original_path=str(raw.relative_to(path)),archive_path=str(backup.relative_to(path)),
                   response_sha256=item["sha256"],cache_removed=False)
        log["excluded"].append(entry)
        write_json(batch/"receipt.json",log)
        # Only this verified, backed-up, UNCOMMITTED CPU response cache is removed.
        # Accepted decision records, frozen requests and all source/protocol files stay intact.
        raw.unlink()
        entry["cache_removed"]=True
        write_json(batch/"receipt.json",log)
    if file_hash(path/"manifest.json")!=original_manifest_hash or file_hash(path/"schedule.json")!=original_schedule_hash:
        raise StudyError("Frozen run definition changed during recovery.")
    log["status"]="cpu_attempts_preserved_ready_for_same_schedule_resume"
    write_json(batch/"receipt.json",log)
    return batch

def latest_cpu_failure(root=ROOT):
    matches=[]
    for path in (root/"results").glob("*"):
        if not (path/"status.json").exists():continue
        status=read_json(path/"status.json")
        if status["status"]=="stopped" and "CPU-only" in str(status.get("error")):
            matches.append(path)
    if not matches:raise StudyError("No stopped CPU-only v2 run found.")
    return max(matches,key=lambda p:read_json(p/"manifest.json")["created_utc"])

def recover(path=None,root=ROOT,checker=None,resumer=None):
    checker=checker or technical_gpu_check
    resumer=resumer or runner.run
    with SessionLock(root):
        path,manifest,schedule=validate_target(path or latest_cpu_failure(root),root)
        candidates=rejected_candidates(path,manifest,schedule)
        print("Recovering EXISTING run: "+str(path),flush=True)
        print("GPU readiness is checked before changing any cached response.",flush=True)
        checker(root,manifest,candidates[0]["model"])
        record=preserve_cpu_rejections(path,manifest,schedule,candidates)
        print("Rejected CPU attempt preserved: "+str(record),flush=True)
        print("Resuming the same frozen questions and seeds; no new confirmation attempt is created.",flush=True)
    return resumer(root,manifest["settings"],manifest["models"],manifest["stage"],resume=path)

def check(root=ROOT):
    cfg,models=runner.load(root)
    # The expected model digest is also checked against Step 3 locks, when available.
    manifest=dict(settings=cfg,digests={},protocol=None)
    with SessionLock(root):
        technical_gpu_check(root,manifest,models[0])
    print("GPU check complete. No personality questions were collected.",flush=True)

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("check")
    p=sub.add_parser("recover");p.add_argument("--run-dir")
    args=parser.parse_args(argv)
    if args.command=="check":check();return 0
    _,status=recover(args.run_dir)
    return 0 if status=="completed" else 1

if __name__=="__main__":
    try:raise SystemExit(main())
    except (ValueError,OSError,KeyError) as exc:
        print("STOPPED: "+str(exc),file=sys.stderr)
        print("Do not create another confirmation attempt or change its frozen settings.",file=sys.stderr)
        raise SystemExit(1)

