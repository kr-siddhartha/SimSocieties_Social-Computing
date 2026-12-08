"""Submit the reviewed SimSocieties water workflow as one Slurm job chain."""

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
from getpass import getuser
import os
from pathlib import Path
import re
import subprocess

import water

ACCOUNT = "rajesh.sharma"
STATE_DIR = water.ROOT / "queue_state"
RECEIPT = STATE_DIR / "jobs.json"
ARRAY_LOGS = ("--output=water_extension/logs/%x-%A_%a.out",
              "--error=water_extension/logs/%x-%A_%a.err")


@dataclass(frozen=True)
class QueuedJob:
    group: str
    task: str
    name: str
    state: str
    account: str
    partition: str


def slurm(*args):
    result = subprocess.run(args, cwd=water.PROJECT, capture_output=True, text=True)
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip() or f"exit {result.returncode}"
        raise ValueError(f"{args[0]} failed: {detail}")
    return result.stdout.strip()


def active_jobs(user):
    rows = slurm("squeue", "--noheader", "--array", f"--user={user}", "--format=%F|%i|%j|%t|%a|%P")
    return [QueuedJob(*line.strip().split("|")) for line in rows.splitlines() if line.strip()]


def job_id(value):
    if not re.fullmatch(r"[1-9][0-9]*", value):
        raise argparse.ArgumentTypeError("Use the numeric Slurm batch ID.")
    return value


@contextmanager
def submission_lock():
    # Share the same lock as the single-stage submit.sh.
    import fcntl

    with (water.ROOT / "submission.lock").open("a+b") as guard:
        try:
            fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError("Another water extension submission is in progress.") from error
        yield


def freeze_checksum():
    return water.hpc.read_json(water.hpc.PLAN)["checksum"]


def record_for(user):
    if not RECEIPT.is_file():
        raise ValueError("No submitted chain is recorded. Use the submit command first.")
    data = water.hpc.read_json(RECEIPT)
    if data["user"] != user or data["plan_checksum"] != freeze_checksum():
        raise ValueError("The chain receipt belongs to a different HPC login or frozen plan.")
    return data


def write_receipt(data):
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    water.hpc.write_record(RECEIPT, data)


def h200_resource(user):
    scratch = Path("/scratch") / user / "SimSocieties_HPC_assets"
    if not os.access(scratch / "ollama-0.40.13/bin/ollama", os.X_OK) or not (scratch / "models").is_dir():
        raise ValueError("The staged Ollama runtime or model cache is missing. See the Windows HPC guide.")
    advertised = slurm("sinfo", "-h", "-p", "h200", "-o", "%G")
    matched = re.search(r"gpu:([A-Za-z0-9_.-]*[hH]200[A-Za-z0-9_.-]*):", advertised)
    return matched.group(1) if matched else "h200"


def baseline_pilots(plan, active, requested):
    pilots = list(water.states(plan, "100", "pilot"))
    running = {job.group for job in active if job.name == "ssw-100-pilot"}
    if any(job.name.startswith("ssw-") and (job.group not in running or job.name != "ssw-100-pilot")
           for job in active):
        raise ValueError("Another water extension stage is already in the Slurm queue. Check squeue.")
    if all(state == "complete" for _, _, state in pilots) and not running:
        for job, run, _ in pilots:
            water.hpc.audit_complete_run(run, job, plan)
        return "saved", None
    if requested is None and not running and all(state == "pending" for _, _, state in pilots):
        return "new", None
    if requested is None and len(running) == 1:
        requested, = running
    if not requested or running != {requested}:
        raise ValueError("Provide the active 100% pilot batch ID, or finish recovery for the three pilots first.")
    tasks = [job for job in active if job.group == requested]
    if any(job.name != "ssw-100-pilot" or job.account != ACCOUNT or job.partition != "h200"
           or not re.fullmatch(rf"{requested}_[123]", job.task) for job in tasks):
        raise ValueError("This job ID must be the existing 100% H200 pilot array under rajesh.sharma.")
    return "existing", requested


def confirm_unstarted(plan):
    groups = (("100", "main"), ("125", "pilot"), ("125", "main"))
    for level, phase in groups:
        started = [job["id"] for job, _, state in water.states(plan, level, phase) if state != "pending"]
        if started:
            raise ValueError(f"{level}% {phase} already has saved runs: {', '.join(started)}. "
                             "Use the original stage-by-stage guide to continue.")


def submit_group(data, gpu, level, stage, predecessor=None, *, startup_hold=False):
    phase = "pilot" if stage == "pilot" else "main"
    name = f"ssw-{level}-{'01a' if stage == 'first' else phase}"
    options = ["--parsable", f"--account={ACCOUNT}", "--partition=h200", f"--gres=gpu:{gpu}:1", f"--job-name={name}"]
    if predecessor:
        options.extend((f"--dependency=afterok:{predecessor}", "--kill-on-invalid-dep=yes"))
    if stage == "first" or startup_hold:
        options.append("--hold")
    if stage == "first":
        arguments = ("fresh", "01a")
    else:
        indices = "1-3" if phase == "pilot" else "2-24"
        options.extend((f"--array={indices}%1", *ARRAY_LOGS))
        arguments = ("array",)
    response = slurm("sbatch", *options, "water_extension/job.sbatch", level, phase, *arguments)
    number = job_id(response.split(";", 1)[0])
    print(f"{level}% {stage}: submitted {number}", flush=True)
    data["jobs"][f"{level}-{stage}"] = {"id": number, "name": name, "afterok": predecessor, "external": False}
    write_receipt(data)
    return number


def submit_chain(plan, user, requested):
    if RECEIPT.is_file() and not record_for(user).get("cleared"):
        raise ValueError("A chain already has a receipt. Use jobs to see its IDs before submitting again.")
    water.hpc.check_ready()
    confirm_unstarted(plan)
    source, previous = baseline_pilots(plan, active_jobs(user), requested)
    gpu = h200_resource(user)
    (water.ROOT / "logs").mkdir(exist_ok=True)
    data = {"user": user, "plan_checksum": freeze_checksum(), "ready": False, "cleared": False,
            "pilot_source": source, "review_released": [], "jobs": {}}
    if source == "existing":
        data["jobs"]["100-pilot"] = {"id": previous, "name": "ssw-100-pilot", "external": True}
        print(f"100% pilot: reusing batch {previous}", flush=True)
    if source == "saved":
        print("100% pilot: all three are already saved and verified.", flush=True)
    write_receipt(data)
    if source == "new":
        previous = submit_group(data, gpu, "100", "pilot", startup_hold=True)
    for level in water.LEVELS:
        if level == "125":
            previous = submit_group(data, gpu, level, "pilot", previous)
        previous = submit_group(data, gpu, level, "first", previous)
        previous = submit_group(data, gpu, level, "remaining", previous)
    data["ready"] = True
    write_receipt(data)
    if source == "new":
        slurm("scontrol", "release", data["jobs"]["100-pilot"]["id"])
    print("Full chain queued. The two 01a jobs are held for pilot review.")


def release_review(plan, user, level):
    data = record_for(user)
    if not data["ready"] or data["cleared"]:
        raise ValueError("The full chain must be queued before a review can be released.")
    if level in data["review_released"]:
        print(f"{level}% review release is already recorded.")
        return
    water.choose(plan, level, "first")
    saved = water.ROOT / "reports" / level / "pilot" / "summary.json"
    if not saved.is_file():
        raise ValueError(f"Generate and review the {level}% pilot report before release.")
    summary = water.hpc.read_json(saved)
    expected = {(job["id"], job["seed"], job["government"], job["supply"])
                for job in water.schedule(plan, level, "pilot")}
    actual = {(row["id"], row["seed"], row["government"], row["supply"]) for row in summary["societies"]}
    if summary["phase"] != "pilot" or summary["complete"] is not True or actual != expected:
        raise ValueError(f"The saved {level}% pilot report is incomplete or differs from the frozen plan.")
    first = data["jobs"][f"{level}-first"]
    if not any(job.group == first["id"] and job.name == first["name"] and job.state == "PD"
               and job.account == ACCOUNT and job.partition == "h200" for job in active_jobs(user)):
        raise ValueError(f"Job {first['id']} is no longer pending. See jobs and the Slurm logs for its outcome.")
    slurm("scontrol", "release", first["id"])
    data["review_released"].append(level)
    write_receipt(data)
    print(f"{level}% pilot review recorded. Released 01a, job {first['id']}.")
    print("The remaining 23 are already queued and depend on the verified 01a run.")


def print_jobs(user):
    data = record_for(user)
    jobs = data["jobs"]
    if not jobs:
        print("The receipt contains no submitted job IDs.")
        return
    for stage, row in jobs.items():
        label = " (existing pilot batch)" if row["external"] else ""
        print(f"{stage}: {row['id']}{label}")
    ids = ",".join(row["id"] for row in jobs.values())
    print(f"Queued/running: squeue -r -j {ids}")
    print(f"Accounting:     sacct -j {ids} --format=JobID,JobName,State,Elapsed,ExitCode")
    if not data["ready"]:
        print("Submission was incomplete. Use cancel-pending to clear recorded waiting jobs before retrying.")


def cancel_pending(user):
    data = record_for(user)
    owned = {(row["id"], row["name"]) for row in data["jobs"].values() if not row["external"]}
    pending = [job.task for job in active_jobs(user) if (job.group, job.name) in owned and job.state == "PD"
               and job.account == ACCOUNT and job.partition == "h200"]
    if pending:
        slurm("scancel", "--state=PENDING", f"--user={user}", *pending)
        print(f"Sent cancellation for {len(pending)} pending tasks from this chain.")
    else:
        print("There were no matching pending tasks from this chain.")
    data["cleared"] = True
    write_receipt(data)
    print("Check squeue before running a recovery or submitting further jobs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    start = sub.add_parser("submit")
    start.add_argument("pilot_job", nargs="?", type=job_id)
    release = sub.add_parser("release")
    release.add_argument("level", choices=water.LEVELS)
    sub.add_parser("jobs")
    sub.add_parser("cancel-pending")
    args = parser.parse_args()
    try:
        user = getuser()
        if args.command == "jobs":
            print_jobs(user)
            return 0
        with submission_lock():
            if args.command == "submit":
                submit_chain(water.hpc.load_plan(), user, args.pilot_job)
            elif args.command == "release":
                release_review(water.hpc.load_plan(), user, args.level)
            else:
                cancel_pending(user)
    except (OSError, ValueError, KeyError, argparse.ArgumentTypeError, KeyboardInterrupt) as error:
        parser.exit(1, f"Stopped: {error or type(error).__name__}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
