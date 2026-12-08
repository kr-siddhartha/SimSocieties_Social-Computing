"""Run the frozen SimSocieties extension at 100% and 125% supply."""

import argparse
from pathlib import Path
import os
import signal
import socket
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
sys.path.insert(0, str(PROJECT / "hpc"))

import study as hpc
from comparison import export_comparison

LEVELS = ("100", "125")
PHASES = ("pilot", "main")


def schedule(plan, level, phase):
    ratio = plan["supply"][f"s{level}"]
    return [{**job, "supply": ratio, "archive": None} for job in hpc.jobs(plan, phase)]


def destination(level, phase, key):
    return ROOT / "results" / level / phase / key


def attempts(level, phase, key):
    return sorted(destination(level, phase, key).glob("full_*"))


def states(plan, level, phase):
    for job in schedule(plan, level, phase):
        saved = attempts(level, phase, job["id"])
        run = saved[-1] if saved else None
        yield job, run, hpc.status_for(run)


def lookup(plan, level, phase, key):
    for job, run, state in states(plan, level, phase):
        if job["id"] == key:
            return job, run, state
    raise ValueError(f"Unknown {phase} society ID {key!r}.")


def require_complete(plan, level, phase):
    rows = list(states(plan, level, phase))
    incomplete = [job["id"] for job, _, state in rows if state != "complete"]
    if incomplete:
        raise ValueError(f"{level}% {phase} is incomplete. See status for: {', '.join(incomplete)}.")
    return rows


def check(plan):
    hpc.validate_pins(plan)
    hpc.check_ready()
    reference = {phase: list(hpc.jobs(plan, phase)) for phase in PHASES}
    for level in LEVELS:
        for phase, frozen in reference.items():
            actual = schedule(plan, level, phase)
            if len(actual) != (3 if phase == "pilot" else 24) or len(actual) != len(frozen):
                raise ValueError("Unexpected number of scheduled societies.")
            for job, original in zip(actual, frozen, strict=True):
                expected = {**original, "supply": int(level) / 100, "archive": None}
                if job != expected:
                    raise ValueError(f"{level}% {job['id']} differs from the frozen matched setup.")
    print("Frozen inputs and H200 preflight verified.")
    print("100% and 125% each have 3 fresh pilots and 24 main runs.")
    print("Pilot and main seeds, resident assignments and officeholders match the 75% plan.")


def recovery_allowed(level, phase, job, run, state, mode):
    if mode == "resume":
        return state == "assessment_pending"
    if mode == "fresh":
        return state == "pending"
    if state != "simulation_stopped" or len(attempts(level, phase, job["id"])) != 1:
        return False
    status = run / "PIPELINE_STATUS.json"
    reason = hpc.read_json(status).get("reason", "").lower() if status.is_file() else ""
    explicit = ("cudamalloc failed: out of memory", "out-of-memory during startup",
                "slurm interrupted this job", "std::bad_alloc", "timeout")
    return hpc.run_study.recorded_runtime_failure(run) or any(label in reason for label in explicit)


def require_action(level, phase, job, run, state, mode):
    if not recovery_allowed(level, phase, job, run, state, mode):
        raise ValueError(f"{level}% {phase} {job['id']} is {state}. See the recovery section of the guide.")


def choose(plan, level, action, phase=None, key=None):
    hpc.check_ready()
    if action in ("first", "remaining"):
        for job, run, _ in require_complete(plan, level, "pilot"):
            hpc.audit_complete_run(run, job, plan)
    if action in ("first", "remaining"):
        job, run, state = lookup(plan, level, "main", hpc.FIRST)
        if action == "first":
            require_action(level, "main", job, run, state, "fresh")
            return hpc.FIRST
        if state != "complete":
            raise ValueError(f"Run and verify {level}% {hpc.FIRST} before submitting the remaining societies.")
        hpc.audit_complete_run(run, job, plan)
    if action in ("pilots", "remaining"):
        selected = "pilot" if action == "pilots" else "main"
        return ",".join(str(i) for i, (_, _, state) in enumerate(states(plan, level, selected), 1)
                        if state == "pending")
    job, run, state = lookup(plan, level, phase, key)
    require_action(level, phase, job, run, state, action)
    return job["id"]


def run_one(plan, level, phase, key, mode):
    hpc.require_h200_job()
    hpc.check_ready()
    lookup(plan, level, phase, key)
    if phase == "main":
        require_complete(plan, level, "pilot")
    folder = destination(level, phase, key)
    folder.mkdir(parents=True, exist_ok=True)
    with hpc.exclusive(folder):
        job, run, state = lookup(plan, level, phase, key)
        if state == "complete":
            hpc.audit_complete_run(run, job, plan)
            print(f"{level}% {phase} {key} is saved and verified.")
            return 0
        require_action(level, phase, job, run, state, mode)
        if mode == "resume":
            hpc.verify_run_identity(run, job, plan)
            args = ["resume", str(run)]
        else:
            args = ["--results", str(folder), "run", "--government", job["government"],
                    "--supply", str(job["supply"]), "--seed", str(job["seed"]), "--block", job["block"]]
        hpc.run_study.runtime_check(plan)
        print(f"{level}% {phase} {key} | {job['government']} | seed {job['seed']} | {mode}", flush=True)
        metadata = {"supply": job["supply"], "phase": phase, "society": key, "seed": job["seed"],
                    "mode": mode, "job_id": os.environ["SLURM_JOB_ID"], "host": socket.gethostname(),
                    "device": os.environ["CUDA_VISIBLE_DEVICES"], "gpu_snapshot": hpc.provider.gpu_snapshot(),
                    "started_utc": hpc.utc_now(), "plan_checksum": hpc.read_json(hpc.PLAN)["checksum"]}
        receipt = folder / f"Slurm_{metadata['job_id']}.json"
        hpc.write_record(receipt, metadata)
        started = perf_counter()
        try:
            code = hpc.mixed.main(args)
            if code == 0:
                _, latest, outcome = lookup(plan, level, phase, key)
                if outcome != "complete":
                    raise ValueError("The run did not write a complete pipeline.")
                hpc.audit_complete_run(latest, job, plan)
                print(f"{level}% {phase} {key} COMPLETE ({(perf_counter() - started) / 60:.1f} minutes)", flush=True)
            return code
        finally:
            _, latest, outcome = lookup(plan, level, phase, key)
            hpc.write_record(receipt, {**metadata, "finished_utc": hpc.utc_now(),
                                      "elapsed_seconds": round(perf_counter() - started, 2),
                                      "result": latest.name if latest else None, "state": outcome})


def print_status(plan, levels):
    for level in levels:
        for phase in PHASES:
            rows = list(states(plan, level, phase))
            for job, run, state in rows:
                saved = run / "PIPELINE_STATUS.json" if run else None
                detail = hpc.read_json(saved)["status"] if saved and saved.is_file() and state != "complete" else ""
                print(f"{level}% {phase:5} {job['id']:3} {job['government']:13} {state}" +
                      (f" | {detail}" if detail else ""))
            print(f"{level}%: {sum(state == 'complete' for _, _, state in rows)}/{len(rows)} {phase} societies complete")


def phase_report(plan, level, phase):
    rows = require_complete(plan, level, phase)
    output = ROOT / "reports" / level
    output.mkdir(parents=True, exist_ok=True)
    with hpc.exclusive(output):
        complete, report = hpc.export(phase, rows, plan, output_root=output)
    if not complete:
        raise ValueError(f"{level}% {phase} report was incomplete.")
    print(f"{level}% {phase} report: {report}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    status = sub.add_parser("status")
    status.add_argument("level", nargs="?", choices=LEVELS)
    sub.add_parser("compare")
    report = sub.add_parser("report")
    report.add_argument("level", choices=LEVELS)
    report.add_argument("phase", choices=PHASES)
    queue = sub.add_parser("queue")
    queue.add_argument("level", choices=LEVELS)
    queue.add_argument("action", choices=("pilots", "first", "remaining", "resume", "retry"))
    queue.add_argument("phase", nargs="?", choices=PHASES)
    queue.add_argument("key", nargs="?")
    index = sub.add_parser("job-id")
    index.add_argument("level", choices=LEVELS)
    index.add_argument("phase", choices=PHASES)
    index.add_argument("index", type=int)
    run = sub.add_parser("run")
    run.add_argument("level", choices=LEVELS)
    run.add_argument("phase", choices=PHASES)
    run.add_argument("key")
    run.add_argument("--recovery", choices=("fresh", "resume", "retry"), default="fresh")
    args = parser.parse_args()
    try:
        plan = hpc.load_plan()
        match args.command:
            case "check":
                check(plan)
            case "status":
                print_status(plan, (args.level,) if args.level else LEVELS)
            case "report":
                phase_report(plan, args.level, args.phase)
            case "compare":
                for level in LEVELS:
                    require_complete(plan, level, "main")
                reports = {"75": PROJECT / "Step_8_Experiment/reports/main/summary.json",
                           **{level: ROOT / "reports" / level / "main/summary.json" for level in LEVELS}}
                expected = {"75": list(hpc.jobs(plan, "main")),
                            **{level: schedule(plan, level, "main") for level in LEVELS}}
                print(f"Comparison: {export_comparison(reports, expected, ROOT / 'reports/combined')}")
            case "queue":
                if (args.action in ("resume", "retry")) != bool(args.phase and args.key):
                    parser.error("Pass both phase and society ID with resume or retry.")
                print(choose(plan, args.level, args.action, args.phase, args.key))
            case "job-id":
                jobs = schedule(plan, args.level, args.phase)
                if not 1 <= args.index <= len(jobs):
                    raise ValueError("Invalid array index for the frozen schedule.")
                print(jobs[args.index - 1]["id"])
            case "run":
                signal.signal(signal.SIGTERM, hpc.stop_signal)
                hpc.use_job_port()
                return run_one(plan, args.level, args.phase, args.key, args.recovery)
    except (OSError, ValueError, KeyError, hpc.provider.ModelError, KeyboardInterrupt) as exc:
        parser.exit(1, f"Stopped: {exc or type(exc).__name__}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
