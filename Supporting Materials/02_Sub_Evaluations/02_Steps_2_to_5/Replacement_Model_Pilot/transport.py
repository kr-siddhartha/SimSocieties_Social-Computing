"""V3 local adapter; inherited v2 transport with auditable infrastructure rejection."""

import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from model_support import chat_messages, deepseek_no_think_request, lookup
from battery import SCHEMA, messages, decode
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
    if model["id"] == "deepseek8":
        return deepseek_no_think_request(items, body)
    body["messages"] = chat_messages(model, items)
    return "/api/chat", body

def parse_choice(response, endpoint):
    msg = response.get("message", {})
    if msg.get("thinking") or response.get("thinking") or msg.get("tool_calls"):
        raise StudyError("Unexpected reasoning or tool output in non-thinking mode")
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
    selected = lookup(tags.get("models", []), model["runtime_reference"])
    if not selected:
        raise StudyError(f"Model not installed: {model['runtime_reference']}. Run 01_Download_Models.cmd.")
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
    step3 = root
    evidence = []
    for lock in (step3 / "model_locks" / (model["id"] + ".json"), step3 / "model_lock.json" if model["id"] == "llama31_8b" else step3 / "model_locks" / "__unused__"):
        if lock.exists():
            old = read_json(lock)
            if old.get("digest") != digest:
                raise StudyError("Model differs from the Step 3 model lock: " + str(lock))
            evidence.append(str(lock))
    metadata = dict(model=selected, show=show, ollama_version=client.call("/api/version"),
                    step3_matching_locks=evidence,
                    step3_note="Digest matched the local identity lock. See the Step 3 status for technical readiness." if evidence else "No local identity lock found. See the Step 3 status for technical readiness.",
                    transport={
                        "llama31_8b": "generate_raw_llama3",
                        "deepseek8": "generate_raw_deepseek_closed_think",
                    }.get(model["id"], "native_chat"),
                    interface_note="Choice-only schema, no explanation; same schema across v3 configurations. Step 3 message adapters are not needed for this task.")
    metadata_path = run_path / "models" / model["id"] / "metadata.json"
    if metadata_path.exists():
        metadata_path.replace(metadata_path.with_name("metadata_prior_" + uuid.uuid4().hex[:8] + ".json"))
    write_json(metadata_path, metadata)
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

def reject_response(raw_path, job, attempt, reason):
    # Mechanical infrastructure exclusion before parsing or scoring any answer.
    rejected = raw_path.parent / ("ineligible_" + uuid.uuid4().hex[:8] + ".json")
    receipt = dict(error=str(reason), utc=utc(),
                   response_sha256=hashlib.sha256(raw_path.read_bytes()).hexdigest(),
                   archived_response=rejected.name, job_id=job["job_id"], attempt=attempt,
                   reason="Runtime eligibility missing or failed before parsing/scoring")
    raw_path.replace(rejected)
    write_json(rejected.with_suffix(".receipt.json"), receipt)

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
        write_json(directory / "messages.json", body.get("messages", items))
        raw_path = directory / "response.json"
        # A reply captured before runtime verification cannot be scored.
        if raw_path.exists() and read_json(raw_path).get("runtime") is None:
            reject_response(raw_path, job, attempt, "Interrupted before runtime eligibility was recorded")
        # Eligible captured replies are reused, never regenerated to change an answer.
        if raw_path.exists():
            saved = read_json(raw_path)
            response, ps, elapsed = saved["response"], saved["runtime"], saved["wall_seconds"]
        else:
            started = time.perf_counter()
            try:
                response = client.call(endpoint, body)
                write_json(raw_path, dict(response=response, runtime=None,
                                         wall_seconds=time.perf_counter() - started))
                ps = client.call("/api/ps")
            except Exception as exc:
                if raw_path.exists():
                    reject_response(raw_path, job, attempt, "Runtime verification unavailable: " + str(exc))
                write_json(directory / ("transport_error_" + uuid.uuid4().hex[:8] + ".json"), dict(error=str(exc), utc=utc()))
                raise
            elapsed = time.perf_counter() - started
            write_json(raw_path, dict(response=response, runtime=ps, wall_seconds=elapsed))
        elapsed_total += elapsed
        # Infrastructure failures stop the run; format-invalid replies receive one repair.
        try:
            runtime_check(response, ps, digest, cfg)
        except StudyError as exc:
            reject_response(raw_path, job, attempt, exc)
            raise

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
