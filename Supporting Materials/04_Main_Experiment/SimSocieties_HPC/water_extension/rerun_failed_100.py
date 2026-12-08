"""Repeat two failed 100% societies under the original protocol, outside the primary results."""

import argparse
import os
import re
import signal
import subprocess
from tempfile import NamedTemporaryFile

import queue_all as slurm_queue
import water

LEVEL = "100"
PHASE = "main"
SOCIETIES = {7: "03r", 11: "04c"}
JOB_NAME = "ssw-100-repro"
OUTPUT = water.ROOT / "reproductions" / LEVEL
FAILURES = {
    "03r": "Offer plus gift exceeds own official allocation",
    "04c": "reserve_amount exceeds available water or storage capacity",
}


def evidence(plan, society):
    job, run, state = water.lookup(plan, LEVEL, PHASE, society)
    if state != "invalid_action":
        raise ValueError(f"{society}: expected the original invalid-action stop, found {state}.")
    summary = water.hpc.read_json(run / "s6/SUMMARY.json")
    if FAILURES[society] not in summary["failure"]:
        raise ValueError(f"{society}: saved failure differs from the diagnosed water-limit violation.")
    water.hpc.verify_run_identity(run, job, plan)
    return run


def saved_reproduction(society):
    attempts = sorted((OUTPUT / society).glob("full_*"))
    return attempts[-1] if attempts else None


def submit(plan):
    user = os.environ["USER"]
    water.hpc.check_ready()
    water.require_complete(plan, LEVEL, "pilot")
    with slurm_queue.submission_lock():
        if any(job.name == JOB_NAME for job in slurm_queue.active_jobs(user)):
            raise ValueError("The 100% reproduction batch is already queued or running.")
        indices = []
        for index, society in SOCIETIES.items():
            evidence(plan, society)
            if saved_reproduction(society) is None:
                indices.append(str(index))
        if not indices:
            raise ValueError("Both reproductions already have saved attempts. Use status.")
        gpu = slurm_queue.h200_resource(user)
        batch = (water.ROOT / "job.sbatch").read_text(encoding="utf-8")
        # Slurm receives the existing GPU/Ollama setup with a separate entry point.
        setup, separator, _ = batch.partition('case "$mode" in\n')
        if not separator:
            raise ValueError("Could not locate dispatch in the uploaded water batch script.")
        driver = setup + 'python3 -B water_extension/rerun_failed_100.py run "$SLURM_ARRAY_TASK_ID"\n'
        (water.ROOT / "logs").mkdir(exist_ok=True)
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", suffix=".sbatch") as script:
            script.write(driver)
            script.flush()
            result = subprocess.run(
                ["sbatch", "--parsable", f"--account={slurm_queue.ACCOUNT}", "--partition=h200",
                 f"--gres=gpu:{gpu}:1", f"--job-name={JOB_NAME}", f"--array={','.join(indices)}%1",
                 *slurm_queue.ARRAY_LOGS, script.name, LEVEL, PHASE, "reproduction"],
                text=True, capture_output=True, cwd=water.PROJECT,
            )
        if result.returncode:
            raise ValueError(result.stderr.strip() or result.stdout.strip() or "Slurm submission failed.")
        number = result.stdout.strip().split(";", 1)[0]
        if not re.fullmatch(r"[1-9][0-9]*", number):
            raise ValueError(f"Check squeue before trying again. Unexpected sbatch output: {result.stdout.strip()}")
        print(f"Submitted reproduction batch {number}. Tasks: {', '.join(indices)}.")
        print(f"Check the queue with squeue -r -j {number}")


def run(plan, index):
    society = SOCIETIES[index]
    water.hpc.require_h200_job()
    original = evidence(plan, society)
    if saved_reproduction(society) is not None:
        raise ValueError(f"{society} already has a saved reproduction. Use status.")
    signal.signal(signal.SIGTERM, water.hpc.stop_signal)
    water.hpc.use_job_port()
    print(f"Original failed run: {original}", flush=True)
    print(f"Reproduction outputs: {OUTPUT / society}", flush=True)
    original_destination = water.destination

    def reproduction_destination(level, phase, key):
        if (level, phase, key) == (LEVEL, PHASE, society):
            return OUTPUT / society
        return original_destination(level, phase, key)

    water.destination = reproduction_destination
    try:
        return water.run_one(plan, LEVEL, PHASE, society, "fresh")
    finally:
        water.destination = original_destination


def status():
    for society in SOCIETIES.values():
        run = saved_reproduction(society)
        print(f"{society}: {water.hpc.status_for(run)}")
        if run is not None:
            print(f"  {run}")
            receipt = run / "PIPELINE_STATUS.json"
            if receipt.is_file():
                reason = water.hpc.read_json(receipt).get("reason")
                if reason:
                    print(f"  {reason}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("submit")
    commands.add_parser("status")
    run_args = commands.add_parser("run")
    run_args.add_argument("index", type=int, choices=SOCIETIES)
    args = parser.parse_args()
    try:
        plan = water.hpc.load_plan()
        if args.command == "submit":
            submit(plan)
        elif args.command == "status":
            status()
        else:
            return run(plan, args.index)
    except (OSError, ValueError, KeyError, water.hpc.provider.ModelError, KeyboardInterrupt) as error:
        parser.exit(1, f"Stopped: {error or type(error).__name__}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
