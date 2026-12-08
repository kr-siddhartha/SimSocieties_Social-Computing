"""Windows-friendly CLI. All simulations here are scripted and CPU-only."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

from engine import GOVERNMENTS, canonical, check_references, read_json
from scripts import DemonstrationScript, FileScript
from simulator import Simulator, utc_now, write_json

BASE = Path(__file__).resolve().parent


def results_root():
    path = BASE / "results"
    path.mkdir(exist_ok=True)
    return path


def new_output(label):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return results_root() / f"{label}_{stamp}_{uuid.uuid4().hex[:8]}"


def software_tests():
    output = new_output("software_tests")
    output.mkdir()
    command = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"]
    completed = subprocess.run(command, cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = completed.stdout + completed.stderr
    (output / "software_tests.txt").write_text(log, encoding="utf-8")
    write_json(output / "STATUS.json", {"status": "software_tests_passed" if completed.returncode == 0 else "software_tests_failed",
                                        "exit_code": completed.returncode, "python": sys.version, "command": command})
    print(log)
    print(f"Software test evidence: {output}")
    return completed.returncode


def check_matched(summaries, output):
    first = summaries[0]
    by_ratio = {}
    for summary in summaries:
        if summary["status"] != "scripted_simulation_complete" or summary["completed_days"] != 7:
            raise ValueError("A required scripted run is incomplete")
        if abs(summary["whole_run_accounting_error"]) > 1e-8:
            raise ValueError("Whole-run water conservation failed")
        if summary["population"] != first["population"]:
            raise ValueError("Matched population differs")
        by_ratio.setdefault(summary["supply_ratio"], []).append(summary)
    for ratio, group in by_ratio.items():
        if sorted(s["government"] for s in group) != sorted(GOVERNMENTS):
            raise ValueError(f"Missing or duplicate government at supply {ratio}")
        if any(s["inflow_schedule"] != group[0]["inflow_schedule"] for s in group):
            raise ValueError("Matched inflow schedules differ")
        if any(s["seed"] != first["seed"] or s["block"] != first["block"] for s in group):
            raise ValueError("Matched block or seed differs")
    # Compare display orders for the same day/round across every government/ratio.
    reference = None
    for run in sorted(output.iterdir()):
        if not run.is_dir():
            continue
        events = [json.loads(line) for line in (run / "public_events.jsonl").read_text(encoding="utf-8").splitlines()]
        orders = {(e["day"], e["kind"]): e["data"]["display_order"]
                  for e in events if e["kind"] in ("initial_proposal", "reply", "final_proposal")}
        if reference is not None and orders != reference:
            raise ValueError("Matched message display orders differ")
        reference = orders


def demo(config, seed, all_supplies=False):
    output = new_output("all_supplies" if all_supplies else "scarcity")
    output.mkdir()
    summaries = []
    ratios = [0.75, 1.0, 1.25] if all_supplies else [0.75]
    # Scarcity is always first. Do not advance to other supplies on a failed run.
    try:
        for ratio in ratios:
            for government in GOVERNMENTS:
                name = f"supply_{ratio:g}_{government}"
                summary = Simulator(config, government, ratio, seed, DemonstrationScript(), output / name).run()
                summaries.append(summary)
                print(f"{name}: {summary['status']}; days={summary['completed_days']}; "
                      f"accounting error={summary['whole_run_accounting_error']:.3g}")
                if summary["status"] != "scripted_simulation_complete":
                    raise ValueError(summary["failure"])
        check_matched(summaries, output)
        write_json(output / "BATCH_STATUS.json", {"status": "scripted_batch_complete", "runs": summaries,
                                                  "matched_population_and_display_orders_checked": True})
        print(f"Scripted engineering batch complete: {output}")
        return 0
    except Exception as exc:
        write_json(output / "BATCH_STATUS.json", {"status": "technically_incomplete", "failure": str(exc), "runs": summaries})
        print(f"STOPPED: {exc}\nEvidence: {output}", file=sys.stderr)
        return 1


def replay(config, path, output=None):
    provider = FileScript(path)
    doc = provider.document
    run_path = output or new_output("replay")
    summary = Simulator(config, doc["government"], doc["supply_ratio"], doc["seed"], provider,
                        run_path, doc["block"]).run()
    return summary, run_path


def verify_run(config, run):
    """Replay saved decisions and compare deterministic evidence, not just totals."""
    run = Path(run).resolve()
    if read_json(run / "STATUS.json")["status"] != "scripted_simulation_complete":
        raise ValueError(f"Cannot verify incomplete run: {run}")
    hashes = read_json(run / "source_hashes.json")
    for relative, expected in hashes.items():
        path = (run / "source_snapshot" / relative).resolve()
        if not path.is_relative_to((run / "source_snapshot").resolve()):
            raise ValueError("Unsafe path in source manifest")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Saved source snapshot changed: {relative}")
    with tempfile.TemporaryDirectory(prefix="verify_", dir=results_root()) as temporary:
        regenerated = Path(temporary) / "replayed"
        summary, _ = replay(config, run / "decisions.json", regenerated)
        if summary["status"] != "scripted_simulation_complete":
            raise ValueError(f"Replay failed: {summary['failure']}")
        for name in ("public_events.jsonl", "private_choices_ANALYST.json", "daily_totals.csv",
                     "decisions.json", *(f"day_{day:02d}.json" for day in range(1, 8))):
            if (run / name).read_bytes() != (regenerated / name).read_bytes():
                raise ValueError(f"Saved evidence differs from deterministic replay: {run / name}")
        for checkpoint in (run / "checkpoints").glob("*.json"):
            if checkpoint.read_bytes() != (regenerated / "checkpoints" / checkpoint.name).read_bytes():
                raise ValueError(f"Checkpoint differs: {checkpoint}")
        old_summary = read_json(run / "SUMMARY.json")
        if old_summary != summary:
            raise ValueError(f"Summary differs: {run}")
    print(f"Verified deterministic replay, water records, voting, checkpoints and source snapshot: {run}")


def verify_path(config, path):
    path = Path(path).resolve()
    if (path / "BATCH_STATUS.json").is_file():
        status = read_json(path / "BATCH_STATUS.json")
        if status["status"] != "scripted_batch_complete":
            raise ValueError("Batch is incomplete")
        runs = sorted(p for p in path.iterdir() if p.is_dir() and (p / "SUMMARY.json").is_file())
        if len(runs) not in (3, 9) or len(runs) != len(status["runs"]):
            raise ValueError("Missing batch run folders")
        for run in runs:
            verify_run(config, run)
        summaries = [read_json(run / "SUMMARY.json") for run in runs]
        if sorted(summaries, key=canonical) != sorted(status["runs"], key=canonical):
            raise ValueError("Batch status does not match run summaries")
        check_matched(summaries, path)
    else:
        verify_run(config, path)


def latest_simulation():
    paths = [p for p in results_root().iterdir() if p.is_dir() and
             ((p / "BATCH_STATUS.json").is_file() or (p / "SUMMARY.json").is_file())]
    if not paths:
        raise ValueError("No simulation results yet. Run launcher 02 first.")
    return max(paths, key=lambda p: p.stat().st_mtime_ns)


def verify_and_save(config, path):
    output = new_output("verification")
    output.mkdir()
    record = {"target": str(Path(path).resolve()), "started_utc": utc_now(),
              "checks": "deterministic_replay_records_checkpoints_summary_source_hashes_and_batch_matching"}
    try:
        verify_path(config, path)
    except Exception as exc:
        write_json(output / "VERIFICATION.json", {**record, "status": "verification_failed", "error": str(exc),
                                                  "finished_utc": utc_now()})
        print(f"Verification evidence: {output}")
        raise
    write_json(output / "VERIFICATION.json", {**record, "status": "verification_passed", "finished_utc": utc_now()})
    print(f"Verification evidence: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=BASE.parent,
                        help="Parent project containing the three unchanged source references")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="Compare originals and snapshots with reviewed SHA256 hashes")
    sub.add_parser("test", help="Run offline tests and save their evidence")
    d = sub.add_parser("demo", help="Run matched scripted societies; no model or GPU")
    d.add_argument("--seed", type=int, required=True)
    d.add_argument("--all-supplies", action="store_true")
    r = sub.add_parser("replay", help="Run a full explicit decisions.json script")
    r.add_argument("script", type=Path)
    v = sub.add_parser("verify", help="Replay and audit an existing run or batch")
    v.add_argument("folder", type=Path, nargs="?", help="Omit to verify the newest simulation/batch")
    sub.add_parser("ready", help="Check references, test, run scarcity, then all supplies")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or later is required")
    try:
        config = check_references(args.project_root)
        print("Reviewed v0.3 references match. Scripted CPU-only kit; no model calls.")
        if args.command == "check":
            return 0
        if args.command == "test":
            return software_tests()
        if args.command == "demo":
            return demo(config, args.seed, args.all_supplies)
        if args.command == "replay":
            summary, output = replay(config, args.script)
            print(f"{summary['status']}: {output}")
            return 0 if summary["status"] == "scripted_simulation_complete" else 1
        if args.command == "verify":
            verify_and_save(config, args.folder or latest_simulation())
            return 0
        if args.command == "ready":
            code = software_tests()
            if code:
                return code
            code = demo(config, 20261113)
            if code:
                return code
            code = demo(config, 20261113, all_supplies=True)
            if not code:
                verify_and_save(config, latest_simulation())
            return code
    except Exception as exc:
        print(f"STOPPED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
