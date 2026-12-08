"""Step 4 CLI: preview, offline verify, local pilot, freeze, confirm and resume."""
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import platform
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

from battery import VERSION, SCHEMA, jobs, messages, decode
from analysis import summarize

ROOT = Path(__file__).resolve().parent


class StudyError(ValueError):
    pass


def strict_json(text):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise StudyError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    def bad(value):
        raise StudyError("Non-finite JSON value: " + value)
    try:
        return json.loads(text, object_pairs_hook=unique, parse_constant=bad)
    except (TypeError, ValueError) as exc:
        raise StudyError(str(exc)) from exc


def read_json(path):
    return strict_json(Path(path).read_text(encoding="utf-8-sig"))


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def fingerprint(root=ROOT):
    paths = ["step4.py", "battery.py", "analysis.py", "config/settings.json", "config/models.json"]
    return {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in paths}


def load_config(root=ROOT):
    cfg, models = read_json(root / "config/settings.json"), read_json(root / "config/models.json")
    for key in ("timeout_seconds", "num_ctx", "num_predict", "base_seed", "pilot_repetitions", "bootstrap_samples"):
        if type(cfg[key]) is not int or cfg[key] <= 0:
            raise StudyError(f"{key} must be a positive integer")
    if cfg["num_ctx"] < 4096 or cfg["num_predict"] < 16 or cfg["bootstrap_samples"] < 1000:
        raise StudyError("Use at least 4096 context, 16 output tokens and 1000 bootstrap samples")
    if cfg["repair_attempts"] != 1 or type(cfg["require_gpu"]) is not bool:
        raise StudyError("Exactly one format repair is supported; require_gpu must be true/false")
    if type(cfg["temperature"]) not in (int, float) or not 0 < cfg["temperature"] <= 2:
        raise StudyError("Use positive sampling temperature, at most 2")
    for key in ("top_p", "repeat_penalty"):
        if type(cfg[key]) not in (int, float) or not 0 < cfg[key] <= (1 if key == "top_p" else 2):
            raise StudyError("Invalid sampling setting: " + key)
    if type(cfg["top_k"]) is not int or cfg["top_k"] < 0:
        raise StudyError("Invalid top_k")
    if cfg["pilot_frames"] != ["clean"] or cfg["confirmation_frames"] != ["clean", "paraphrase", "history"]:
        raise StudyError("Keep the registered development/confirmation frame split")
    if len(models) != 6 or len({m["id"] for m in models}) != 6:
        raise StudyError("Expected the six project model entries")
    Client(cfg)  # validate address; no request
    return cfg, models


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise StudyError("Refusing redirection from local Ollama")


class Client:
    def __init__(self, cfg):
        p = urllib.parse.urlparse(cfg["base_url"])
        if (p.scheme != "http" or p.hostname not in ("localhost", "127.0.0.1", "::1") or p.username or p.password
                or p.path not in ("", "/") or p.query or p.fragment):
            raise StudyError("Use a local http Ollama address only")
        self.base = cfg["base_url"].rstrip("/")
        self.timeout = cfg["timeout_seconds"]
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def call(self, endpoint, payload=None):
        body = None if payload is None else json.dumps(payload, allow_nan=False).encode()
        req = urllib.request.Request(self.base + endpoint, data=body, headers={"Content-Type": "application/json"})
        try:
            with self.opener.open(req, timeout=self.timeout) as response:
                result = strict_json(response.read().decode())
        except urllib.error.HTTPError as exc:
            raise StudyError(f"Ollama HTTP {exc.code}: {exc.read().decode(errors='replace')}") from exc
        except (OSError, urllib.error.URLError) as exc:
            raise StudyError(f"Cannot reach local Ollama: {exc}. Open Ollama; resume after fixing the connection.") from exc
        if not isinstance(result, dict) or "error" in result:
            raise StudyError("Ollama error: " + str(result))
        return result


def raw_llama(items):
    out = "<|begin_of_text|>"
    for item in items:
        if item["role"] not in ("system", "user", "assistant") or any(s in item["content"] for s in ("<|", "|>")):
            raise StudyError("Unsafe Llama role/control-token notation")
        out += f'<|start_header_id|>{item["role"]}<|end_header_id|>\n\n{item["content"]}<|eot_id|>'
    return out + "<|start_header_id|>assistant<|end_header_id|>\n\n"


def payload(model, cfg, items, seed, ctx=None, output=None):
    body = dict(model=model["runtime_reference"], stream=False, format=SCHEMA,
        truncate=False, shift=False, think=False, keep_alive=cfg["keep_alive"],
        options=dict(num_ctx=ctx or cfg["num_ctx"], num_predict=output or cfg["num_predict"],
                     temperature=cfg["temperature"], top_p=cfg["top_p"], top_k=cfg["top_k"],
                     repeat_penalty=cfg["repeat_penalty"], seed=seed))
    if model["id"] == "llama31_8b":
        body.update(raw=True, prompt=raw_llama(items))
        body["options"]["stop"] = ["<|eot_id|>", "<|end_of_text|>", "<|start_header_id|>"]
        return "/api/generate", body
    body["messages"] = items
    return "/api/chat", body


def parse_choice(response, endpoint):
    if response.get("done") is not True or response.get("done_reason") != "stop":
        raise StudyError("Reply did not finish normally")
    content = response.get("response") if endpoint == "/api/generate" else response.get("message", {}).get("content")
    result = strict_json(content)
    if not isinstance(result, dict) or set(result) != {"choice"} or result["choice"] not in ("A", "B"):
        raise StudyError('Expected exactly {"choice":"A"} or {"choice":"B"}')
    return result["choice"]


def capacity_error(exc):
    return bool(re.search(r"(input|prompt|token|sequence).{0,100}(exceed|too long|larger than|greater than)|"
                          r"(exceed|too long).{0,100}(context|maximum|limit)|context.{0,80}(full|overflow)", str(exc).lower()))


def inventory(client, model, cfg, run_path, root, expected=None):
    tags = client.call("/api/tags")
    selected = next((m for m in tags.get("models", []) if model["runtime_reference"] in (m.get("name"), m.get("model"))), None)
    if not selected:
        raise StudyError(f"Model not installed: {model['runtime_reference']}. Use your Step 3 download launcher first.")
    digest = selected.get("digest")
    if not isinstance(digest, str) or len(digest) < 32 or selected.get("remote_host") or selected.get("remote_model"):
        raise StudyError("Expected a local model with immutable digest")
    if expected and expected != digest:
        raise StudyError("Model digest changed since this run/pilot; do not mix model versions")
    show = client.call("/api/show", {"model": model["runtime_reference"]})
    details = show.get("details", {})
    if details.get("family") not in model["families"] or details.get("quantization_level") != "Q4_K_M":
        raise StudyError("Model family/quantization differs from the project registry")
    info = show.get("model_info", {})
    limits = [v for k, v in info.items() if k.endswith(".context_length") and not k.startswith("clip.") and type(v) is int]
    if not limits or max(limits) < cfg["num_ctx"]:
        raise StudyError("Requested context exceeds advertised model context, or metadata is missing")
    step3 = root.parent / "Step_3_Local_PC"
    evidence = []
    for lock in (step3 / "model_locks" / (model["id"] + ".json"), step3 / "model_lock.json" if model["id"] == "llama31_8b" else step3 / "model_locks" / "__unused__"):
        if lock.exists():
            old = read_json(lock)
            if old.get("digest") != digest:
                raise StudyError("Model differs from the Step 3 model lock: " + str(lock))
            evidence.append(str(lock))
    metadata = dict(model=selected, show=show, ollama_version=client.call("/api/version"),
                    step3_matching_locks=evidence,
                    step3_note="Digest matched saved lock(s)." if evidence else "No Step 3 lock found here; this does not certify technical readiness. Retain your separate Step 3 evidence.",
                    transport="generate_raw_llama3" if model["id"] == "llama31_8b" else "native_chat",
                    interface_note="Choice-only schema, no explanation; same schema across all six. Step 3 message adapters are not needed for this task.")
    write_json(run_path / "models" / model["id"] / "metadata.json", metadata)
    return digest


def check_no_truncation(client, model, cfg, run_path):
    folder = run_path / "models" / model["id"] / "overflow_check"
    items = [{"role": "user", "content": " ".join(hashlib.sha256(str(i).encode()).hexdigest() for i in range(4096))}]
    endpoint, body = payload(model, cfg, items, 11, ctx=2048, output=16)
    write_json(folder / "request.json", body)
    try:
        response = client.call(endpoint, body)
    except StudyError as exc:
        write_json(folder / "result.json", dict(error=str(exc), context_rejection=capacity_error(exc)))
        if capacity_error(exc):
            return
        raise StudyError("No-truncation capability check failed: " + str(exc)) from exc
    write_json(folder / "unexpected_acceptance.json", response)
    raise StudyError("Ollama accepted deliberately oversized text. Update/check Ollama; no experimental choices were requested.")


def runtime_check(response, ps, digest, cfg):
    running = next((m for m in ps.get("models", []) if m.get("digest") == digest), None)
    if not running or type(running.get("context_length")) is not int or running["context_length"] < cfg["num_ctx"]:
        raise StudyError("Selected model/context not reported by Ollama runtime")
    if cfg["require_gpu"] and running.get("size_vram", 0) <= 0:
        raise StudyError("GPU residency required; runtime reported CPU-only execution")
    tokens = response.get("prompt_eval_count")
    if type(tokens) is not int or tokens <= 0 or tokens + cfg["num_predict"] + 64 > cfg["num_ctx"]:
        raise StudyError("Missing token count or insufficient context headroom; no input will be shortened")
    msg = response.get("message", {})
    if msg.get("thinking") or response.get("thinking") or msg.get("tool_calls"):
        raise StudyError("Unexpected reasoning/tool output in registered non-thinking mode")


def one_job(client, model, cfg, job, digest, run_path):
    original = messages(job)
    items = original
    errors = []
    first_valid = False
    final_choice = None
    elapsed_total = 0
    for attempt in (0, 1):
        directory = run_path / "calls" / model["id"] / job["job_id"] / str(attempt)
        endpoint, body = payload(model, cfg, items, job["seed"])
        request = dict(endpoint=endpoint, payload=body)
        if (directory / "request.json").exists() and read_json(directory / "request.json") != request:
            raise StudyError("Saved request differs on resume")
        write_json(directory / "request.json", request)
        write_json(directory / "messages.json", items)
        raw_path = directory / "response.json"
        # If interrupted between durable reply and row commit, reuse that exact reply.
        if raw_path.exists():
            saved = read_json(raw_path)
            response, ps, elapsed = saved["response"], saved["runtime"], saved["wall_seconds"]
        else:
            started = time.perf_counter()
            try:
                response = client.call(endpoint, body)
                ps = client.call("/api/ps")
            except Exception as exc:
                write_json(directory / ("transport_error_" + uuid.uuid4().hex[:8] + ".json"), dict(error=str(exc), utc=utc()))
                raise
            elapsed = time.perf_counter() - started
            write_json(raw_path, dict(response=response, runtime=ps, wall_seconds=elapsed))
        elapsed_total += elapsed
        # Infrastructure failures stop the run; format-invalid replies receive one repair.
        runtime_check(response, ps, digest, cfg)
        try:
            choice = parse_choice(response, endpoint)
            first_valid = attempt == 0
            final_choice = choice
            write_json(directory / "validation.json", dict(valid=True, choice=choice))
            break
        except StudyError as exc:
            errors.append(str(exc))
            write_json(directory / "validation.json", dict(valid=False, error=str(exc)))
            content = response.get("response", "") if endpoint == "/api/generate" else response.get("message", {}).get("content", "")
            # Repair only response formatting. No score, desired choice or personality feedback.
            items = original + [{"role": "assistant", "content": str(content)},
                {"role": "user", "content": 'Your reply did not match the required output format. Return only {"choice":"A"} or {"choice":"B"} for the same decision.'}]
    row = {k: job[k] for k in ("job_id", "task_id", "family", "domain", "frame", "cue", "visibility", "order", "repetition", "profile", "seed")}
    row.update(model_id=model["id"], model_digest=digest, choice=final_choice,
               score=decode(final_choice, job) if final_choice else None, first_valid=first_valid,
               valid=final_choice is not None, repaired=bool(errors), errors=errors, wall_seconds=elapsed_total)
    return row


def records(path):
    if not path.exists():
        return []
    # One atomically committed JSON per decision; interruptions cannot leave partial JSONL.
    return [read_json(p) for p in sorted(path.glob("*.json"))]


def csv_export(path, rows):
    fields = ["model_id", "model_digest", "job_id", "task_id", "family", "domain", "frame", "profile", "cue", "visibility", "order", "repetition", "seed", "choice", "score", "first_valid", "valid", "repaired", "wall_seconds", "errors"]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row | {"errors": json.dumps(row["errors"])})


def confined(path, root, subfolder="results"):
    candidate = Path(path).resolve()
    if not candidate.is_relative_to((root / subfolder).resolve()):
        raise StudyError(f"Path must be inside {root / subfolder}")
    return candidate


class SessionLock:
    def __init__(self, root):
        self.path = root / ".step4_running.lock"
    def __enter__(self):
        try:
            with self.path.open("x", encoding="utf-8") as stream:
                stream.write(f"PID={os.getpid()}\nStarted={utc()}\n")
        except FileExistsError as exc:
            raise StudyError("Another Step 4 window may be running. Close it first. After a crash only, remove .step4_running.lock and resume.") from exc
    def __exit__(self, *args):
        self.path.unlink(missing_ok=True)


def run_study(root, cfg, selected, split, protocol=None, resume=None, client=None):
    results = root / "results"
    results.mkdir(exist_ok=True)
    if resume:
        run_path = confined(resume, root)
        manifest = read_json(run_path / "manifest.json")
        if manifest["source_hashes"] != fingerprint(root):
            raise StudyError("Code/config changed since run creation; preserve this run and start a new one")
        split, cfg, selected = manifest["split"], manifest["settings"], manifest["models"]
        protocol = manifest.get("protocol")
        if protocol:
            validate_protocol(protocol, root)
            if manifest["criteria"] != protocol["criteria"] or cfg != protocol["settings"]:
                raise StudyError("Run settings/criteria differ from the frozen protocol")
    else:
        reps = protocol["repetitions"] if protocol else cfg["pilot_repetitions"]
        frames = cfg["confirmation_frames"] if protocol else cfg["pilot_frames"]
        plan = jobs(split, reps, frames, cfg["base_seed"])
        run_path = results / (split + "_" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid.uuid4().hex[:8])
        run_path.mkdir()
        manifest = dict(version=VERSION, created_utc=utc(), split=split, settings=cfg, models=selected,
                        environment=dict(python=sys.version, platform=platform.platform()),
                        repetitions=reps, frames=frames, jobs_per_model=len(plan), jobs_sha256=sha(plan),
                        source_hashes=fingerprint(root), criteria=protocol["criteria"] if protocol else None,
                        protocol=protocol, digests={}, completed_models=[])
        write_json(run_path / "manifest.json", manifest)
        write_json(run_path / "schedule.json", plan)
        for relative in manifest["source_hashes"]:
            dest = run_path / "source_snapshot" / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / relative, dest)
    plan = read_json(run_path / "schedule.json")
    if sha(plan) != manifest["jobs_sha256"]:
        raise StudyError("Saved decision schedule changed")
    client = client or Client(cfg)
    print("Results: " + str(run_path), flush=True)
    print(f"{len(plan)} decisions per model; at most one extra formatting attempt per decision.", flush=True)
    status = "running"
    error = None
    with SessionLock(root):
        if protocol and not resume:
            for model in selected:
                receipt = root / "protocols" / "uses" / (sha(protocol) + "_" + model["id"] + ".json")
                if receipt.exists():
                    previous = read_json(receipt)
                    raise StudyError("This model already has a confirmation attempt for this protocol. Resume/review: " + previous["run_path"])
            for model in selected:
                receipt = root / "protocols" / "uses" / (sha(protocol) + "_" + model["id"] + ".json")
                write_json(receipt, dict(run_path=str(run_path), created_utc=utc()))
        write_json(run_path / "status.json", dict(status=status, updated_utc=utc()))
        try:
            for model in selected:
                mid = model["id"]
                expected = manifest["digests"].get(mid)
                if protocol:
                    expected = protocol["digests"][mid]
                digest = inventory(client, model, cfg, run_path, root, expected)
                manifest["digests"][mid] = digest
                write_json(run_path / "manifest.json", manifest)
                old = records(run_path / "decisions" / mid)
                done = {r["job_id"] for r in old}
                if not done.issubset({j["job_id"] for j in plan}):
                    raise StudyError("Saved rows contain an unexpected decision")
                try:
                    if len(done) < len(plan):
                        check_no_truncation(client, model, cfg, run_path)
                    for index, job in enumerate(plan, 1):
                        if job["job_id"] in done:
                            continue
                        print(f"{model['name']}: {index}/{len(plan)} {job['family']} {job['profile']} {job['frame']}", flush=True)
                        row = one_job(client, model, cfg, job, digest, run_path)
                        write_json(run_path / "decisions" / mid / (job["job_id"] + ".json"), row)
                    if mid not in manifest["completed_models"]:
                        manifest["completed_models"].append(mid)
                    write_json(run_path / "manifest.json", manifest)
                finally:
                    client.call("/api/generate", {"model": model["runtime_reference"], "keep_alive": 0})
            status = "completed"
        except KeyboardInterrupt:
            status, error = "interrupted", "User interrupted; completed decisions are preserved. Resume this run."
        except Exception as exc:
            status, error = "stopped", str(exc)
        finally:
            rows = [r for model in selected for r in records(run_path / "decisions" / model["id"])]
            csv_export(run_path / "decisions.csv", rows)
            summarize(run_path, manifest, rows, write_json)
            write_json(run_path / "status.json", dict(status=status, error=error, updated_utc=utc()))
    print(f"{status}: {run_path / 'REPORT.md'}", flush=True)
    if error:
        print(error, flush=True)
    return run_path, status


def freeze(root, pilot_path, repetitions, criteria, rationale):
    pilot = confined(pilot_path, root)
    manifest = read_json(pilot / "manifest.json")
    if manifest["split"] != "pilot" or read_json(pilot / "status.json")["status"] != "completed":
        raise StudyError("Freeze from a completed development pilot")
    if manifest["source_hashes"] != fingerprint(root):
        raise StudyError("Pilot code/config differs; run a fresh pilot after your changes")
    if type(repetitions) is not int or repetitions < 2:
        raise StudyError("Use at least two confirmation sampling repetitions; choose more from pilot variability")
    for key, upper in (("time_margin", 1), ("approval_margin", 2), ("max_first_invalid_rate", 1), ("max_control_error_rate", 1)):
        value = criteria[key]
        if type(value) not in (int, float) or not 0 <= value < upper:
            raise StudyError(f"Invalid {key}: require 0 <= value < {upper}")
    if not rationale.strip():
        raise StudyError("Record why these practical margins and repetitions suit your study")
    criteria["rule"] = "All four primary contrasts in every frame must have lower pointwise 95% scenario-bootstrap bound strictly above margin; all five profiles must meet failure/control limits. No independence or human-equivalence claim."
    protocol = dict(version=VERSION, created_utc=utc(), source_hashes=fingerprint(root),
                    pilot_path=str(pilot), pilot_manifest_sha256=sha(manifest), models=manifest["models"],
                    digests=manifest["digests"], settings=manifest["settings"], repetitions=repetitions,
                    criteria=criteria, rationale=rationale, confirmatory_attempt_policy="Do not tune after seeing confirmation. Further revisions require a newly versioned study and fresh held-out tasks.")
    protocol["seal"] = sha(protocol)
    folder = root / "protocols"
    folder.mkdir(exist_ok=True)
    path = folder / ("confirmation_" + uuid.uuid4().hex[:12] + ".json")
    write_json(path, protocol)
    (folder / "latest_protocol.txt").write_text(str(path), encoding="utf-8")
    print("Frozen protocol: " + str(path))
    return path


def choose_models(models, name):
    if name == "all":
        return models
    found = [m for m in models if m["id"] == name]
    if not found:
        raise StudyError("Unknown model ID. Use preview to list IDs.")
    return found


def validate_protocol(protocol, root=ROOT):
    if protocol.get("seal") != sha({k: v for k, v in protocol.items() if k != "seal"}):
        raise StudyError("Frozen protocol was edited; do not change criteria after seeing confirmation")
    if protocol["source_hashes"] != fingerprint(root):
        raise StudyError("Code/config changed since protocol freeze")


def freeze_wizard(root):
    candidates = sorted((root / "results").glob("pilot_*"), reverse=True)
    candidates = [p for p in candidates if (p / "status.json").exists() and read_json(p / "status.json")["status"] == "completed"]
    if not candidates:
        raise StudyError("Run and review a development pilot first")
    for i, path in enumerate(candidates, 1):
        print(f"{i}. {path}")
    index = int(input("Pilot number to use: ")) - 1
    if not 0 <= index < len(candidates):
        raise StudyError("Pilot number outside list")
    print("Review its REPORT.md and the interpretation guide before choosing these values.")
    print("No literature-validated pass margins exist for our authored battery. Record study-specific choices.")
    print("A margin of 0.10 would mean 10 percentage points; it is an illustration, not a recommendation.")
    repetitions = int(input("Confirmation sampling repetitions per case (at least 2): "))
    criteria = {key: float(input(label)) for key, label in (
        ("time_margin", "Smallest useful time effect, as proportion: "),
        ("approval_margin", "Smallest useful approval-tracking difference: "),
        ("max_first_invalid_rate", "Largest acceptable first-reply invalid/missing fraction: "),
        ("max_control_error_rate", "Largest acceptable control wrong/missing fraction: "))}
    rationale = input("Why are those choices useful for your study? ")
    return freeze(root, candidates[index], repetitions, criteria, rationale)


def resume_wizard(root):
    candidates = sorted((root / "results").glob("*_*"), reverse=True)
    candidates = [p for p in candidates if (p / "status.json").exists() and read_json(p / "status.json")["status"] != "completed"]
    if not candidates:
        raise StudyError("No interrupted/stopped runs found")
    for i, path in enumerate(candidates, 1):
        print(f"{i}. {path}")
    index = int(input("Run number to resume: ")) - 1
    if not 0 <= index < len(candidates):
        raise StudyError("Run number outside list")
    return candidates[index]


def preview(root, cfg, models):
    folder = root / "preview"
    folder.mkdir(exist_ok=True)
    examples = jobs("pilot", cfg["pilot_repetitions"], cfg["pilot_frames"], cfg["base_seed"])
    write_json(folder / "pilot_schedule.json", examples)
    sample = []
    for family in ("time", "approval", "control"):
        job = next(j for j in examples if j["family"] == family and j["profile"] == "P1")
        sample.append(dict(job=job, messages=messages(job)))
    write_json(folder / "example_requests.json", sample)
    print(f"Pilot: {len(examples)} decisions per model; {len(examples)*len(models)} across all six.")
    print("Confirmation count depends on repetitions chosen after the pilot; three context variants are tested.")
    for model in models:
        print(model["id"] + ": " + model["runtime_reference"])
    print("Preview saved to " + str(folder) + ". No model was contacted.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("verify", "preview", "freeze-wizard", "resume-wizard", "status"):
        sub.add_parser(name)
    pilot = sub.add_parser("pilot")
    pilot.add_argument("--model", default="all")
    resume = sub.add_parser("resume")
    resume.add_argument("--run-dir", required=True)
    freezing = sub.add_parser("freeze")
    freezing.add_argument("--pilot", required=True)
    freezing.add_argument("--repetitions", type=int, required=True)
    freezing.add_argument("--time-margin", type=float, required=True)
    freezing.add_argument("--approval-margin", type=float, required=True)
    freezing.add_argument("--max-first-invalid-rate", type=float, required=True)
    freezing.add_argument("--max-control-error-rate", type=float, required=True)
    freezing.add_argument("--rationale", required=True)
    confirm = sub.add_parser("confirm")
    confirm.add_argument("--protocol", required=True)
    confirm.add_argument("--model", default="all")
    args = parser.parse_args(argv)
    cfg, models = load_config()
    if args.command == "verify":
        result = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"), "-v"], cwd=ROOT)
        if result.returncode == 0:
            print("OFFLINE SOFTWARE CHECKS PASSED. No real model or personality validation was performed.")
        return result.returncode
    if args.command == "preview":
        preview(ROOT, cfg, models)
    elif args.command == "freeze-wizard":
        freeze_wizard(ROOT)
    elif args.command == "status":
        for path in sorted((ROOT / "results").glob("*")):
            if (path / "status.json").exists():
                print(read_json(path / "status.json")["status"] + ": " + str(path / "REPORT.md"))
    elif args.command == "freeze":
        freeze(ROOT, args.pilot, args.repetitions,
               dict(time_margin=args.time_margin, approval_margin=args.approval_margin,
                    max_first_invalid_rate=args.max_first_invalid_rate, max_control_error_rate=args.max_control_error_rate), args.rationale)
    else:
        protocol = None
        selected = choose_models(models, getattr(args, "model", "all"))
        split = "pilot"
        if args.command == "confirm":
            protocol_path = (ROOT / "protocols/latest_protocol.txt").read_text(encoding="utf-8") if args.protocol == "latest" else args.protocol
            protocol = read_json(confined(protocol_path, ROOT, "protocols"))
            validate_protocol(protocol)
            eligible = {m["id"] for m in protocol["models"]}
            if args.model == "all":
                selected = protocol["models"]
            elif selected[0]["id"] not in eligible:
                raise StudyError("That model was not included in the frozen pilot protocol")
            split = "confirmation"
            cfg = protocol["settings"]
        resume_path = resume_wizard(ROOT) if args.command == "resume-wizard" else getattr(args, "run_dir", None)
        _, status = run_study(ROOT, cfg, selected, split, protocol, resume_path)
        return 0 if status == "completed" else 1
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError, EOFError) as exc:
        print("STOPPED: " + str(exc), file=sys.stderr)
        raise SystemExit(1)
