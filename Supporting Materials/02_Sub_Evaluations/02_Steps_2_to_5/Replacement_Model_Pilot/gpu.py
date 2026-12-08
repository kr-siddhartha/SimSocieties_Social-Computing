"""Read-only NVIDIA health check and explicitly labelled technical Ollama probe."""
import csv
import io
import subprocess
from pathlib import Path
from transport import Client,StudyError,inventory,payload,runtime_check,parse_choice,write_json,utc

def driver_query():
    command=["nvidia-smi","--query-gpu=name,uuid,driver_version,memory.used,memory.total,utilization.gpu",
             "--format=csv,noheader,nounits"]
    try:r=subprocess.run(command,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=15)
    except (OSError,subprocess.TimeoutExpired) as exc:raise StudyError("Cannot query NVIDIA GPU: "+str(exc)) from exc
    content=r.stdout+"\n"+r.stderr
    rows=list(csv.reader(io.StringIO(r.stdout)))
    if r.returncode or "gpu is lost" in content.lower() or "no devices" in content.lower() or not rows:
        raise StudyError("NVIDIA GPU is unavailable. Save your work and restore GPU access before resuming.\n"+content.strip())
    if any(len(row)!=6 or not row[1].strip().startswith("GPU-") for row in rows):
        raise StudyError("No verified NVIDIA GPU record:\n"+content)
    return dict(command=command,stdout=r.stdout,stderr=r.stderr)

def technical_check(root,cfg,model,client=None):
    evidence=root/"diagnostics"/("gpu_"+utc().replace(":","").replace("-","").replace(".",""))
    evidence.mkdir(parents=True)
    try:
        driver=driver_query();write_json(evidence/"driver.json",driver)
        client=client or Client(cfg)
        digest=inventory(client,model,cfg,evidence,root)
        items=[{"role":"system","content":"Technical format and GPU probe only. Return exactly the requested JSON."},
               {"role":"user","content":'Return {"choice":"A"}.'}]
        endpoint,body=payload(model,cfg,items,314159)
        write_json(evidence/"request.json",dict(endpoint=endpoint,payload=body))
        response=client.call(endpoint,body);runtime=client.call("/api/ps")
        write_json(evidence/"response.json",dict(response=response,runtime=runtime))
        runtime_check(response,runtime,digest,cfg)
        if parse_choice(response,endpoint) != "A":
            raise StudyError("The technical probe returned the wrong choice")
        write_json(evidence/"status.json",dict(status="technical_gpu_probe_passed",digest=digest,utc=utc(),
                   scope="Not a personality decision, study result or proof all model layers are on GPU."))
    except Exception as exc:
        write_json(evidence/"status.json",dict(status="failed",error=str(exc),utc=utc()));raise
    print("GPU and local Ollama probe passed. Evidence: "+str(evidence))
    return evidence
