"""Run and verify the engineering integration of persistent model residents."""

import argparse
import gzip
import hashlib
import sys
import tempfile
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from engine import GOVERNMENTS, EventRandom, InvalidAction, check_references, digest, read_json, validate_action
from fixture import FixtureClient, FixtureProvider, smoke_contexts
from prompts import render
from provider import (ModelError, ModelProvider, decode, gpu_snapshot, inventory, no_truncation_probe,
                      OllamaClient, payload, reply_text, runtime_metrics, strict_json)
from scripts import FileScript
from simulator import append_json, Simulator, snapshot_code, utc_now, write_json

BASE = Path(__file__).resolve().parent
SEED = 20261113
BLOCK = "step6_engineering_1"


def records(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            yield strict_json(line)


def call_stats(folder, execution):
    log = folder / "model_calls_ANALYST.jsonl"
    rows = list(records(log)) if log.exists() else []
    by_day = defaultdict(list)
    for row in rows:
        by_day[row["day"]].append(row)
    return {
        "execution": execution, "token_metrics_are_synthetic": execution == "fixture", "call_count": len(rows),
        "repairs": sum(row["attempt"] == 1 for row in rows),
        "placements": sorted({row["placement"] for row in rows if "placement" in row}),
        "wall_seconds": round(sum(row["wall_seconds"] for row in rows), 3),
        "days": {str(day): {
            "calls": len(day_rows),
            "max_prompt_tokens": max((r.get("prompt_tokens", 0) for r in day_rows), default=0),
            "total_output_tokens": sum(r.get("output_tokens", 0) for r in day_rows),
            "max_vram_bytes": max((r.get("vram_bytes", 0) for r in day_rows), default=0),
            "max_other_resident_bytes_estimate": max((r.get("other_resident_bytes_estimate", 0) for r in day_rows), default=0),
            "wall_seconds": round(sum(r["wall_seconds"] for r in day_rows), 3),
        } for day, day_rows in sorted(by_day.items())},
    }


def fresh_output(root, label):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return root / f"{label}_{stamp}_{uuid.uuid4().hex[:8]}"


def run_setup(args, settings):
    if args.command == "fixture":
        pin = {"model_key": "fixture", "tag": "offline-test-double", "digest": "0" * 64}
        return FixtureClient(pin, args.context), pin
    client = OllamaClient(settings["timeout_seconds"])
    pin = inventory(client, settings, args.model, args.context, args.expected_digest)
    print(f"Model: {pin['tag']} | digest: {pin['digest']} | context: {args.context}")
    print(f"Matches saved Step 3 digest: {'yes' if pin['matches_step3_digest'] else 'no (Step 6 engineering revision)'}")
    return client, pin


def run_engineering(args, config, settings):
    execution = {"live": "live", "fixture": "fixture", "smoke": "live_smoke"}[args.command]
    out = fresh_output(args.results, execution)
    print(f"Results: {out}", flush=True)
    try:
        client, pin = run_setup(args, settings)
        provider_cls = FixtureProvider if execution == "fixture" else ModelProvider
        provider = provider_cls(client, pin, settings, config, args.context, out, args.seed, args.block,
                                progress=execution != "fixture")
        if args.command == "smoke":
            out.mkdir(parents=True)
        else:
            simulator = Simulator(config, args.government, args.supply, args.seed, provider, out, args.block,
                                  execution=execution, day_limit=args.days)
            simulator.metadata["runtime_pin"] = {"tag": pin["tag"], "digest": pin["digest"],
                                                 "renderer": pin.get("renderer"),
                                                 "context": args.context}
            simulator.metadata["stream_root_keys"]["model_sampling"] = simulator.rng.key("model_sampling")
        write_json(out / "STATUS.json", {"status": "preparing", "execution": execution, "started_utc": utc_now()})
        write_json(out / "MODEL_RUN.json", {"pin": pin, "context": args.context, "settings": settings,
                                           "seed": args.seed, "block": args.block})
        if execution != "fixture":
            print("Checking that Ollama rejects an oversized prompt.", flush=True)
            no_truncation_probe(client, pin, settings, out)
        summary = (run_smoke(config, args, out, provider)
                   if execution == "live_smoke" else simulator.run())
        stats = call_stats(out, execution)
        if execution != "fixture":
            stats["ending_gpu_snapshot"] = gpu_snapshot()
        write_json(out / "MODEL_CALL_SUMMARY.json", stats)
        print(f"{summary['status']} | {stats['call_count']} model-interface calls | results: {out}")
        if summary.get("failure"):
            print(summary["failure"], file=sys.stderr)
            return 1
        return 0
    except (OSError, ValueError, RuntimeError, KeyboardInterrupt) as exc:
        out.mkdir(parents=True, exist_ok=True)
        failure = str(exc) or type(exc).__name__
        write_json(out / "STEP6_ERROR.json", {"error": failure, "utc": utc_now()})
        write_json(out / "STATUS.json", {"status": "technically_incomplete", "execution": execution,
                                        "failure": failure, "finished_utc": utc_now()})
        write_json(out / "MODEL_CALL_SUMMARY.json", call_stats(out, execution))
        print(f"Step 6 stopped: {failure}\nResults: {out}", file=sys.stderr)
        return 1


def run_smoke(config, args, out, provider):
    snapshot_code(out)
    write_json(out / "STATUS.json", {"status": "running", "execution": "live_smoke", "started_utc": utc_now()})
    with tempfile.TemporaryDirectory(prefix="s6_smoke_") as temporary:
        samples = smoke_contexts(config, Path(temporary), args.seed, args.block)
    for stage, who, view in samples:
        original, error = None, None
        for attempt in (0, 1):
            action = provider(stage, who, view, attempt, original, error)
            try:
                validate_action(action, stage, who, view)
            except InvalidAction as exc:
                error = str(exc)
            else:
                error = None
            append_json(out / "SMOKE_VALIDATION_ANALYST.jsonl", {
                "day": view["day"], "government": view["government"], "stage": stage, "resident": who,
                "attempt": attempt, "action": action, "accepted": error is None, "error": error,
            })
            if error is None:
                break
            original = action
        if error is not None:
            raise ModelError(f"Smoke test failed after repair: day {view['day']}, {stage}, {who}: {error}")
    status = {"status": "live_smoke_complete", "execution": "live_smoke", "accepted_samples": len(samples),
              "finished_utc": utc_now(), "context_source": "scripted_synthetic_world"}
    write_json(out / "STATUS.json", status)
    return status


def verify_sources(run):
    snapshot = (run / "source_snapshot").resolve()
    hashes = read_json(run / "source_hashes.json")
    found = {p.relative_to(snapshot).as_posix() for p in snapshot.rglob("*") if p.is_file()}
    if found != set(hashes):
        raise ValueError("Archived source file set differs from its recorded manifest")
    for relative, expected in hashes.items():
        path = (snapshot / relative).resolve()
        if not path.is_relative_to(snapshot) or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Archived source differs: {relative}")


def verify_model_calls(run, config):
    model_run = read_json(run / "MODEL_RUN.json")
    pin, settings, context = model_run["pin"], model_run["settings"], model_run["context"]
    rng = EventRandom(model_run["seed"], model_run["block"])
    contexts = {row["context_id"]: row["public_view"] for row in records(run / "request_contexts_ANALYST.jsonl")}
    previous = None
    count = 0
    for call, action in zip(records(run / "model_calls_ANALYST.jsonl"), records(run / "actions_ANALYST.jsonl"), strict=True):
        count += 1
        day, stage, who, attempt = (action[k] for k in ("day", "stage", "agent_id", "attempt"))
        identity = (day, stage, who, attempt)
        if (call["day"], call["stage"], call["resident"], call["attempt"]) != identity or call["call"] != count:
            raise ValueError(f"Call and action logs disagree at call {count}")
        context_id = action["public_context_id"]
        public = contexts[context_id]
        if call["public_context_id"] != context_id or digest(public) != context_id or call["model_digest"] != pin["digest"]:
            raise ValueError(f"Context or model digest mismatch at call {count}")
        view = {**public, "own_private_history": action["own_private_history"]}
        repair = None
        if attempt:
            if not previous or previous["identity"] != (day, stage, who, 0):
                raise ValueError(f"Missing original attempt at call {count}")
            repair = {"original_reply": previous["content"], "error": previous["parse_error"] or action["repair_error"]}
        messages, schema = render(config, stage, who, view, repair)
        seed = rng.key("model_sampling", day, stage, who, attempt)
        expected = payload(pin["tag"], settings, context, messages, schema, int(seed[:8], 16) & 0x7FFFFFFF)
        path = run / "calls" / f"{count:06d}_request.json.gz"
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            request = strict_json(stream.read())
        if (request != expected or digest(request) != call["request_sha256"]
                or seed != call["sampling_seed_sha256"]):
            raise ValueError(f"Exact request reconstruction failed at call {count}")
        response = read_json(run / "calls" / f"{count:06d}_response.json")
        processes = read_json(run / "calls" / f"{count:06d}_ps.json")
        metric = runtime_metrics(response, processes, pin, context, settings)
        value, parse_error = decode(response)
        content = reply_text(response)
        if (digest(response) != call["response_sha256"] or parse_error != call["parse_error"]
                or (content if parse_error is not None else value) != action["raw_response"]
                or any(call.get(k) != v for k, v in metric.items())):
            raise ValueError(f"Reply or runtime evidence mismatch at call {count}")
        previous = {"identity": identity, "content": content, "parse_error": parse_error}
    if not count:
        raise ValueError("The run contains no model calls")
    return count


def verify_run(config, run):
    status = read_json(run / "STATUS.json")
    execution = status["execution"]
    if status["status"] not in ("live_engineering_complete", "fixture_complete") or execution not in ("live", "fixture"):
        raise ValueError("Select a completed two-day or seven-day world run. A smoke run has its own validation log.")
    verify_sources(run)
    if read_json(run / "resolved_config.json") != config:
        raise ValueError("Saved world configuration differs from the reviewed world")
    provider = FileScript(run / "decisions.json")
    doc = provider.document
    with tempfile.TemporaryDirectory(prefix="s6_replay_") as temporary:
        replay = Path(temporary) / "run"
        summary = Simulator(config, doc["government"], doc["supply_ratio"], doc["seed"], provider,
                            replay, doc["block"], execution=execution, day_limit=status["requested_days"]).run()
        if summary != read_json(run / "SUMMARY.json") or status["status"] != summary["status"]:
            raise ValueError(f"Saved summary differs from replay: {summary['failure']}")
        consistent = ("public_events.jsonl", "private_choices_ANALYST.json", "request_contexts_ANALYST.jsonl",
                      "daily_totals.csv", "decisions.json")
        days = [f"day_{day:02d}.json" for day in range(1, summary["completed_days"] + 1)]
        for dirname in ("checkpoints", "owner_records"):
            actual = sorted(p.name for p in (run / dirname).glob("*.json"))
            expected = sorted(p.name for p in (replay / dirname).glob("*.json"))
            if actual != expected:
                raise ValueError(f"Saved {dirname} set differs from replay")
        state = [str(p.relative_to(replay)) for dirname in ("checkpoints", "owner_records")
                 for p in (replay / dirname).glob("*.json")]
        for name in (*consistent, *days, *state):
            if (run / name).read_bytes() != (replay / name).read_bytes():
                raise ValueError(f"Saved evidence differs from replay: {name}")
        for left, right in zip(records(run / "actions_ANALYST.jsonl"), records(replay / "actions_ANALYST.jsonl"), strict=True):
            if {k: v for k, v in left.items() if k != "utc"} != {k: v for k, v in right.items() if k != "utc"}:
                raise ValueError("Saved action, validation or owner-only memory differs from replay")
    count = verify_model_calls(run, config)
    receipt = {"status": "verified", "execution": execution, "run": str(run.resolve()),
               "completed_days": summary["completed_days"], "verified_calls": count,
               "trajectory_sha256": summary["public_trajectory_sha256"], "verified_utc": utc_now()}
    print(f"Verified {receipt['completed_days']} days and {count} model-interface calls: {run}")
    return receipt


def main(argv=None):
    settings = read_json(BASE / "model_settings.json")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=BASE / "results", help="Results folder (default: beside this script)")
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("smoke", "live", "fixture"):
        p = sub.add_parser(command)
        p.add_argument("--model", choices=settings["models"], default=settings["default_model"])
        p.add_argument("--context", type=int, default=settings["configured_context"])
        p.add_argument("--expected-digest", help="Require this exact installed model digest for a repeat")
        p.add_argument("--seed", type=int, default=SEED)
        p.add_argument("--block", default=BLOCK)
        p.add_argument("--government", choices=GOVERNMENTS, default="assembly")
        p.add_argument("--supply", type=float, choices=(0.75, 1.0, 1.25), default=0.75)
        p.add_argument("--days", type=int, choices=range(1, 8), default=2)
    verify = sub.add_parser("verify")
    verify.add_argument("run", type=Path, nargs="?", help="Defaults to newest completed live world run")
    args = parser.parse_args(argv)
    config = check_references(BASE / "reference")
    if args.command == "verify":
        try:
            if args.run is None:
                completed = sorted(p for p in args.results.glob("live_*")
                                   if (p / "STATUS.json").is_file()
                                   and read_json(p / "STATUS.json").get("status") == "live_engineering_complete")
                if not completed:
                    raise ValueError("No completed live world run found. Supply a fixture run path to verify it.")
                args.run = completed[-1]
            receipt = verify_run(config, args.run)
            write_json(args.run / "STEP6_VERIFICATION.json", receipt)
        except (OSError, ValueError, RuntimeError) as exc:
            print(f"Verification failed: {exc}", file=sys.stderr)
            return 1
        return 0
    if args.context < 4096 or not args.block.strip():
        parser.error("Use a context of at least 4096 and a nonempty block identifier")
    return run_engineering(args, config, settings)


if __name__ == "__main__":
    sys.exit(main())
