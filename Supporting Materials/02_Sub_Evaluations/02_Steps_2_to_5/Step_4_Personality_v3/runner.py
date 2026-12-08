"""V3 workflow. The user runs inference; verification and previews are offline."""
import argparse
import csv
import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import unittest
import uuid
from battery import VERSION,TARGETS,REFERENCES,VARIANTS,jobs,cases,messages,decode
from analysis import report
from transport import Client,StudyError,read_json,write_json,utc,sha,inventory,check_no_truncation,one_job,records
from gpu import driver_query,technical_check

ROOT=Path(__file__).resolve().parent

def fingerprint(root=ROOT):
    names=["runner.py","battery.py","analysis.py","transport.py","gpu.py"]
    names += [str(p.relative_to(root)).replace("\\","/") for p in sorted((root/"config").glob("*.json"))]
    return {name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in names}

def load(root=ROOT):
    cfg=read_json(root/"config/settings.json");models=read_json(root/"config/models.json")
    if cfg["version"]!=VERSION:raise StudyError("Configuration version does not match code")
    for name in ("timeout_seconds","num_ctx","num_predict","base_seed","bootstrap_samples"):
        if type(cfg[name]) is not int or cfg[name]<=0:raise StudyError("Invalid setting: "+name)
    if cfg["bootstrap_samples"]<1000 or cfg["num_ctx"]<4096 or cfg["num_predict"]<16:
        raise StudyError("Insufficient bootstrap/context/output budget")
    if cfg["require_gpu"] is not True or cfg["repair_attempts"]!=1:
        raise StudyError("V3 requires GPU residency and exactly one format-only repair")
    for name,upper in (("temperature",2),("top_p",1),("repeat_penalty",2)):
        if type(cfg[name]) not in (int,float) or not 0<cfg[name]<=upper:raise StudyError("Invalid setting: "+name)
    if type(cfg["top_k"]) is not int or cfg["top_k"]<0:raise StudyError("Invalid top_k")
    if {m["id"] for m in models}!=set(TARGETS+REFERENCES) or len(models)!=6:
        raise StudyError("Keep the six-model registry; replacement is a separate documented study change")
    Client(cfg)  # Address validation only, no request.
    return cfg,models

def inside(path,root,folder="results"):
    p=Path(path).resolve();base=(root/folder).resolve()
    if not p.is_relative_to(base) or p==base:raise StudyError("Path must be inside "+str(base))
    return p

def alive(pid):
    if pid<=0:return False
    if os.name=="nt":
        kernel=ctypes.WinDLL("kernel32",use_last_error=True)
        kernel.OpenProcess.argtypes=[ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong]
        kernel.OpenProcess.restype=ctypes.c_void_p
        kernel.CloseHandle.argtypes=[ctypes.c_void_p]
        handle=kernel.OpenProcess(0x1000,False,pid)
        if handle:
            kernel.CloseHandle(handle);return True
        return ctypes.get_last_error()==5
    try:os.kill(pid,0);return True
    except ProcessLookupError:return False
    except PermissionError:return True

class Lock:
    def __init__(self,root):self.root=root;self.path=root/".step4_running.lock"
    def __enter__(self):
        # Do not run competing local GPU experiments from another Step 4 package.
        for other in ("Step_4_Personality","Step_4_Personality_v2"):
            p=self.root.parent/other/".step4_running.lock"
            if p.exists():
                try:
                    text=p.read_text();pid=int(text.split("PID=")[1].splitlines()[0])
                except (ValueError,IndexError):raise StudyError("Review the existing Step 4 lock: "+str(p))
                if alive(pid):raise StudyError("Another Step 4 experiment is running. Close it before v3.")
        if self.path.exists():
            old=read_json(self.path)
            if alive(old["pid"]):raise StudyError("Another v3 window is running")
            archive=self.root/"diagnostics"/("stale_lock_"+uuid.uuid4().hex[:8]+".json")
            archive.parent.mkdir(exist_ok=True);self.path.replace(archive)
        try:
            with self.path.open("x",encoding="utf-8") as f:json.dump(dict(pid=os.getpid(),utc=utc()),f)
        except FileExistsError:raise StudyError("Another v3 window started")
        return self
    def __exit__(self,*args):self.path.unlink(missing_ok=True)

def find_runs(root,stage=None,completed=False):
    result=[]
    for p in (root/"results").glob("*"):
        if not (p/"manifest.json").exists() or not (p/"status.json").exists():continue
        m=read_json(p/"manifest.json");s=read_json(p/"status.json")
        if stage and m["stage"]!=stage:continue
        if completed and (s["status"]!="completed" or s.get("report_status")!="completed"):continue
        result.append(p)
    return sorted(result,key=lambda p:read_json(p/"manifest.json")["created_utc"],reverse=True)

def latest(root,stage):
    rr=find_runs(root,stage,True)
    if not rr:raise StudyError("No completed "+stage+" run. Follow START_HERE.md.")
    return rr[0]

def evidence(root,stage):
    p=latest(root,stage);m=read_json(p/"manifest.json")
    if m["source_hashes"]!=fingerprint(root):raise StudyError("Development code/config changed; preserve the old evidence")
    if m["settings"]!=load(root)[0]:raise StudyError("Saved development settings differ from the recorded configuration")
    if {a["id"] for a in m["models"]}!=set(REFERENCES if stage=="reference" else TARGETS):
        raise StudyError("Wrong model set for "+stage)
    data=gather(p,m)
    if any(sum(r["model_id"]==mid for r in data)!=n for mid,n in m["expected"].items()):
        raise StudyError("Development decision records are incomplete")
    return p,m

def validate_protocol(protocol,root):
    if protocol.get("seal")!=sha({k:v for k,v in protocol.items() if k!="seal"}):
        raise StudyError("Frozen plan was edited")
    if protocol["source_hashes"]!=fingerprint(root):raise StudyError("Sources/config changed after freeze")
    if protocol["confirmation_cases_sha256"]!=sha(cases("confirmation")):raise StudyError("Confirmation cases changed")
    for model in protocol["models"]:
        mid=model["id"];plan=jobs("confirmation",protocol["settings"]["base_seed"],protocol["selections"][mid])
        if sha(plan)!=protocol["plan_hashes"][mid]:raise StudyError("Frozen schedule no longer matches")

def freeze(root=ROOT,choices=None,reasons=None,practical_note=None):
    root=Path(root).resolve()
    pointer=root/"protocols/latest_protocol.txt"
    if pointer.exists():
        path=inside(pointer.read_text().strip(),root,"protocols");validate_protocol(read_json(path),root)
        print("An unchanged frozen plan already exists: "+str(path))
        print("Use 08 to start it, or 09 to resume its existing run. No new plan was created.")
        return path
    found={stage:evidence(root,stage) for stage in ("bridge","diagnostic","reference")}
    cfg,models=load(root);source={stage:dict(path=str(p),manifest_sha256=sha(m)) for stage,(p,m) in found.items()}
    versions={m.get("ollama_version") for p,m in found.values()}
    if len(versions)!=1 or None in versions:raise StudyError("Ollama version differs between development stages")
    development_version=next(iter(versions))
    digests={}
    for stage,(p,m) in found.items():
        for mid,digest in m["digests"].items():
            if mid in digests and digests[mid]!=digest:raise StudyError("Model changed between development stages")
            digests[mid]=digest
    if choices is None:
        choices={};reasons={}
        print("Read reports for 04, 05 and 06 before choosing. Counts alone are not a pass mark.")
        print("Choose each target: 1 original; 2 v2; 3 clarified; 0 exclude.")
        lookup={"1":"original","2":"v2","3":"clarified","0":None}
        for mid in TARGETS:
            while True:
                answer=input(mid+" choice: ").strip()
                if answer in lookup:break
                print("Enter 0, 1, 2 or 3.")
            if lookup[answer]:choices[mid]=lookup[answer]
            reason=""
            while not reason:reason=input("Reason for this selection or exclusion: ").strip()
            reasons[mid]=reason
        practical_note=input("Practical-use criterion, or Enter for exploratory direction only: ").strip() or (
            "Exploratory directional evidence only; no practical minimum or validated pass threshold.")
    reasons=reasons or {}
    if set(choices)-set(TARGETS) or any(v not in VARIANTS for v in choices.values()):
        raise StudyError("Only the three target models and named prompt variants can be selected")
    if set(reasons)!=set(TARGETS) or any(not str(v).strip() for v in reasons.values()):
        raise StudyError("Record reasons for all three targets, including exclusions")
    if not choices:
        path=root/"protocols"/("no_confirmation_"+uuid.uuid4().hex[:8]+".json")
        write_json(path,dict(utc=utc(),reasons=reasons,source_evidence=source))
        print("No target selected. Development preserved; discuss replacements before further inference.")
        return None
    selected=[m for m in models if m["id"] in choices]
    plans={m["id"]:jobs("confirmation",cfg["base_seed"],choices[m["id"]]) for m in selected}
    protocol=dict(version=VERSION,created_utc=utc(),source_hashes=fingerprint(root),source_evidence=source,
        models=selected,digests={m["id"]:digests[m["id"]] for m in selected},settings=cfg,ollama_version=development_version,
        selections=choices,selection_reasons=reasons,practical_criterion_note=practical_note or "Exploratory only",
        confirmation_cases_sha256=sha(cases("confirmation")),
        plan_hashes={mid:sha(plan) for mid,plan in plans.items()},expected={mid:len(plan) for mid,plan in plans.items()},
        analysis_plan=read_json(root/"config/analysis_plan.json"),
        scope="Model-plus-prompt configurations. No automatic validated personality, independence or practical-size claim.")
    protocol["seal"]=sha(protocol)
    path=root/"protocols"/("confirmation_"+uuid.uuid4().hex[:10]+".json");write_json(path,protocol)
    pointer.write_text(str(path),encoding="utf-8")
    print("Frozen plan: "+str(path));print("Decisions: "+str(protocol["expected"]))
    print("No model was contacted. If the same confirmation has started, use Resume.")
    return path

def gather(path,manifest):
    result=[]
    for model in manifest["models"]:
        mid=model["id"];saved_plan=read_json(path/"plans"/(mid+".json"))
        if sha(saved_plan)!=manifest["plan_hashes"][mid] or len(saved_plan)!=manifest["expected"][mid]:
            raise StudyError("Saved plan hash or length differs from manifest")
        plan={j["job_id"]:j for j in saved_plan}
        if len(plan)!=len(saved_plan):raise StudyError("Duplicate scheduled job")
        rr=records(path/"decisions"/mid);seen=set()
        for r in rr:
            jid=r["job_id"]
            if jid in seen or jid not in plan or r["model_id"]!=mid:raise StudyError("Unexpected/duplicate decision")
            seen.add(jid);j=plan[jid]
            for key in ("task_id","family","domain","frame","cue","visibility","order","repetition","profile","seed","prompt_variant"):
                if r[key]!=j[key]:raise StudyError("Committed decision does not match schedule: "+key)
            if r["model_digest"]!=manifest["digests"].get(mid):raise StudyError("Committed model digest differs")
            expected=decode(r["choice"],j) if r["valid"] else None
            if r["score"]!=expected or (r["first_valid"] and not r["valid"]):raise StudyError("Committed score is inconsistent")
        result.extend(rr)
    return result

def reservation(root,manifest,path):
    if manifest["stage"]!="confirmation":return
    folder=root/"protocols/reservations";folder.mkdir(parents=True,exist_ok=True)
    for model in manifest["models"]:
        mid=model["id"];key=sha((manifest["protocol"]["confirmation_cases_sha256"],mid))
        f=folder/(key+".json")
        if f.exists() and read_json(f)["run"]!=str(path):
            raise StudyError("This model's holdout already belongs to "+read_json(f)["run"]+". Resume that run; do not repeat it.")
    for model in manifest["models"]:
        mid=model["id"];key=sha((manifest["protocol"]["confirmation_cases_sha256"],mid));f=folder/(key+".json")
        if not f.exists():write_json(f,dict(run=str(path),model_id=mid,utc=utc(),protocol_seal=manifest["protocol"]["seal"]))

def run(root,stage=None,protocol=None,resume=None,client=None,health=None):
    root=Path(root).resolve()
    cfg,registry=load(root);health=health or driver_query
    with Lock(root):
        if resume:
            path=inside(resume,root);manifest=read_json(path/"manifest.json")
            if manifest["source_hashes"]!=fingerprint(root):raise StudyError("Frozen run code/config changed; preserve the evidence")
            if read_json(path/"status.json")["status"]=="completed":
                if read_json(path/"status.json").get("report_status")!="completed":rebuild(root,path)
                print("This run is already complete. No model calls were made.");return path
            if manifest["settings"]!=cfg:raise StudyError("Saved run settings differ from the recorded configuration")
            stage=manifest["stage"];cfg=manifest["settings"];models=manifest["models"];protocol=manifest.get("protocol")
            if protocol:
                validate_protocol(protocol,root)
                if cfg!=protocol["settings"] or models!=protocol["models"]:raise StudyError("Frozen settings/models differ")
            for model in models:
                mid=model["id"];plan=read_json(path/"plans"/(mid+".json"))
                if sha(plan)!=manifest["plan_hashes"][mid]:raise StudyError("Saved plan changed")
            gather(path,manifest)
        else:
            if protocol:
                validate_protocol(protocol,root);stage="confirmation";cfg=protocol["settings"];models=protocol["models"]
            else:models=[m for m in registry if m["id"] in (REFERENCES if stage=="reference" else TARGETS)]
            if stage not in ("bridge","diagnostic","reference","confirmation") or stage=="confirmation" and not protocol:
                raise StudyError("Unknown stage or missing confirmation plan")
            # Check the driver before creating a fresh run or reserving a holdout.
            health()
            path=root/"results"/(stage+"_"+time.strftime("%Y%m%dT%H%M%SZ",time.gmtime())+"_"+uuid.uuid4().hex[:6])
            plans={m["id"]:jobs(stage,cfg["base_seed"],protocol["selections"][m["id"]] if protocol else None) for m in models}
            manifest=dict(version=VERSION,created_utc=utc(),stage=stage,source_hashes=fingerprint(root),settings=cfg,
                          models=models,expected={mid:len(p) for mid,p in plans.items()},
                          plan_hashes={mid:sha(p) for mid,p in plans.items()},digests={},
                          completed_models=[],protocol=protocol)
            reservation(root,manifest,path)
            path.mkdir(parents=True)
            for mid,plan in plans.items():write_json(path/"plans"/(mid+".json"),plan)
            for name in manifest["source_hashes"]:
                dest=path/"source_snapshot"/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((root/name).read_bytes())
            write_json(path/"manifest.json",manifest)
        error=None;outcome="running";report_state="pending"
        write_json(path/"status.json",dict(status="running",updated_utc=utc()))
        print("Results: "+str(path),flush=True)
        client=client or Client(cfg)
        try:
            reservation(root,manifest,path)
            version=client.call("/api/version").get("version")
            if not isinstance(version,str) or not version:
                raise StudyError("Missing Ollama version")
            if protocol and protocol["ollama_version"]!=version:
                raise StudyError("Ollama version differs from the frozen development evidence")
            if manifest.get("ollama_version") and manifest["ollama_version"]!=version:
                raise StudyError("Ollama version changed during the run; do not mix runtime versions")
            manifest["ollama_version"]=version;write_json(path/"manifest.json",manifest)
            for model in models:
                mid=model["id"];plan=read_json(path/"plans"/(mid+".json"));old=records(path/"decisions"/mid)
                done={r["job_id"] for r in old}
                if len(done)==len(plan):
                    print(model["name"]+": complete; skipping.",flush=True);continue
                health()
                # Release only project-registry models, never arbitrary other applications' models.
                known={m["runtime_reference"] for m in registry}
                for item in client.call("/api/ps").get("models",[]):
                    name=item.get("name") or item.get("model")
                    if name in known:client.call("/api/generate",dict(model=name,keep_alive=0))
                expected=manifest["digests"].get(mid) or (protocol["digests"].get(mid) if protocol else None)
                digest=inventory(client,model,cfg,path,root,expected)
                manifest["digests"][mid]=digest;write_json(path/"manifest.json",manifest)
                overflow=path/"models"/mid/"overflow_check"
                if overflow.exists():
                    overflow.replace(overflow.with_name("overflow_check_prior_"+uuid.uuid4().hex[:8]))
                check_no_truncation(client,model,cfg,path)
                for j in plan:
                    if j["job_id"] in done:continue
                    row=one_job(client,model,cfg,j,digest,path);row["prompt_variant"]=j["prompt_variant"]
                    write_json(path/"decisions"/mid/(j["job_id"]+".json"),row);done.add(j["job_id"])
                    if len(done)%10==0 or len(done)==1 or len(done)==len(plan):
                        write_json(path/"progress.json",dict(model_id=mid,completed_for_model=len(done),expected_for_model=len(plan),updated_utc=utc()))
                        print(f"{model['name']}: {len(done)}/{len(plan)} {j['prompt_variant']} {j['profile']} {j['family']}",flush=True)
                if mid not in manifest["completed_models"]:manifest["completed_models"].append(mid)
                write_json(path/"manifest.json",manifest)
            outcome="completed"
        except KeyboardInterrupt:
            outcome="interrupted";error="Interrupted by user; resume this same run."
        except Exception as exc:
            outcome="stopped";error=str(exc)
        finally:
            write_json(path/"status.json",dict(status=outcome,error=error,report_status="running",updated_utc=utc()))
            print("Writing reports from saved decisions...",flush=True)
            try:
                report(path,manifest,gather(path,manifest),write_json);report_state="completed"
            except Exception as exc:
                report_state="failed";error=(error+"; " if error else "")+"Report error: "+str(exc)
            write_json(path/"status.json",dict(status=outcome,error=error,report_status=report_state,updated_utc=utc()))
        print(outcome+": "+str(path/"REPORT.md"),flush=True)
        if error:print(error,flush=True)
        return path

def rebuild(root,path):
    m=read_json(path/"manifest.json")
    if m["source_hashes"]!=fingerprint(root):raise StudyError("Use matching archived analysis code")
    result=report(path,m,gather(path,m),write_json)
    status=read_json(path/"status.json")
    error=status.get("error")
    if error and error.startswith("Report error:"):error=None
    status.update(report_status="completed",error=error,updated_utc=utc())
    write_json(path/"status.json",status)
    return result

def select_run(root,unfinished=False):
    rr=find_runs(root)
    if unfinished:rr=[p for p in rr if read_json(p/"status.json")["status"]!="completed"]
    if not rr:raise StudyError("No suitable saved run")
    for i,p in enumerate(rr,1):
        m=read_json(p/"manifest.json");s=read_json(p/"status.json")
        print(f"{i}. {m['stage']} | {s['status']} | {p}")
    answer=input("Run number: ").strip()
    if not answer.isdigit() or not 1<=int(answer)<=len(rr):raise StudyError("Invalid run number")
    return rr[int(answer)-1]

def preview(root):
    cfg,models=load(root);output={}
    for stage in ("bridge","diagnostic","reference","confirmation"):
        plan=jobs(stage,cfg["base_seed"],"clarified" if stage=="confirmation" else None)
        count=3
        output[stage]=dict(decisions_per_model=len(plan),models=count,total_if_three_models=count*len(plan))
    examples=jobs("diagnostic",cfg["base_seed"])[:8]
    write_json(root/"preview/COUNTS.json",output)
    write_json(root/"preview/DEVELOPMENT_EXAMPLES.json",[dict(job=j,messages=messages(j)) for j in examples])
    print(json.dumps(output,indent=2));print("Development examples: "+str(root/"preview/DEVELOPMENT_EXAMPLES.json"))
    print("No model was contacted. Confirmation counts assume three selected targets.")

def verify(root):
    suite=unittest.defaultTestLoader.discover(str(root/"tests"))
    result=unittest.TextTestRunner(verbosity=2,buffer=True).run(suite)
    if not result.testsRun:raise StudyError("No tests were discovered")
    record=dict(utc=utc(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
                successful=result.wasSuccessful(),scope="Offline software tests only. No real model, GPU or personality certification.",
                source_hashes=fingerprint(root))
    write_json(root/"SOFTWARE_VERIFICATION.json",record)
    return result.wasSuccessful()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=("verify","preview","gpu","bridge","diagnostic","reference","freeze","confirmation","resume","recover","report","list"))
    parser.add_argument("--run",help="Absolute saved run folder for resume/report")
    args=parser.parse_args()
    try:
        cfg,models=load()
        if args.command=="verify":return 0 if verify(ROOT) else 1
        if args.command=="preview":preview(ROOT)
        elif args.command=="gpu":
            with Lock(ROOT):technical_check(ROOT,cfg,next(m for m in models if m["id"]==TARGETS[0]))
        elif args.command in ("bridge","diagnostic","reference"):
            old=find_runs(ROOT,args.command,True)
            if old:
                print("This development stage is already complete: "+str(old[0]))
                print("Use 10 to review it. Repeated development attempts require a documented new version.")
            else:
                partial=[p for p in find_runs(ROOT,args.command) if read_json(p/"status.json")["status"]!="completed"]
                if partial:raise StudyError("An unfinished stage exists. Use 09 to resume: "+str(partial[0]))
                p=run(ROOT,args.command)
                if read_json(p/"status.json")["status"]!="completed" or read_json(p/"status.json").get("report_status")!="completed":return 1
        elif args.command=="freeze":
            with Lock(ROOT):freeze()
        elif args.command=="confirmation":
            pointer=ROOT/"protocols/latest_protocol.txt"
            if not pointer.exists():raise StudyError("Run 07 to freeze after reviewing development")
            protocol=read_json(inside(pointer.read_text().strip(),ROOT,"protocols"))
            old=find_runs(ROOT,"confirmation")
            if old:raise StudyError("Confirmation already exists. Use 09 to resume or 10 to review: "+str(old[0]))
            p=run(ROOT,protocol=protocol)
            if read_json(p/"status.json")["status"]!="completed" or read_json(p/"status.json").get("report_status")!="completed":return 1
        elif args.command in ("resume","recover"):
            p=inside(args.run,ROOT) if args.run else select_run(ROOT,True)
            if args.command=="recover":
                with Lock(ROOT):technical_check(ROOT,cfg,next(m for m in models if m["id"]==TARGETS[0]))
            p=run(ROOT,resume=p)
            if read_json(p/"status.json")["status"]!="completed" or read_json(p/"status.json").get("report_status")!="completed":return 1
        elif args.command=="report":
            p=inside(args.run,ROOT) if args.run else select_run(ROOT)
            with Lock(ROOT):
                rebuild(ROOT,p)
            print("Report: "+str(p/"REPORT.md"))
            if os.name=="nt":os.startfile(str(p/"REPORT.md"))
        elif args.command=="list":
            for p in find_runs(ROOT):
                m=read_json(p/"manifest.json");s=read_json(p/"status.json")
                print(m["stage"],s["status"],p)
        return 0
    except (StudyError,ValueError,OSError,KeyError) as exc:
        print("STOPPED: "+str(exc),flush=True);return 1

if __name__=="__main__":raise SystemExit(main())
