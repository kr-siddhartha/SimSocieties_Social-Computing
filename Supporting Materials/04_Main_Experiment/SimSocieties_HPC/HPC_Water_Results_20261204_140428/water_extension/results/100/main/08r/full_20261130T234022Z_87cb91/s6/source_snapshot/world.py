"""Build and replay a 16-resident mixed-model society."""

import json
from pathlib import Path
import tempfile

from engine import EventRandom, check_references, digest, read_json
from instrument import sha256
from measurement import CHECKPOINTS
from prompts import render
from provider import build_request, decode, read_call, reply_text, runtime_metrics
from scripts import FileScript
from simulator import Simulator, write_json

BASE = Path(__file__).resolve().parent


def load_config():
    config = check_references(BASE / "reference")
    settings = read_json(BASE / "mixed_settings.json")
    roster = read_json(BASE / "reference/Step_6_Model_Roster.json")["models"]
    if {m["id"] for m in roster} != set(settings["models"]) or len(roster) != 4:
        raise ValueError("The mix must use the four project-selected models.")
    for model in roster:
        settings["models"][model["id"]].update(tag=model["runtime_reference"], step3_digest=model["digest"])
    config.update(design_id="mixed_steps_6_7_v1", mix=settings)
    config["population"].update(count=16, need_counts=[4, 8, 4], need_counts_within_each_profile=[1, 2, 1],
                                disposition_sentences=settings["disposition_sentences"])
    for profile in config["population"]["profiles"].values():
        profile["count"] = 4
    config["governance"].update(assembly_binding_voters=16,
                                council_selection="seeded_eight_members_two_per_model_and_profile")
    config["inference"].update(same_model_for_all_residents_in_society=False,
                               model_assignment="one_resident_per_model_and_profile_pair")
    return config


def read_lines(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def verify_source(run):
    hashes = read_json(run / "source_hashes.json")
    sources = run / "source_snapshot"
    present = {path.relative_to(sources).as_posix() for path in sources.rglob("*") if path.is_file()}
    if present != set(hashes):
        raise ValueError("Saved source inventory differs from its manifest.")
    for name, expected in hashes.items():
        if sha256(sources / name) != expected:
            raise ValueError(f"Saved source hash mismatch: {name}")
        if name.endswith(".py") and sha256(BASE / name) != expected:
            raise ValueError(f"Current verification code differs from source used for the run: {name}")


def verify_model_calls(run, config, summary, pins, actions):
    views = {r["context_id"]: r["public_view"] for r in read_lines(run / "request_contexts_ANALYST.jsonl")}
    calls = read_lines(run / "model_calls_ANALYST.jsonl")
    count = len(calls)
    roster = {row["id"]: row["model_id"] for row in summary["population"]}
    counts = dict.fromkeys(pins, 0)
    rng = EventRandom(summary["seed"], summary["block"])
    settings = config["mix"]["runtime"]
    previous = None
    if count != len(actions) or count != summary["accepted_actions"] + summary["failed_attempts"]:
        raise ValueError("Number of model calls does not match the action log.")
    if {p.name for p in (run / "calls").glob("*.json.gz")} != {f"{i:05d}.json.gz" for i in range(1, count + 1)}:
        raise ValueError("Archived model call files are missing or unexpected.")
    for i, (call, action) in enumerate(zip(calls, actions, strict=True), 1):
        who = action["agent_id"]
        day, stage, attempt = action["day"], action["stage"], action["attempt"]
        identity = (day, stage, who, attempt)
        model_id, public_hash = roster[who], action["public_context_id"]
        if (call["day"], call["stage"], call["resident"], call["attempt"]) != identity or call["call"] != i:
            raise ValueError(f"Model and action audit indices disagree at call {i}.")
        pin = pins[model_id]
        if (call["model_id"], call["model_digest"], call["public_context_id"]) != (model_id, pin["digest"], public_hash):
            raise ValueError(f"Model routing or context mismatch at call {i}.")
        public = views[public_hash]
        if digest(public) != public_hash:
            raise ValueError(f"Frozen public state hash mismatch at call {i}.")
        repair = None
        if attempt:
            if not previous or previous[0] != (day, stage, who, 0):
                raise ValueError(f"Repair has no corresponding original call at {i}.")
            repair = {"original_reply": previous[1], "error": previous[2] or action["repair_error"]}
        view = {**public, "own_private_history": action["own_private_history"]}
        messages, schema = render(config, stage, who, view, repair)
        seed_key = rng.key("mixed_action_sampling", day, stage, who, attempt)
        seed = int(seed_key[:8], 16) & 0x7FFFFFFF
        endpoint, request = build_request(pin, settings, settings["configured_context"], messages, schema, seed)
        archive = read_call(run / "calls" / f"{i:05d}.json.gz")
        fields = {"endpoint": endpoint, "seed_key": seed_key, "request_sha256": digest(request),
                  "model_id": model_id, "model_digest": pin["digest"], "public_context_id": public_hash}
        if (archive["request"] != request or call["file"] != f"{i:05d}.json.gz"
                or any(archive[k] != v or call[k] != v for k, v in fields.items())):
            raise ValueError(f"Cannot reconstruct exact model request at call {i}.")
        response = archive["response"]
        value, error = decode(response, endpoint)
        text = reply_text(response, endpoint)
        if (text if error else value) != action["raw_response"] or error != call["parse_error"]:
            raise ValueError(f"Archived response differs from accepted action input at call {i}.")
        metrics = runtime_metrics(response, archive["runtime"], pin, settings["configured_context"], settings)
        if archive["metrics"] != metrics or any(call[k] != v for k, v in metrics.items()):
            raise ValueError(f"Runtime evidence differs at call {i}.")
        previous = identity, text, error
        counts[model_id] += 1
    if not all(counts.values()):
        raise ValueError("A pinned model did not participate in the simulation.")
    return counts


def verify_run(run):
    saved_status = read_json(run / "STATUS.json")
    execution = saved_status["execution"]
    expected = {"live": "live_engineering_complete", "fixture": "fixture_complete"}[execution]
    if saved_status["status"] != expected:
        raise ValueError("Select a completed mixed simulation.")
    verify_source(run)
    config = read_json(run / "resolved_config.json")
    if config != load_config():
        raise ValueError("Current code or mixed configuration differs from the saved experiment.")
    pins = read_json(run / "MODEL_PINS.json")
    if (set(pins) != set(config["mix"]["models"])
            or any((pins[k]["tag"], pins[k]["digest"], pins[k]["transport"]) !=
                   (v["tag"], v["step3_digest"], v["transport"]) for k, v in config["mix"]["models"].items())):
        raise ValueError("Saved model pins do not match the four-model roster.")
    provider = FileScript(run / "decisions.json")
    d = provider.document
    days = saved_status["requested_days"]
    actions = read_lines(run / "actions_ANALYST.jsonl")
    with tempfile.TemporaryDirectory(prefix="mixed_replay_") as scratch:
        replay = Path(scratch) / "run"
        result = Simulator(config, d["government"], d["supply_ratio"], d["seed"], provider,
                           replay, d["block"], execution=execution, day_limit=days).run()
        if result["status"] != expected or result != read_json(run / "SUMMARY.json"):
            raise ValueError(f"Saved simulation differs from deterministic replay: {result.get('failure')}")
        for folder in ("checkpoints", "owner_records"):
            if {p.name for p in (replay / folder).glob("*.json")} != {p.name for p in (run / folder).glob("*.json")}:
                raise ValueError(f"Missing or unexpected files in {folder}.")
        files = ["public_events.jsonl", "daily_totals.csv", "private_choices_ANALYST.json",
                 "request_contexts_ANALYST.jsonl", *(f"day_{i:02d}.json" for i in range(1, days + 1))]
        files.extend(p.relative_to(replay) for folder in ("checkpoints", "owner_records")
                     for p in (replay / folder).glob("*.json"))
        for name in files:
            if (run / name).read_bytes() != (replay / name).read_bytes():
                raise ValueError(f"Replayed output differs: {name}")
        for old, new in zip(actions, read_lines(replay / "actions_ANALYST.jsonl"), strict=True):
            if {k: v for k, v in old.items() if k != "utc"} != {k: v for k, v in new.items() if k != "utc"}:
                raise ValueError("Action or owner-only private context differs during replay.")
    counts = verify_model_calls(run, config, result, pins, actions)
    checks = {name: sha256(run / "checkpoints" / f"{name}.json")
              for name, day in CHECKPOINTS.items() if day <= days}
    receipt = {"status": "verified", "execution": execution, "days": days, "model_calls": counts,
               "trajectory_sha256": result["public_trajectory_sha256"], "checkpoint_sha256": checks,
               "accounting_error": result["whole_run_accounting_error"]}
    write_json(run / "VERIFICATION.json", receipt)
    return receipt
