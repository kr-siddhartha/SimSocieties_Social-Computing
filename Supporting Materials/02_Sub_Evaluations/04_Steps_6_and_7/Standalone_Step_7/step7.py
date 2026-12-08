"""Assess saved SimSocieties residents with the PVQ-RR."""

import argparse
from contextlib import contextmanager
import gzip
import json
from pathlib import Path
import sys
import time
from uuid import uuid4

from instrument import BASE, FORM, ANCHORS, ITEM_IDS, sha256, validate_instrument

sys.path.insert(0, str(BASE / "step6_runtime"))
from engine import EventRandom, canonical, digest, read_json
from measurement import (CHECKPOINTS, PILOT_POINTS, PRIMARY, assessment, compare_repeats, item_ids,
                         resident_context, response_pattern, score, scoring_key, validate_ratings, write_csv)
from provider import ModelError, OllamaClient, decode, inventory, no_truncation_probe, payload, reply_text, runtime_metrics, strict_json
from simulator import utc_now

RUN_NAME = "live_20261120T195109Z_53032030"
STEP6_PATH = Path("SimSocieties_Step_6/Step_6_Persistent_Agents/results")
ASSESSMENT_SEED_STREAM = "step7_pvq_rr_v1"


def find_run():
    home = Path.home() / "iCloudDrive/Desktop/Social Computing/SimSocieties_New_Version"
    for parent in (*BASE.parents, home):
        for part in (STEP6_PATH, Path("Step_6_Persistent_Agents/results")):
            path = parent / part / RUN_NAME
            if (path / "STATUS.json").is_file():
                return path
    raise ValueError("Could not find the verified Step 6 run. Pass --run followed by its full folder path.")


def load_run(run):
    status = read_json(run / "STATUS.json")
    summary = read_json(run / "SUMMARY.json")
    if (status["status"] != "live_engineering_complete" or status["execution"] != "live"
            or summary["completed_days"] != 7):
        raise ValueError("Select a completed seven-day live Step 6 run.")
    source_files = read_json(run / "source_hashes.json")
    for source in (BASE / "step6_runtime").glob("*.py"):
        if sha256(source) != source_files.get(source.name):
            raise ValueError(f"The archived Step 6 runtime differs from the kit's verified copy: {source.name}")
    config = read_json(run / "resolved_config.json")
    model = read_json(run / "MODEL_RUN.json")
    states, hashes = {}, {}
    for name, day in CHECKPOINTS.items():
        path = run / "checkpoints" / f"{name}.json"
        state = read_json(path)
        if (state["name"] != name or state["day"] != day or state["residents"] != summary["population"]
                or state["government"] != summary["government"]
                or (name == "pre_role" and (state["public_history"] or "offices" in state))
                or any(event["day"] > day for event in state["public_history"])):
            raise ValueError(f"Unexpected checkpoint structure in {name}.")
        states[name], hashes[name] = state, sha256(path)
    residents = summary["population"]
    if len(residents) != 24 or len({p["id"] for p in residents}) != 24:
        raise ValueError("Expected 24 distinct residents.")
    return config, model, states, hashes


def selections(states, mode):
    residents = states["pre_role"]["residents"]
    if mode == "full":
        return [(point, p) for point in CHECKPOINTS for p in residents]
    profiles = sorted({p["profile"] for p in residents})
    chosen = [min((p for p in residents if p["profile"] == profile), key=lambda p: p["id"]) for profile in profiles]
    return [(point, p) for point in PILOT_POINTS for p in chosen]


def write_record(path, value):
    temporary = path.with_name(path.name + ".tmp")
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(temporary, "wt", encoding="utf-8", newline="\n") as stream:
        stream.write(canonical(value) + "\n")
    temporary.replace(path)


def read_record(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return strict_json(stream.read())


@contextmanager
def exclusive(folder):
    # Use an OS-held byte lock that releases when the process exits.
    with (folder / "assessment.lock").open("a+b") as stream:
        if stream.tell() == 0:
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        if sys.platform == "win32":
            import msvcrt
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise ValueError("An assessment is already running in this output folder.") from exc
        else:
            import fcntl
            try:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise ValueError("An assessment is already running in this output folder.") from exc
        yield


class FixtureClient:
    """Deterministic test replies. These are never accepted as live evidence."""
    def __init__(self, pin, context):
        self.pin, self.context = pin, context

    def call(self, endpoint, body=None):
        if endpoint == "/api/ps":
            return {"models": [{"digest": self.pin["digest"], "context_length": self.context,
                                "size": 100, "size_vram": 0}]}
        ratings = {i: 1 + (int(i) + body["options"]["seed"]) % 6 for i in body["format"]["required"]}
        return {"message": {"content": canonical(ratings)}, "done": True, "done_reason": "stop",
                "prompt_eval_count": 1000, "eval_count": 60}


def batch_prefix(folder, point, who, replicate, batch):
    return folder / f"{point}_{who}_{replicate}_{batch}"


def saved_attempt(prefix, attempt):
    path = prefix.with_name(f"{prefix.name}_a{attempt}.json.gz")
    return path, read_record(path) if path.is_file() else None


def collect_batch(client, pin, settings, ctx, rng, prefix, point, who, replicate, batch, state, instrument):
    ids = item_ids(batch)
    repair = None
    for attempt in range(2):
        path, record = saved_attempt(prefix, attempt)
        messages, schema = assessment(state, instrument, ids, repair)
        seed_key = rng.key(ASSESSMENT_SEED_STREAM, point, who, replicate, batch, attempt)
        request = payload(pin["tag"], settings, ctx, messages, schema, int(seed_key[:8], 16) & 0x7FFFFFFF)
        request_hash = digest(request)
        if record is None:
            started = time.perf_counter()
            record = {"utc": utc_now(), "request": request, "request_sha256": request_hash, "seed_key": seed_key}
            try:
                response = client.call("/api/chat", request)
                record["response"] = response
                processes = client.call("/api/ps")
                record["processes"] = processes
                record["metrics"] = runtime_metrics(response, processes, pin, ctx, settings)
            except (ModelError, KeyboardInterrupt) as exc:
                record["transport_error"] = str(exc) or type(exc).__name__
                record["wall_seconds"] = round(time.perf_counter() - started, 6)
                write_record(path.with_name(f"{path.stem}_transport_{uuid4().hex[:8]}.gz"), record)
                raise
            received, error = decode(response)
            if error is None:
                try:
                    record["ratings"] = validate_ratings(received, ids)
                except ValueError as exc:
                    error = str(exc)
            record.update(error=error, wall_seconds=round(time.perf_counter() - started, 6))
            write_record(path, record)
        elif record["request_sha256"] != request_hash or digest(record["request"]) != request_hash:
            raise ValueError(f"Saved request differs from this configuration: {path.name}")
        if "ratings" in record:
            return validate_ratings(record["ratings"], ids)
        repair = {"reason": record["error"], "original_reply": reply_text(record["response"])}
    return None


def export(out, run, chosen, mode, replicate, key):
    destination = out / "reports" / mode
    destination.mkdir(parents=True, exist_ok=True)
    vectors, scores, raw, batches, profiles = [], [], [], [], {}
    for point, resident in chosen:
        who, profile = resident["id"], resident["profile"]
        identity = {"run_id": run.name, "checkpoint": point, "resident": who, "profile": profile,
                    "replicate": replicate}
        ratings = {}
        for batch in range(3):
            prefix = batch_prefix(out / "calls", point, who, replicate, batch)
            _, first = saved_attempt(prefix, 0)
            _, second = saved_attempt(prefix, 1) if first and "ratings" not in first else (None, None)
            final = second or first
            values = final.get("ratings", {}) if final else {}
            if values:
                status = "accepted_after_repair" if second else "accepted"
                ratings.update(values)
            elif second:
                status = "missing_after_repair"
            else:
                status = "pending_repair" if first else "pending"
            batches.append({**identity, "batch": batch + 1, "status": status,
                            "error": final.get("error") if final else None,
                            "prompt_tokens": final["metrics"]["prompt_tokens"] if final else None})
            raw.extend({**identity, "item_id": int(i), "rating": values.get(i),
                        "batch": batch + 1, "status": status} for i in item_ids(batch))
        if len(ratings) == 57:
            baseline, centered, vector = score(ratings, key)
            vectors.append({**identity, "mrat": baseline, **response_pattern(ratings),
                            **dict(zip(PRIMARY, vector, strict=True))})
            scores.append({**identity, "mrat": baseline, **centered})
            profiles[point, who] = {"vector": vector, "ratings": ratings}
    id_fields = ["run_id", "checkpoint", "resident", "profile", "replicate"]
    write_csv(destination / "value_vectors.csv", [*id_fields, "mrat", "distinct_ratings", "rating_sd", *PRIMARY], vectors)
    write_csv(destination / "all_19_values.csv", [*id_fields, "mrat", *(row["id"] for row in key)], scores)
    write_csv(destination / "raw_answers.csv", [*id_fields, "item_id", "rating", "batch", "status"], raw)
    write_csv(destination / "batch_status.csv", [*id_fields, "batch", "status", "error", "prompt_tokens"], batches)
    write_record(destination / "value_vectors.json", {"order": list(PRIMARY), "mapping": PRIMARY,
        "rows": [{**{f: row[f] for f in id_fields}, "vector": [row[f] for f in PRIMARY]} for row in vectors]})
    summary = {"mode": mode, "source_run": run.name, "planned_profiles": len(chosen), "scored_profiles": len(vectors),
               "planned_batches": len(batches), "accepted_batches": sum(row["status"].startswith("accepted") for row in batches),
               "repaired_batches": sum(row["status"] == "accepted_after_repair" for row in batches),
               "batches_missing_after_repair": sum(row["status"] == "missing_after_repair" for row in batches),
               "max_prompt_tokens": max((row["prompt_tokens"] or 0 for row in batches), default=0),
               "flat_response_profiles": sum(row["distinct_ratings"] == 1 for row in vectors),
               "finished_utc": utc_now()}
    write_record(destination / "summary.json", summary)
    return summary, profiles


def execute(args):
    run = (args.run or find_run()).resolve()
    config, model, states, hashes = load_run(run)
    key = scoring_key(BASE / "scoring_key.json")
    if args.fixture:
        instrument = {"form": FORM, "anchors": ANCHORS,
                      "items": {str(i): f"This is synthetic test portrait number {i}." for i in ITEM_IDS}}
    else:
        instrument = validate_instrument(read_json(BASE / "instrument" / "pvq_rr.json"))
    out = (args.out or BASE / "results" / (run.name + ("_fixture" if args.fixture else ""))).resolve()
    if out == run or out.is_relative_to(run):
        raise ValueError("Choose an output folder outside the source Step 6 run.")
    mode = args.mode
    chosen = selections(states, mode)
    replicate = int(mode == "repeat")
    settings, ctx = model["settings"], model["context"]
    expected = model["pin"]
    rng = EventRandom(model["seed"], model["block"])
    manifest = {"execution": "fixture" if args.fixture else "live", "run_id": run.name,
                "instrument_sha256": digest(instrument), "source_form": instrument["form"],
                "checkpoint_sha256": hashes, "run_configuration_sha256": digest(config),
                "source_model_sha256": digest(model), "model_tag": expected["tag"], "model_digest": expected["digest"],
                "scoring_key_sha256": sha256(BASE / "scoring_key.json"), "vector_order": list(PRIMARY),
                "code_sha256": {p.relative_to(BASE).as_posix(): sha256(p) for p in (
                    *(BASE.glob("*.py")), *((BASE / "step6_runtime").glob("*.py")))},
                "seed_stream": ASSESSMENT_SEED_STREAM, "batch_item_ids": [item_ids(b) for b in range(3)]}
    out.mkdir(parents=True, exist_ok=True)
    with exclusive(out):
        marker = out / "manifest.json"
        if marker.exists() and read_json(marker) != manifest:
            raise ValueError("Output folder contains a different assessment configuration. Use a new --out folder.")
        (out / "calls").mkdir(exist_ok=True)
        if mode == "repeat":
            pilot = out / "reports/pilot/summary.json"
            if not pilot.is_file() or read_json(pilot)["scored_profiles"] != len(chosen):
                raise ValueError("Complete the first pilot before running the repeatability check.")
        write_record(marker, manifest)
        print(f"Source: {run}\nResults: {out}\n{mode}: {len(chosen) * 3} planned batches (completed batches are reused).", flush=True)
        try:
            if args.fixture:
                client, pin = FixtureClient(expected, ctx), expected
            else:
                client = OllamaClient(settings["timeout_seconds"])
                pin = inventory(client, settings, expected["model_key"], ctx, expected["digest"])
                runtime = out / "runtime.json"
                if runtime.exists() and read_json(runtime)["ollama"] != pin["ollama"]:
                    raise ValueError("Ollama version changed since this assessment started. Use a new --out folder.")
                if not runtime.exists():
                    write_record(runtime, pin)
                probe_path = out / "overflow_probe_result.json"
                if not probe_path.exists() or not read_json(probe_path)["rejected_for_context"]:
                    no_truncation_probe(client, pin, settings, out)
            for number, (point, resident) in enumerate(chosen, 1):
                who = resident["id"]
                print(f"{number}/{len(chosen)}  {point}  {who}", flush=True)
                state = resident_context(states[point], who, config)
                for batch in range(3):
                    prefix = batch_prefix(out / "calls", point, who, replicate, batch)
                    collect_batch(client, pin, settings, ctx, rng, prefix, point, who, replicate, batch, state, instrument)
        finally:
            summary, profiles = export(out, run, chosen, mode, replicate, key)
            if mode == "repeat":
                _, initial = export(out, run, chosen, "pilot", 0, key)
                rows = compare_repeats(initial, profiles)
                write_csv(out / "reports/repeat/repeatability.csv",
                          ["checkpoint", "resident", "exact_item_matches", "mean_abs_primary_change",
                           *(f"delta_{v}" for v in PRIMARY)], rows)
        print(f"Scored {summary['scored_profiles']}/{summary['planned_profiles']} resident checkpoints. See reports/{mode}.")
        return 0 if summary["scored_profiles"] == summary["planned_profiles"] else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "repeat", "full"))
    parser.add_argument("--run", type=Path, help="Completed Step 6 run folder")
    parser.add_argument("--out", type=Path, help="Separate output folder for assessments")
    parser.add_argument("--fixture", action="store_true", help="Synthetic offline exercise using actual checkpoint files")
    args = parser.parse_args()
    try:
        return execute(args)
    except FileNotFoundError as exc:
        parser.exit(1, f"Required file missing: {exc.filename}. See START_HERE.md.\n")
    except (OSError, ValueError, KeyError, ModelError, KeyboardInterrupt) as exc:
        parser.exit(1, f"Step 7 stopped: {exc or type(exc).__name__}\n")


if __name__ == "__main__":
    sys.exit(main())
