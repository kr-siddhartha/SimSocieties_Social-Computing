"""Run the v2 development comparison, review, freeze, confirmation and resume."""
import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
from battery import VERSION, cases, jobs, messages
from analysis import report
from transport import (Client, StudyError, SessionLock, read_json, write_json, utc, sha,
                       inventory, check_no_truncation, one_job, records)

ROOT=Path(__file__).resolve().parent

def fingerprint(root=ROOT):
    paths=["runner.py","battery.py","analysis.py","transport.py"]
    paths += [str(p.relative_to(root)).replace("\\","/") for p in sorted((root/"config").glob("*.json"))]
    return {name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in paths}

def load(root=ROOT):
    cfg=read_json(root/"config/settings.json")
    models=read_json(root/"config/models.json")
    for key in ("timeout_seconds","num_ctx","num_predict","base_seed","development_repetitions","confirmation_repetitions","bootstrap_samples"):
        if type(cfg[key]) is not int or cfg[key]<=0: raise StudyError("Invalid positive integer: "+key)
    if cfg["bootstrap_samples"]<1000 or cfg["num_ctx"]<4096 or cfg["num_predict"]<16:
        raise StudyError("Use at least 1000 bootstrap draws, 4096 context and 16 output tokens")
    for key,upper in (("temperature",2),("top_p",1),("repeat_penalty",2)):
        if type(cfg[key]) not in (int,float) or not 0<cfg[key]<=upper: raise StudyError("Invalid "+key)
    if type(cfg["top_k"]) is not int or cfg["top_k"]<0 or type(cfg["require_gpu"]) is not bool:
        raise StudyError("Invalid top_k/require_gpu")
    if cfg["repair_attempts"]!=1: raise StudyError("Exactly one format repair is supported")
    if cfg["development_frames"]!=["clean","reworded"] or cfg["confirmation_frames"]!=["clean","reworded","history"]:
        raise StudyError("Keep the documented frame split; create a new study version for changes")
    if len(models)!=6 or len({m["id"] for m in models})!=6: raise StudyError("Expected six distinct models")
    Client(cfg)
    return cfg,models

def inside(path,root,folder="results"):
    resolved=Path(path).resolve()
    if not resolved.is_relative_to((root/folder).resolve()): raise StudyError("Path outside "+folder)
    return resolved

def latest(root,stage,complete=True,all_six=False):
    paths=sorted((root/"results").glob(stage+"_*"),reverse=True)
    for path in paths:
        if not (path/"manifest.json").exists() or not (path/"status.json").exists(): continue
        status=read_json(path/"status.json")["status"]
        manifest=read_json(path/"manifest.json")
        if complete and status!="completed": continue
        if all_six and len(manifest["models"])!=6: continue
        return path
    raise StudyError("No suitable "+stage+" run found")

def validate_protocol(protocol,root):
    if protocol.get("seal")!=sha({k:v for k,v in protocol.items() if k!="seal"}):
        raise StudyError("Frozen protocol was edited")
    if protocol["source_hashes"]!=fingerprint(root): raise StudyError("Source/config changed after freeze")
    if protocol["confirmation_cases_sha256"]!=sha(cases("confirmation")):
        raise StudyError("Confirmation cases changed")

def freeze(root=ROOT,development="latest"):
    path=latest(root,"development",all_six=True) if development=="latest" else inside(development,root)
    manifest=read_json(path/"manifest.json")
    if read_json(path/"status.json")["status"]!="completed" or read_json(path/"status.json").get("report_status")!="completed" or manifest["stage"]!="development" or len(manifest["models"])!=6:
        raise StudyError("Freeze requires a completed ALL-SIX development comparison. Run launcher 04 first.")
    if manifest["source_hashes"]!=fingerprint(root): raise StudyError("Changed code/config: collect a new documented development run first")
    cfg=manifest["settings"]
    plan=jobs("confirmation",cfg["confirmation_repetitions"],cfg["confirmation_frames"],cfg["base_seed"],("revised",))
    protocol=dict(version=VERSION,created_utc=utc(),source_hashes=fingerprint(root),
        development_path=str(path),development_manifest_sha256=sha(manifest),
        models=manifest["models"],digests=manifest["digests"],settings=cfg,
        selected_variant="revised",selection_policy="Same revised wording across all six; no per-model winner selection.",
        analysis_plan=read_json(root/"config/analysis_plan.json"),
        confirmation_cases_sha256=sha(cases("confirmation")),schedule_sha256=sha(plan),
        expected_per_model=len(plan),
        scope="Directional evidence and explicit diagnostics; no validated personality, practical-size or error-rate pass cutoff.")
    protocol["seal"]=sha(protocol)
    folder=root/"protocols"; folder.mkdir(exist_ok=True)
    dest=folder/("confirmation_"+uuid.uuid4().hex[:12]+".json")
    write_json(dest,protocol)
    (folder/"latest_protocol.txt").write_text(str(dest),encoding="utf-8")
    print("Frozen plan saved: "+str(dest))
    print(f"Same revised prompts for all six. {len(plan)} decisions/model; {6*len(plan)} total.")
    print("No model was contacted. Direction is assessed against zero; practical usefulness and diagnostic flags need review.")
    return dest

def export(path,rows):
    fields=["model_id","model_digest","job_id","task_id","family","domain","frame","prompt_variant","profile",
            "cue","visibility","order","repetition","seed","choice","score","first_valid","valid","repaired","wall_seconds","errors"]
    with (path/"decisions.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for r in rows: writer.writerow({k:json.dumps(r[k]) if k=="errors" else r.get(k) for k in fields})
    by_case={}
    for r in rows:
        key=tuple(r[k] for k in ("model_id","prompt_variant","profile","family","domain","task_id","frame","cue","visibility"))
        acc=by_case.setdefault(key,dict(n=0,valid_first=0,score_sum=0,first_errors=0))
        acc["n"]+=1
        if r["first_valid"]:
            acc["valid_first"]+=1;acc["score_sum"]+=r["score"]
        if not r["first_valid"] or (r["family"] in ("comprehension","control") and r["score"]!=1):
            acc["first_errors"]+=1
    keys=["model_id","prompt_variant","profile","family","domain","task_id","frame","cue","visibility"]
    with (path/"case_diagnostics.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=keys+["scheduled_rows","valid_first","semantic_x_rate","first_error_or_missing"])
        writer.writeheader()
        for key,acc in sorted(by_case.items(),key=lambda item:str(item[0])):
            writer.writerow(dict(zip(keys,key))|dict(scheduled_rows=acc["n"],valid_first=acc["valid_first"],
              semantic_x_rate=acc["score_sum"]/acc["valid_first"] if acc["valid_first"] else None,
              first_error_or_missing=acc["first_errors"]))

def gather(path,models):
    return [r for model in models for r in records(path/"decisions"/model["id"])]

def analyze(path,manifest):
    rows=gather(path,manifest["models"])
    export(path,rows)
    result=report(path,manifest,rows,write_json)
    with (path/"contrasts.csv").open("w",encoding="utf-8",newline="") as stream:
        fields=["model_id","prompt_variant","contrast","effect","ci95_lower","ci95_upper","direction","scenario_cases","sampling_blocks","collapsed_interval"]
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for mid,variants in result["models"].items():
            for variant,m in variants.items():
                for e in m["estimates"]:
                    ci=e["ci95"] or [None,None]
                    writer.writerow(dict(model_id=mid,prompt_variant=variant,contrast=e["name"],effect=e["effect"],
                        ci95_lower=ci[0],ci95_upper=ci[1],direction=e["direction"],scenario_cases=e["scenario_cases"],
                        sampling_blocks=e["sampling_blocks"],collapsed_interval=e["collapsed_interval"]))
    with (path/"revision_comparisons.csv").open("w",encoding="utf-8",newline="") as stream:
        fields=["model_id","contrast","effect","ci95_lower","ci95_upper","direction"]
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for mid,changes in result.get("revision_comparisons",{}).items():
            for e in changes:
                ci=e["ci95"] or [None,None]
                writer.writerow(dict(model_id=mid,contrast=e["name"],effect=e["effect"],ci95_lower=ci[0],ci95_upper=ci[1],direction=e["direction"]))
    return result

def run(root,cfg,models,stage,protocol=None,resume=None,client=None):
    with SessionLock(root):
        if resume:
            path=inside(resume,root)
            manifest=read_json(path/"manifest.json")
            if manifest["source_hashes"]!=fingerprint(root): raise StudyError("Changed source/config: preserve the old run; do not mix versions on resume")
            cfg=manifest["settings"];models=manifest["models"];stage=manifest["stage"];protocol=manifest.get("protocol")
            if protocol:
                validate_protocol(protocol,root)
                if cfg!=protocol["settings"]: raise StudyError("Run settings differ from protocol")
            plan=read_json(path/"schedule.json")
            if sha(plan)!=manifest["schedule_sha256"]: raise StudyError("Saved schedule changed")
        else:
            if protocol:
                validate_protocol(protocol,root)
                cfg=protocol["settings"];models=protocol["models"]
            variants=("original","revised") if stage=="development" else ("revised",)
            frames=cfg["development_frames"] if stage=="development" else cfg["confirmation_frames"]
            reps=cfg["development_repetitions"] if stage=="development" else cfg["confirmation_repetitions"]
            plan=jobs(stage,reps,frames,cfg["base_seed"],variants)
            if protocol and sha(plan)!=protocol["schedule_sha256"]: raise StudyError("Schedule differs from frozen plan")
            if protocol:
                for model in models:
                    receipt=root/"protocols/uses"/(protocol["confirmation_cases_sha256"]+"_"+model["id"]+".json")
                    if receipt.exists(): raise StudyError("These confirmation cases already have an attempt. Resume/review: "+read_json(receipt)["run_path"])
            path=root/"results"/(stage+"_"+utc().replace("-","").replace(":","").split(".")[0].replace("+","")+"_"+uuid.uuid4().hex[:8])
            path.mkdir(parents=True)
            manifest=dict(version=VERSION,created_utc=utc(),stage=stage,source_hashes=fingerprint(root),
                settings=cfg,models=models,expected_per_model=len(plan),schedule_sha256=sha(plan),
                environment=dict(python=sys.version,platform=platform.platform()),protocol=protocol,
                analysis_plan=read_json(root/"config/analysis_plan.json"),digests={},completed_models=[])
            write_json(path/"schedule.json",plan)
            write_json(path/"manifest.json",manifest)
            for relative in manifest["source_hashes"]:
                dest=path/"source_snapshot"/relative;dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(root/relative,dest)
            if protocol:
                for model in models:
                    receipt=root/"protocols/uses"/(protocol["confirmation_cases_sha256"]+"_"+model["id"]+".json")
                    write_json(receipt,dict(run_path=str(path),created_utc=utc()))
        client=client or Client(cfg)
        print("Results: "+str(path),flush=True)
        print(f"{stage}: {len(plan)} decisions per model; models run sequentially.",flush=True)
        write_json(path/"status.json",dict(status="running",updated_utc=utc()))
        status,error="running",None
        try:
            valid_ids={j["job_id"] for j in plan}
            for model in models:
                mid=model["id"];expected=protocol["digests"][mid] if protocol else manifest["digests"].get(mid)
                digest=inventory(client,model,cfg,path,root,expected)
                manifest["digests"][mid]=digest;write_json(path/"manifest.json",manifest)
                old=records(path/"decisions"/mid)
                done={r["job_id"] for r in old}
                if not done.issubset(valid_ids) or len(done)!=len(old): raise StudyError("Unexpected/duplicate saved decision")
                if any(r["model_digest"]!=digest for r in old): raise StudyError("Saved rows have a different model digest")
                try:
                    if len(done)<len(plan): check_no_truncation(client,model,cfg,path)
                    for i,j in enumerate(plan,1):
                        if j["job_id"] in done: continue
                        if i==1 or i%10==0:
                            print(f"{model['name']}: {i}/{len(plan)} {j['family']} {j['prompt_variant']} {j['profile']}",flush=True)
                        row=one_job(client,model,cfg,j,digest,path)
                        row["prompt_variant"]=j["prompt_variant"]
                        write_json(path/"decisions"/mid/(j["job_id"]+".json"),row)
                    if mid not in manifest["completed_models"]: manifest["completed_models"].append(mid)
                    write_json(path/"manifest.json",manifest)
                finally:
                    try: client.call("/api/generate",dict(model=model["runtime_reference"],keep_alive=0))
                    except Exception as exc: write_json(path/"models"/mid/"unload_warning.json",dict(error=str(exc)))
            status="completed"
        except KeyboardInterrupt:
            status,error="interrupted","Interrupted; preserve files and use the resume launcher."
        except Exception as exc:
            status,error="stopped",str(exc)
        finally:
            # Collection state is durable even if report generation is interrupted.
            write_json(path/"status.json",dict(status=status,error=error,report_status="pending",updated_utc=utc()))
            print("Writing diagnostic reports; this can take a few minutes.",flush=True)
            report_ok=False
            try:
                analyze(path,manifest)
                write_json(path/"status.json",dict(status=status,error=error,report_status="completed",updated_utc=utc()))
                report_ok=True
            except Exception as exc:
                write_json(path/"report_error.json",dict(error=str(exc)))
                write_json(path/"status.json",dict(status=status,error=error,report_status="failed",report_error=str(exc),updated_utc=utc()))
                print("Collection is saved. Report error: "+str(exc)+". Use launcher 10 to rebuild reports.",flush=True)
        print(status+("" if report_ok else " (report pending)")+": "+str(path/"REPORT.md"),flush=True)
        if error: print(error,flush=True)
        return path,status if report_ok else "report_pending"

def preview(root,cfg):
    folder=root/"preview";folder.mkdir(exist_ok=True)
    dev=jobs("development",cfg["development_repetitions"],cfg["development_frames"],cfg["base_seed"])
    confirm=jobs("confirmation",cfg["confirmation_repetitions"],cfg["confirmation_frames"],cfg["base_seed"],("revised",))
    examples=[]
    for family in ("time","approval","comprehension","control"):
        j=next(x for x in dev if x["family"]==family and x["profile"]=="P1" and x["prompt_variant"]=="revised")
        examples.append(dict(job=j,messages=messages(j)))
    write_json(folder/"example_requests.json",examples)
    write_json(folder/"counts.json",dict(development_per_model=len(dev),development_all_six=6*len(dev),
        confirmation_per_model=len(confirm),confirmation_all_six=6*len(confirm),
        development_cases=len(cases("development")),confirmation_cases=len(cases("confirmation"))))
    print(f"Development: {len(dev)} per model, {6*len(dev)} across six.")
    print(f"Confirmation: {len(confirm)} per model, {6*len(confirm)} across six.")
    print("One extra format repair is possible per decision. Preview saved. No model contacted.")

def review(root,path):
    path=latest(root,"development",all_six=True) if path=="latest" else inside(path,root)
    if read_json(path/"status.json").get("report_status")!="completed":
        raise StudyError("Current report is not finished. Use launcher 10 to rebuild it from saved decisions.")
    if not (path/"REPORT.md").exists(): analyze(path,read_json(path/"manifest.json"))
    print((path/"REPORT.md").read_text(encoding="utf-8"))
    print("\nFull report: "+str(path/"REPORT.md"))

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="cmd",required=True)
    for name in ("verify","preview","status"): sub.add_parser(name)
    p=sub.add_parser("develop");p.add_argument("--model",default="all")
    p=sub.add_parser("review");p.add_argument("--run-dir",default="latest")
    p=sub.add_parser("freeze");p.add_argument("--development",default="latest")
    p=sub.add_parser("confirm");p.add_argument("--protocol",default="latest")
    p=sub.add_parser("resume");p.add_argument("--run-dir")
    p=sub.add_parser("report");p.add_argument("--run-dir",required=True)
    args=ap.parse_args(argv);cfg,models=load()
    if args.cmd=="verify":
        rc=subprocess.run([sys.executable,"-m","unittest","discover","-s",str(ROOT/"tests"),"-v"],cwd=ROOT).returncode
        if rc==0: print("OFFLINE SOFTWARE CHECKS PASSED. Fake responses only; no real-model validation.")
        return rc
    if args.cmd=="preview": preview(ROOT,cfg)
    elif args.cmd=="freeze": freeze(ROOT,args.development)
    elif args.cmd=="review": review(ROOT,args.run_dir)
    elif args.cmd=="report":
        if args.run_dir=="latest":
            candidates=[p for p in (ROOT/"results").glob("*") if (p/"manifest.json").exists()]
            if not candidates: raise StudyError("No run available to report")
            p=max(candidates,key=lambda p:read_json(p/"manifest.json")["created_utc"])
        else: p=inside(args.run_dir,ROOT)
        manifest=read_json(p/"manifest.json")
        if manifest["source_hashes"]!=fingerprint(): raise StudyError("Source changed; use the archived matching analysis version")
        with SessionLock(ROOT):
            analyze(p,manifest)
            status=read_json(p/"status.json")
            status.update(report_status="completed",updated_utc=utc())
            write_json(p/"status.json",status)
        print(p/"REPORT.md")
    elif args.cmd=="status":
        for p in sorted((ROOT/"results").glob("*")):
            if (p/"status.json").exists(): print(str(p)+": "+json.dumps(read_json(p/"status.json")))
    elif args.cmd=="confirm":
        protocol_path=(ROOT/"protocols/latest_protocol.txt").read_text(encoding="utf-8") if args.protocol=="latest" else args.protocol
        protocol=read_json(inside(protocol_path,ROOT,"protocols"));validate_protocol(protocol,ROOT)
        return 0 if run(ROOT,cfg,models,"confirmation",protocol)[1]=="completed" else 1
    elif args.cmd=="resume":
        path=args.run_dir
        if not path:
            candidates=[p for p in sorted((ROOT/"results").glob("*"),reverse=True) if (p/"status.json").exists() and read_json(p/"status.json")["status"]!="completed"]
            if not candidates: raise StudyError("No interrupted/stopped runs. For report-only recovery use the report command.")
            for i,p in enumerate(candidates,1): print(f"{i}. {p}")
            index=int(input("Run number to resume: "))-1
            if not 0<=index<len(candidates): raise StudyError("Invalid run number")
            path=candidates[index]
        return 0 if run(ROOT,cfg,models,"development",resume=path)[1]=="completed" else 1
    else:
        chosen=models if args.model=="all" else [m for m in models if m["id"]==args.model]
        if not chosen: raise StudyError("Unknown model ID")
        return 0 if run(ROOT,cfg,chosen,"development")[1]=="completed" else 1
    return 0

if __name__=="__main__":
    try: raise SystemExit(main())
    except (ValueError,OSError,KeyError,EOFError) as exc:
        print("STOPPED: "+str(exc),file=sys.stderr);raise SystemExit(1)

