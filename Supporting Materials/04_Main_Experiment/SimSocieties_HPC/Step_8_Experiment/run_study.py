"""Run the approved SimSocieties pilot and matched main experiment."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

from study_plan import (ARCHIVE, BASE, MIXED, PROJECT, RESULTS, SUPPLY, freeze,
                        jobs, load_plan, read_json, sha256)
from study_report import audit_complete_run, benchmark, export, summarize, verify_run_identity
from assessment_run import exclusive
from provider import ModelError, OllamaClient


def use_local_scratch():
    scratch = BASE / "scratch"
    scratch.mkdir(exist_ok=True)
    os.environ.update(TMP=str(scratch), TEMP=str(scratch), TMPDIR=str(scratch),
                      PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    import tempfile
    tempfile.tempdir = str(scratch)


def attempt_dirs(job):
    if job["archive"]:
        return [PROJECT / job["archive"]]
    return sorted((RESULTS / job["phase"] / job["id"]).glob("full_*"))


def status_for(run):
    if run is None:
        return "pending"
    status = run / "PIPELINE_STATUS.json"
    pipeline = read_json(status)["status"] if status.is_file() else "stopped"
    if pipeline == "full_complete":
        return "complete"
    if pipeline == "assessment_incomplete":
        return "invalid_assessment"
    saved = run / "s6/STATUS.json"
    if saved.is_file() and read_json(saved)["status"] == "live_engineering_complete":
        return "assessment_pending"
    summary = run / "s6/SUMMARY.json"
    error = (read_json(summary).get("failure") or "") if summary.is_file() else ""
    if error.startswith("InvalidAction:"):
        return "invalid_action"
    return "simulation_stopped"


def is_original_rounding_stop(run, plan):
    correction = plan["rounding_fix"]
    return (run is not None and run == PROJECT / correction["retry_from"]
            and all(sha256(run / name) == expected for name, expected in correction["failure_files"].items()))


def job_states(plan, phase):
    states = []
    for job in jobs(plan, phase):
        attempts = attempt_dirs(job)
        path = attempts[-1] if attempts else None
        state = status_for(path)
        if (phase == "pilot" and job["government"] == "single_ruler" and state == "invalid_action"
                and is_original_rounding_stop(path, plan)):
            state = "rounding_retry_pending"
        states.append((job, path, state))
    return states


def runtime_check(plan):
    client = OllamaClient(10)
    actual = client.call("/api/version")
    expected = next(iter(plan["pins"].values()))["ollama"]
    if actual != expected:
        raise ValueError(f"This pilot used Ollama {expected['version']}; installed runtime reports "
                         f"{actual.get('version')}. Keep the pilot and main versions matched.")
    installed = client.call("/api/tags")["models"]
    tags = {row["name"].casefold(): row for row in installed}
    for pin in plan["pins"].values():
        entry = tags.get(pin["tag"].casefold(), {})
        if entry.get("digest") != pin["digest"] or entry.get("remote_host") or entry.get("remote_model"):
            raise ValueError(f"Missing or different local model: {pin['tag']}.")


def check(plan):
    human, key = benchmark()
    job = next(jobs(plan, "pilot"))
    summary, _, _ = summarize(ARCHIVE, job, plan, human, key)
    print("Archived assembly: 7 verified days, 96 main assessments and 8 repeats.")
    print(f"Assembly five-value gap: {summary['distance_5_before']:.4f} to {summary['distance_5_day7']:.4f}.")
    print(f"Assembly convergence: {summary['convergence_5']:+.4f}.")
    print("German reference: 719 volunteers. Questionnaire and saved model digests verified.")
    print("Pilot seed:", plan["pilot"]["seed"])
    print("Council seats for the pilot:", " ".join(plan["pilot"]["offices"]["council_ids"]))
    print("Ruler for the pilot:", plan["pilot"]["offices"]["ruler_id"])
    print("Main seeds:", " ".join(str(row["seed"]) for row in plan["main"]))
    print("Offline check passed.", flush=True)


def report(plan, phase):
    complete, path = export(phase, job_states(plan, phase), plan)
    print(f"{phase}: {'COMPLETE' if complete else 'INCOMPLETE'}")
    print(f"Report: {path}")
    return complete


def recorded_runtime_failure(run):
    if run is None or not (run / "PIPELINE_STATUS.json").is_file():
        return False
    reason = read_json(run / "PIPELINE_STATUS.json").get("reason", "").lower()
    recoverable = ("cuda error", "shared object initialization failed", "llama-server process has terminated",
                   "cannot reach local ollama", "ollama did not report usable input/output token counts",
                   "connection reset", "timed out")
    return any(label in reason for label in recoverable)


def launch(job, run):
    if run is None:
        dest = RESULTS / job["phase"] / job["id"]
        command = ["--results", str(dest), "run", "--government", job["government"],
                   "--supply", str(job["supply"]), "--seed", str(job["seed"]), "--block", job["block"]]
    else:
        command = ["resume", str(run)]
    return subprocess.run([sys.executable, "-B", str(MIXED / "mixed.py"), *command],
                          cwd=MIXED, check=False).returncode


def run_phase(plan, phase, retry_id):
    states = job_states(plan, phase)
    if phase != "pilot":
        if not all(state == "complete" for _, _, state in job_states(plan, "pilot")):
            raise ValueError("Complete all three Step 8 pilot societies first.")
        # Also checks the stored ratings, model versions, seats and matched inputs.
        report(plan, "pilot")
        if all(path is None for _, path, _ in states):
            if input(f"Review the pilot report, then type RUN to start the 24 {phase} societies: ").strip() != "RUN":
                print("The saved plan is ready.")
                return 0
    if retry_id is not None:
        matches = [(job, path) for job, path, state in states
                   if job["id"] == retry_id and state == "simulation_stopped"]
        if (len(matches) != 1 or not recorded_runtime_failure(matches[0][1])
                or sum(not is_original_rounding_stop(attempt, plan) for attempt in attempt_dirs(matches[0][0])) != 1):
            raise ValueError("One explicit fresh retry is available for a logged simulation infrastructure failure.")
    incomplete = False
    for job, path, state in states:
        label = f"{phase} {job['id']} | {job['government']} | seed {job['seed']}"
        if state == "complete":
            audit_complete_run(path, job, plan)
            print(f"{label} | saved and verified", flush=True)
            continue
        if state in ("invalid_action", "invalid_assessment"):
            print(f"{label} | {state} | {path}", flush=True)
            incomplete = True
            if phase == "pilot":
                break
            continue
        if state == "simulation_stopped" and job["id"] != retry_id:
            print(f"{label} | simulation stopped | {path}", flush=True)
            print("Review the saved failure. A run with seven verified days can resume its questionnaire.")
            print("For a logged infrastructure crash before Day 7, see the explicit retry in START_HERE.md.")
            incomplete = True
            break
        runtime_check(plan)
        if state == "assessment_pending":
            verify_run_identity(path, job, plan)
            print(f"{label} | resuming saved questionnaire", flush=True)
        else:
            if state == "rounding_retry_pending":
                print(f"{label} | fresh retry after the verified rounding correction", flush=True)
            if path is not None:
                print(f"{label} | retaining failed attempt at {path}", flush=True)
            print(f"{label} | running seven days and assessments", flush=True)
        code = launch(job, path if state == "assessment_pending" else None)
        finished = attempt_dirs(job)
        current = finished[-1] if finished else None
        outcome = status_for(current)
        if code or outcome != "complete":
            print(f"{label} | {outcome} | exit {code} | {current}", flush=True)
            incomplete = True
            if phase == "pilot" or outcome not in ("invalid_action", "invalid_assessment"):
                break
    complete = report(plan, phase)
    return 0 if complete and not incomplete else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "pilot", "main", "extension", "report"))
    parser.add_argument("--supply", choices=("100", "125"), help="Supply for the optional extension")
    parser.add_argument("--phase", choices=tuple(SUPPLY), help="Specific report to generate")
    parser.add_argument("--retry-runtime", metavar="RUN_ID", help="One fresh attempt after a logged runtime crash")
    args = parser.parse_args(argv)
    if bool(args.supply) != (args.command == "extension"):
        parser.error("Specify --supply 100 or 125 only with extension.")
    if args.phase and args.command != "report":
        parser.error("--phase is a report option.")
    if args.retry_runtime and args.command not in ("pilot", "main", "extension"):
        parser.error("--retry-runtime applies to a live run.")
    try:
        use_local_scratch()
        plan = load_plan()
        if args.command == "check":
            check(plan)
            return 0
        RESULTS.mkdir(exist_ok=True)
        with exclusive(RESULTS):
            if args.command == "report":
                phases = [args.phase] if args.phase else ("pilot", "main")
                for phase in phases:
                    report(plan, phase)
                return 0
            phase = f"s{args.supply}" if args.command == "extension" else args.command
            return run_phase(plan, phase, args.retry_runtime)
    except (ValueError, KeyError, OSError, ModelError, EOFError, KeyboardInterrupt) as exc:
        print(f"Stopped: {exc or type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

