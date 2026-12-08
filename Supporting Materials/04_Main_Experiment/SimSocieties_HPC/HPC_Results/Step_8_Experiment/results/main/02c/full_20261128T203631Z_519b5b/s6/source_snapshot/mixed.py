"""Run the mixed society, replay its decisions, and score its saved resident states."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sys
from uuid import uuid4

from assessment_run import assess, exclusive, write_record
from engine import GOVERNMENTS, read_json
from instrument import ANCHORS, ITEM_IDS, validate_instrument
from provider import ModelError, ModelPool, SocietyProvider
from scripts import DemonstrationScript
from simulator import Simulator, utc_now
from world import BASE, load_config, verify_run


def questionnaire(args, fixture):
    if fixture:
        return {"form": "synthetic test only", "anchors": ANCHORS,
                "items": {str(i): f"This is synthetic test portrait number {i}." for i in ITEM_IDS}}
    profile = args.instrument or BASE / "instrument" / "pvq_rr.json"
    if not profile.is_file():
        raise ValueError(f"Prepare the questionnaire first using 01_prepare_questionnaire.cmd. Missing: {profile}")
    return validate_instrument(read_json(profile))


def status(root, state, **details):
    write_record(root / "PIPELINE_STATUS.json", {"status": state, "updated_utc": utc_now(), **details})


def measure(root, run, pool, instrument, mode, repeat):
    status(root, "verifying_simulation")
    verification = verify_run(run)
    print(f"Step 6 verified: {verification['days']} days, calls {verification['model_calls']}", flush=True)
    status(root, "assessing", step6=verification, mode=mode)
    measurement = assess(run, verification, pool, instrument, mode)
    repeat_result = None
    if mode == "full" and repeat and measurement["scored_profiles"] == measurement["planned_profiles"]:
        repeat_result = assess(run, verification, pool, instrument, "repeat")
    complete = measurement["scored_profiles"] == measurement["planned_profiles"]
    complete = complete and (repeat_result is None or repeat_result["scored_profiles"] == repeat_result["planned_profiles"])
    kind = "fixture" if pool.fixture else mode
    status(root, f"{kind}_complete" if complete else "assessment_incomplete", step6=verification,
           step7=measurement, repeat=repeat_result, mode=mode)
    return 0 if complete else 2


def start(args):
    config = load_config()
    instrument = questionnaire(args, args.fixture)
    mode = "smoke" if args.smoke else "full"
    prefix = "fx" if args.fixture else mode
    at = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    root = (args.results / f"{prefix}_{at}_{uuid4().hex[:6]}").resolve()
    root.mkdir(parents=True, exist_ok=False)
    run = root / "s6"
    print(f"Results: {root}", flush=True)
    with exclusive(root):
        try:
            status(root, "checking_models")
            pool = ModelPool(config["mix"], fixture=args.fixture)
            write_record(root / "RUN_PLAN.json", {"mode": mode, "fixture": args.fixture, "repeat": not args.no_repeat,
                "government": args.government, "supply": args.supply, "seed": args.seed, "block": args.block})
            pool.probe(root / "preflight")
            status(root, "running_simulation")
            provider = SocietyProvider(pool, config, run, args.seed, args.block,
                                       DemonstrationScript() if args.fixture else None)
            sim = Simulator(config, args.government, args.supply, args.seed, provider, run, args.block,
                            execution="fixture" if args.fixture else "live", day_limit=1 if args.smoke else 7)
            write_record(run / "MODEL_PINS.json", pool.pins)
            simulation = sim.run()
            if simulation.get("failure"):
                raise ModelError(simulation["failure"])
            return measure(root, run, pool, instrument, mode, not args.no_repeat)
        except (Exception, KeyboardInterrupt) as exc:
            status(root, "stopped", reason=str(exc) or type(exc).__name__)
            raise


def find_previous(directory):
    eligible = []
    for root in directory.iterdir():
        checkpoint = root / "s6/STATUS.json"
        if not checkpoint.is_file() or not (root / "RUN_PLAN.json").is_file():
            continue
        stats = read_json(checkpoint)
        plan = read_json(root / "RUN_PLAN.json")
        if stats["status"] == "live_engineering_complete" and plan["mode"] == "full":
            eligible.append(root)
    if not eligible:
        raise ValueError("No completed live seven-day simulation found. Run 03_run_mixed_steps_6_7.cmd first.")
    return sorted(eligible)[-1]


def resume(args):
    root = (args.run or find_previous(args.results)).resolve()
    run = root / "s6"
    saved = read_json(root / "RUN_PLAN.json")
    instrument = questionnaire(args, saved["fixture"])
    with exclusive(root):
        try:
            config = read_json(run / "resolved_config.json")
            pool = ModelPool(config["mix"], fixture=saved["fixture"])
            return measure(root, run, pool, instrument, saved["mode"], saved["repeat"])
        except (Exception, KeyboardInterrupt) as exc:
            status(root, "stopped", reason=str(exc) or type(exc).__name__)
            raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=BASE / "results")
    parser.add_argument("--instrument", type=Path, help="Prepared instrument JSON")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("--smoke", action="store_true", help="One mixed day with sample assessments")
    run.add_argument("--fixture", action="store_true", help="Use synthetic replies and no Ollama")
    run.add_argument("--no-repeat", action="store_true", help="Skip sample repeats after the full assessment")
    run.add_argument("--government", choices=GOVERNMENTS, default="assembly")
    run.add_argument("--supply", type=float, choices=(0.75, 1.0, 1.25), default=0.75)
    run.add_argument("--seed", type=int, default=20261113)
    run.add_argument("--block", default="mixed_integration_1")
    continuing = sub.add_parser("resume")
    continuing.add_argument("run", type=Path, nargs="?", help="Outer result folder containing s6 and s7")
    verify = sub.add_parser("verify")
    verify.add_argument("run", type=Path, help="Outer result folder containing s6 and s7")
    args = parser.parse_args(argv)
    try:
        if args.command == "run":
            return start(args)
        if args.command == "resume":
            return resume(args)
        with exclusive(args.run):
            receipt = verify_run(args.run / "s6")
        print(f"Verified {receipt['days']} days and model call counts {receipt['model_calls']}")
        return 0
    except (OSError, ValueError, KeyError, ModelError, KeyboardInterrupt) as exc:
        parser.exit(1, f"Mixed run stopped: {exc or type(exc).__name__}\n")


if __name__ == "__main__":
    sys.exit(main())
