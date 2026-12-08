"""Score the resident checkpoints from one verified mixed-model run."""

from contextlib import contextmanager
import gzip
import sys
import time
from uuid import uuid4

from engine import EventRandom, canonical, digest, read_json
from instrument import sha256
from measurement import (CHECKPOINTS, PRIMARY, assessment, compare_repeats, item_ids, resident_context,
                         response_pattern, score, scoring_key, validate_ratings, write_csv)
from provider import ModelError, reply_text, strict_json
from simulator import utc_now
from world import BASE

ASSESSMENT_SEED_STREAM = "mixed_step7_pvq_rr_v1"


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


def batch_prefix(folder, point, who, replicate, batch):
    return folder / f"{point}_{who}_{replicate}_{batch}"


def saved_attempt(prefix, attempt):
    path = prefix.with_name(f"{prefix.name}_a{attempt}.json.gz")
    return path, read_record(path) if path.is_file() else None


def collect_batch(pool, resident, rng, prefix, point, replicate, batch, state, instrument):
    ids = item_ids(batch)
    who, model_id = resident["id"], resident["model_id"]
    model_digest = pool.pins[model_id]["digest"]
    repair = None
    for attempt in range(2):
        path, record = saved_attempt(prefix, attempt)
        messages, schema = assessment(state, instrument, ids, repair)
        seed_key = rng.key(ASSESSMENT_SEED_STREAM, point, who, replicate, batch, attempt)
        endpoint, request = pool.request(model_id, messages, schema, seed_key)
        request_hash = digest({"endpoint": endpoint, "request": request})
        if record is None:
            started = time.perf_counter()
            record = {"utc": utc_now(), "request": request, "request_sha256": request_hash, "seed_key": seed_key,
                      "endpoint": endpoint, "resident": who, "model_id": model_id, "model_digest": model_digest}
            try:
                fake = {i: 1 + (int(i) + int(seed_key[:8], 16)) % 6 for i in ids} if pool.fixture else None
                received, error = pool.ask(model_id, endpoint, request, fake, record)
            except (ModelError, KeyboardInterrupt) as exc:
                record["transport_error"] = str(exc) or type(exc).__name__
                record["wall_seconds"] = round(time.perf_counter() - started, 6)
                write_record(path.with_name(f"{path.stem}_transport_{uuid4().hex[:8]}.gz"), record)
                raise
            if error is None:
                try:
                    record["ratings"] = validate_ratings(received, ids)
                except ValueError as exc:
                    error = str(exc)
            record.update(error=error, wall_seconds=round(time.perf_counter() - started, 6))
            write_record(path, record)
        elif (record["request_sha256"] != request_hash
              or digest({"endpoint": record["endpoint"], "request": record["request"]}) != request_hash
              or (record["resident"], record["model_id"], record["model_digest"]) != (who, model_id, model_digest)):
            raise ValueError(f"Saved request differs from this configuration: {path.name}")
        if "ratings" in record:
            return validate_ratings(record["ratings"], ids)
        repair = {"reason": record["error"], "original_reply": reply_text(record["response"], endpoint)}
    return None


def export(out, run, chosen, mode, replicate, key, pins):
    destination = out / "reports" / mode
    destination.mkdir(parents=True, exist_ok=True)
    vectors, scores, raw, batches, profiles = [], [], [], [], {}
    for point, resident in chosen:
        who, profile = resident["id"], resident["profile"]
        model_id = resident["model_id"]
        identity = {"run_id": run.parent.name, "checkpoint": point, "resident": who, "profile": profile,
                    "model_id": model_id, "model_digest": pins[model_id]["digest"], "replicate": replicate}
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
    id_fields = ["run_id", "checkpoint", "resident", "model_id", "model_digest", "profile", "replicate"]
    write_csv(destination / "value_vectors.csv", [*id_fields, "mrat", "distinct_ratings", "rating_sd", *PRIMARY], vectors)
    write_csv(destination / "all_19_values.csv", [*id_fields, "mrat", *(row["id"] for row in key)], scores)
    write_csv(destination / "raw_answers.csv", [*id_fields, "item_id", "rating", "batch", "status"], raw)
    write_csv(destination / "batch_status.csv", [*id_fields, "batch", "status", "error", "prompt_tokens"], batches)
    write_record(destination / "value_vectors.json", {"order": list(PRIMARY), "mapping": PRIMARY,
        "rows": [{**{f: row[f] for f in id_fields}, "vector": [row[f] for f in PRIMARY]} for row in vectors]})
    summary = {"mode": mode, "source_run": run.parent.name, "planned_profiles": len(chosen), "scored_profiles": len(vectors),
               "planned_batches": len(batches), "accepted_batches": sum(row["status"].startswith("accepted") for row in batches),
               "repaired_batches": sum(row["status"] == "accepted_after_repair" for row in batches),
               "batches_missing_after_repair": sum(row["status"] == "missing_after_repair" for row in batches),
               "max_prompt_tokens": max((row["prompt_tokens"] or 0 for row in batches), default=0),
               "flat_response_profiles": sum(row["distinct_ratings"] == 1 for row in vectors),
               "scored_by_model": {m: sum(row["model_id"] == m for row in vectors) for m in pins},
               "finished_utc": utc_now()}
    write_record(destination / "summary.json", summary)
    return summary, profiles


def assess(run, verification, pool, instrument, mode):
    """Collect whole-society responses or a four-model smoke/repeat sample."""
    preserved = read_json(run / "MODEL_PINS.json")
    for name, pin in pool.pins.items():
        if any(pin[k] != preserved[name][k] for k in ("tag", "digest", "transport", "ollama")):
            raise ValueError(f"Model or runtime changed since simulation: {name}")
    states = {name: read_json(run / "checkpoints" / f"{name}.json")
              for name in verification["checkpoint_sha256"]}
    for name, expected in verification["checkpoint_sha256"].items():
        if sha256(run / "checkpoints" / f"{name}.json") != expected:
            raise ValueError(f"Checkpoint changed since replay: {name}")
    residents = sorted(states["pre_role"]["residents"], key=lambda p: (p["model_id"], p["profile"]))
    sample = [p for i, p in enumerate(residents) if i % 5 == 0]  # One distinct model and profile per row.
    if mode == "full":
        if verification["days"] != 7:
            raise ValueError("Full measurement requires all seven simulated days.")
        points, selected = tuple(CHECKPOINTS), residents
    elif mode == "repeat":
        if verification["days"] != 7:
            raise ValueError("Repeatability requires the completed seven-day run.")
        points, selected = ("post_role_pre_interaction", "day_7_end"), sample
    else:
        points, selected = ("post_role_pre_interaction", "day_1_end"), sample
    chosen = [(point, person) for person in selected for point in points]
    out = run.parent / "s7"
    out.mkdir(exist_ok=True)
    (out / "calls").mkdir(exist_ok=True)
    key = scoring_key(BASE / "scoring_key.json")
    manifest = {"execution": verification["execution"], "vector_order": list(PRIMARY),
                "form": instrument["form"], "instrument_sha256": digest(instrument),
                "scoring_key_sha256": sha256(BASE / "scoring_key.json"),
                "trajectory_sha256": verification["trajectory_sha256"],
                "batch_ids": [item_ids(k) for k in range(3)], "checkpoint_sha256": verification["checkpoint_sha256"],
                "source_model_pins": {name: pin["digest"] for name, pin in preserved.items()},
                "seed_stream": ASSESSMENT_SEED_STREAM}
    marker = out / "manifest.json"
    if marker.exists() and read_json(marker) != manifest:
        raise ValueError("The instrument or source changed after assessment started. Restore the original inputs.")
    write_record(marker, manifest)
    config = read_json(run / "resolved_config.json")
    summary = read_json(run / "SUMMARY.json")
    rng = EventRandom(summary["seed"], summary["block"])
    replicate = int(mode == "repeat")
    print(f"Step 7 | {mode} | {len(chosen)} resident checkpoints", flush=True)
    try:
        for index, (point, resident) in enumerate(chosen, 1):
            who = resident["id"]
            print(f"{index}/{len(chosen)} | {resident['model_id']} | {who} | {point}", flush=True)
            context = resident_context(states[point], who, config)
            for batch in range(3):
                prefix = batch_prefix(out / "calls", point, who, replicate, batch)
                collect_batch(pool, resident, rng, prefix, point, replicate, batch, context, instrument)
    finally:
        result, repeated = export(out, run, chosen, mode, replicate, key, preserved)
        if mode == "repeat":
            _, initial = export(out, run, chosen, "repeat_reference", 0, key, preserved)
            rows = compare_repeats(initial, repeated)
            ids = {p["id"]: p["model_id"] for p in selected}
            for row in rows:
                row["model_id"] = ids[row["resident"]]
            write_csv(out / "reports/repeat/repeatability.csv",
                      ["checkpoint", "resident", "model_id", "exact_item_matches", "mean_abs_primary_change",
                       *(f"delta_{v}" for v in PRIMARY)], rows)
    print(f"Step 7 scored {result['scored_profiles']}/{result['planned_profiles']} at {out / 'reports' / mode}", flush=True)
    return result


