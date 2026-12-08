"""Run frozen SimSocieties jobs on Plaksha without changing desktop study files."""

import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import signal
import socket
import sys
from time import perf_counter
from urllib.request import BaseHandler

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
STATE = PROJECT / "hpc_state"
READY = STATE / "H200_READY.json"
FIRST = "01a"

sys.path.insert(0, str(PROJECT / "Step_8_Experiment"))
from study_plan import PLAN, jobs, load_plan, read_json
from assessment_run import exclusive, read_record, write_record
from engine import digest
import mixed
import provider
import run_study
from run_study import attempt_dirs, job_states, status_for
from study_report import audit_complete_run, benchmark, export, summarize, verify_run_identity
from stage_models import models, verify as verify_model_files


class JobLoopback(BaseHandler):
    """Route the original local Ollama requests to the port for this job."""

    handler_order = 100

    def __init__(self, port):
        self.port = port

    def http_request(self, request):
        if request.host != "127.0.0.1:11434":
            raise provider.ModelError("Expected the frozen local Ollama address.")
        request.full_url = f"http://127.0.0.1:{self.port}{request.selector}"
        return request


def use_job_port():
    port = int(os.environ["SIMSOCIETIES_JOB_PORT"])
    if not 1 <= port <= 65535:
        raise ValueError("Invalid local Ollama port.")
    original_client = provider.OllamaClient

    class JobClient(original_client):
        def __init__(self, timeout):
            super().__init__(timeout)
            self.opener.add_handler(JobLoopback(port))

    provider.OllamaClient = JobClient
    run_study.OllamaClient = JobClient


def require_h200_job():
    if not os.environ.get("SLURM_JOB_ID"):
        raise ValueError("Submit the live run through the supplied Slurm launcher.")
    devices = os.environ.get("CUDA_VISIBLE_DEVICES", "").split(",")
    if len(devices) != 1 or devices[0] in ("", "-1", "NoDevFiles"):
        raise ValueError("Expected one GPU assigned by Slurm. See the GPU information in the job log.")


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def verify_pilots(plan):
    human, key = benchmark()
    for job, path, state in job_states(plan, "pilot"):
        if state != "complete":
            raise ValueError(f"Missing completed {job['government']} pilot.")
        summarize(path, job, plan, human, key)
        print(f"Verified archived {job['government']} pilot.", flush=True)


def validate_pins(plan):
    expected = {pin["tag"]: pin["digest"] for pin in plan["pins"].values()}
    if models() != expected:
        raise ValueError("The model staging list differs from the frozen plan.")


def check_ready():
    if not READY.is_file() or read_json(READY)["plan_checksum"] != read_json(PLAN)["checksum"]:
        raise ValueError("Complete the H200 preflight and check its output first.")


def preflight(plan):
    require_h200_job()
    validate_pins(plan)
    verify_pilots(plan)
    verify_model_files(Path(os.environ["OLLAMA_MODELS"]))
    run_study.runtime_check(plan)
    folder = STATE / "preflight" / os.environ["SLURM_JOB_ID"]
    folder.mkdir(parents=True, exist_ok=False)
    pool = provider.ModelPool(mixed.load_config()["mix"])
    pool.probe(folder / "overflow_checks")
    cases = sorted((HERE / "preflight_inputs").glob("*.json.gz"))
    if len(cases) != 6:
        raise ValueError("Expected four short probes and two archived long requests.")
    metrics = {}
    for case in cases:
        saved = read_record(case)
        model = saved["model_id"]
        endpoint, payload = saved["endpoint"], saved["request"]
        pin = plan["pins"][model]
        request_hash = digest({"endpoint": endpoint, "request": payload})
        source_hash = digest(payload) if "stage" in saved else request_hash
        expected_endpoint = "/api/generate" if pin["transport"] == "deepseek_closed_think" else "/api/chat"
        if (saved["request_sha256"] != source_hash or saved["model_digest"] != pin["digest"]
                or endpoint != expected_endpoint or payload["model"] != pin["tag"]
                or payload["options"]["num_ctx"] != pool.context):
            raise ValueError(f"Archived request differs from the frozen inputs: {case.name}.")
        receipt = {"model": model, "request_sha256": request_hash, "started_utc": utc_now()}
        print(f"Running {case.name} at {pool.context} tokens.", flush=True)
        try:
            value, error = pool.ask(model, endpoint, payload, None, receipt)
            receipt["parse_error"] = error
            if receipt["response"].get("done") is not True or receipt["metrics"]["output_tokens"] <= 0:
                raise provider.ModelError(f"{case.name}: Ollama did not finish a reply.")
            if error or not isinstance(value, dict):
                print(f"{case.name}: response format flagged ({error or 'expected JSON object'}).", flush=True)
            if receipt["metrics"]["vram_bytes"] <= 0:
                raise provider.ModelError(f"{case.name}: Ollama reported no GPU residency.")
            metrics[case.name] = receipt["metrics"]
        finally:
            write_record(folder / case.name, receipt)
    write_record(READY, {"plan_checksum": read_json(PLAN)["checksum"], "job_id": os.environ["SLURM_JOB_ID"],
                         "finished_utc": utc_now(), "metrics": metrics})
    print("H200 PREFLIGHT PASSED", flush=True)


def lookup(plan, key):
    for job, path, state in job_states(plan, "main"):
        if job["id"] == key:
            return job, path, state
    raise ValueError(f"Unknown frozen society ID {key!r}.")


def can_retry(path, job):
    status = path / "PIPELINE_STATUS.json"
    reason = read_json(status).get("reason", "").lower() if status.is_file() else ""
    explicit = ("cudamalloc failed: out of memory", "out-of-memory during startup",
                "slurm interrupted this job", "std::bad_alloc", "timeout")
    return len(attempt_dirs(job)) == 1 and (run_study.recorded_runtime_failure(path)
                                           or any(label in reason for label in explicit))


def run_one(plan, key, recovery):
    require_h200_job()
    check_ready()
    lookup(plan, key)
    destination = run_study.RESULTS / "main" / key
    destination.mkdir(parents=True, exist_ok=True)
    with exclusive(destination):
        job, path, state = lookup(plan, key)
        if state == "complete":
            audit_complete_run(path, job, plan)
            print(f"{key} is saved and verified.", flush=True)
            return 0
        if state == "assessment_pending" and recovery == "resume":
            verify_run_identity(path, job, plan)
            arguments = ["resume", str(path)]
        elif ((state == "pending" and recovery == "fresh")
              or (state == "simulation_stopped" and recovery == "retry" and can_retry(path, job))):
            arguments = ["--results", str(destination), "run", "--government", job["government"],
                         "--supply", str(job["supply"]), "--seed", str(job["seed"]), "--block", job["block"]]
        else:
            raise ValueError(f"{key}: status {state}, requested {recovery}. See the recovery page in the guide.")
        run_study.runtime_check(plan)
        print(f"{key} | {job['government']} | seed {job['seed']} | {recovery}", flush=True)
        metadata = {"society": key, "government": job["government"], "seed": job["seed"], "mode": recovery,
                    "job_id": os.environ["SLURM_JOB_ID"], "host": socket.gethostname(),
                    "device": os.environ["CUDA_VISIBLE_DEVICES"], "gpu_snapshot": provider.gpu_snapshot(),
                    "started_utc": utc_now(), "plan_checksum": read_json(PLAN)["checksum"]}
        receipt = destination / f"Slurm_{metadata['job_id']}.json"
        write_record(receipt, metadata)
        started = perf_counter()
        try:
            code = mixed.main(arguments)
            attempts = attempt_dirs(job)
            current = attempts[-1] if attempts else None
            if code == 0:
                if status_for(current) != "complete":
                    raise ValueError(f"{key} did not write a complete pipeline.")
                audit_complete_run(current, job, plan)
                print(f"{key} COMPLETE ({(perf_counter() - started)/60:.1f} minutes)", flush=True)
            return code
        finally:
            attempts = attempt_dirs(job)
            current = attempts[-1] if attempts else None
            write_record(receipt, {**metadata, "finished_utc": utc_now(),
                                   "elapsed_seconds": round(perf_counter() - started, 2),
                                   "result": current.name if current else None,
                                   "state": status_for(current)})


def print_status(plan):
    states = job_states(plan, "main")
    done = 0
    for job, path, state in states:
        info = ""
        if path and (path / "PIPELINE_STATUS.json").is_file() and state != "complete":
            record = read_json(path / "PIPELINE_STATUS.json")
            info = f" | {record['status']}"
        done += state == "complete"
        print(f"{job['id']}  {job['government']:13} {state}{info}")
    print(f"{done}/{len(states)} main societies complete")


def select_pending(plan):
    check_ready()
    job, path, state = lookup(plan, FIRST)
    if state != "complete":
        raise ValueError(f"Run and verify {FIRST} before submitting the remaining societies.")
    audit_complete_run(path, job, plan)
    print(",".join(str(index) for index, (_, _, state) in enumerate(job_states(plan, "main"), 1)
                   if state == "pending"))


def stop_signal(signum, _frame):
    raise KeyboardInterrupt(f"Slurm interrupted this job ({signal.Signals(signum).name})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("check", "preflight", "ready", "status", "pending", "report"):
        sub.add_parser(command)
    run = sub.add_parser("run")
    run.add_argument("key")
    run.add_argument("--recovery", choices=("fresh", "resume", "retry"), default="fresh")
    index = sub.add_parser("job-id")
    index.add_argument("index", type=int)
    args = parser.parse_args()
    try:
        plan = load_plan()
        if args.command in ("run", "preflight"):
            signal.signal(signal.SIGTERM, stop_signal)
            use_job_port()
        if args.command == "check":
            validate_pins(plan)
            verify_pilots(plan)
            print("Frozen study and all three pilot archives verified.")
        if args.command == "preflight":
            preflight_root = STATE / "preflight"
            preflight_root.mkdir(parents=True, exist_ok=True)
            with exclusive(preflight_root):
                READY.unlink(missing_ok=True)
                preflight(plan)
        if args.command == "ready":
            check_ready()
            print("H200 preflight verified.")
        if args.command == "status":
            print_status(plan)
        if args.command == "pending":
            select_pending(plan)
        if args.command == "job-id":
            planned = list(jobs(plan, "main"))
            if not 1 <= args.index <= len(planned):
                raise ValueError("Array index is outside the frozen schedule.")
            print(planned[args.index - 1]["id"])
        if args.command == "run":
            return run_one(plan, args.key, args.recovery)
        if args.command == "report":
            complete, path = export("main", job_states(plan, "main"), plan)
            print(f"Report: {path}")
            return 0 if complete else 2
    except (OSError, ValueError, KeyError, provider.ModelError, KeyboardInterrupt) as error:
        parser.exit(1, f"Stopped: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
