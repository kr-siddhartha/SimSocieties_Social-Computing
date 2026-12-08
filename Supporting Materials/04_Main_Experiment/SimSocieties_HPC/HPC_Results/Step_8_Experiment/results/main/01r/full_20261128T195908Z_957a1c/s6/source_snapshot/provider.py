"""Pinned Ollama runtime and reconstructable model-call evidence."""

import gzip
import hashlib
import json
import re
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

from engine import EventRandom, canonical, digest
from model_support import deepseek_no_think_request
from prompts import RENDERER, render
from simulator import append_json, utc_now, write_json


class ModelError(RuntimeError):
    """Transport, pin or capacity failure. Stop without repairing an action."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ModelError("Refusing a redirect from the local Ollama API")


def strict_json(content):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid(value):
        raise ValueError(f"Non-finite JSON value: {value}")

    value = json.loads(content, object_pairs_hook=unique, parse_constant=invalid)
    canonical(value)  # Reject non-finite numbers from overflowing exponents.
    return value


class OllamaClient:
    def __init__(self, timeout):
        self.timeout = timeout
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def call(self, endpoint, payload=None):
        body = None if payload is None else canonical(payload).encode("utf-8")
        request = urllib.request.Request("http://127.0.0.1:11434" + endpoint, data=body,
                                         headers={"Content-Type": "application/json"})
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                text = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            raise ModelError(f"Ollama {endpoint} HTTP {exc.code}: {exc.read().decode(errors='replace')}") from exc
        except OSError as exc:
            raise ModelError(f"Cannot reach local Ollama at {endpoint}: {exc}. Open Ollama and check that ollama list works.") from exc
        except UnicodeError as exc:
            raise ModelError(f"Ollama {endpoint} returned invalid UTF-8") from exc
        try:
            value = strict_json(text)
        except (ValueError, TypeError) as exc:
            raise ModelError(f"Ollama {endpoint} returned invalid API JSON: {text!r}") from exc
        if not isinstance(value, dict) or "error" in value:
            raise ModelError(f"Ollama {endpoint} returned an API error: {text}")
        return value


def gpu_snapshot():
    query = ["nvidia-smi", "--query-gpu=name,memory.total,memory.used,utilization.gpu",
             "--format=csv,noheader,nounits"]
    try:
        output = subprocess.run(query, capture_output=True, text=True, check=True, timeout=10,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return {"columns": ["gpu", "total_mib", "used_mib", "utilization_percent"],
                "rows": [line.strip().split(", ") for line in output.stdout.splitlines() if line.strip()]}
    except (OSError, subprocess.SubprocessError) as exc:
        return {"nvidia_smi_unavailable": str(exc)}


def inventory(client, settings, model_key, num_ctx, expected_digest=None):
    model = settings["models"][model_key]
    tag = model["tag"]
    selected = next((row for row in client.call("/api/tags").get("models", [])
                     if tag in (row.get("name"), row.get("model"))), None)
    if not selected:
        raise ModelError(f"Model missing. Run: ollama pull {tag}")
    model_digest = selected.get("digest")
    if (not isinstance(model_digest, str) or not re.fullmatch(r"[0-9a-f]{64}", model_digest)
            or selected.get("remote_host") or selected.get("remote_model")):
        raise ModelError("Expected a local model with a SHA-256 digest from Ollama")
    if expected_digest is not None and model_digest != expected_digest:
        raise ModelError(f"Installed digest {model_digest} differs from the requested digest {expected_digest}")
    show = client.call("/api/show", {"model": tag})
    details = show.get("details", {})
    if details.get("family") not in model["families"] or details.get("quantization_level") != settings["quantization"]:
        raise ModelError("Installed model family or quantization differs from the Step 6 settings")
    info = show.get("model_info", {})
    architecture = info.get("general.architecture")
    model_context = info.get(f"{architecture}.context_length")
    if type(model_context) is not int or num_ctx > model_context:
        raise ModelError(f"Configured context {num_ctx} exceeds the advertised context {model_context}, or metadata is missing")
    matches = model_digest == model["step3_digest"]
    return {
        "model_key": model_key, "tag": tag, "digest": model_digest, "step3_digest": model["step3_digest"],
        "matches_step3_digest": matches, "advertised_context": model_context,
        "ollama": client.call("/api/version"), "tag_details": selected, "show": show,
        "starting_gpu_snapshot": gpu_snapshot(), "renderer": RENDERER,
    }


def payload(tag, settings, ctx, messages, schema, seed):
    return {
        "model": tag, "messages": messages, "format": schema, "stream": False,
        "truncate": False, "shift": False, "think": False, "keep_alive": settings["keep_alive"],
        "options": {"num_ctx": ctx, "num_predict": settings["output_budget"],
                    "temperature": settings["temperature"], "top_p": settings["top_p"],
                    "top_k": settings["top_k"], "repeat_penalty": settings["repeat_penalty"], "seed": seed},
    }


def build_request(pin, settings, ctx, messages, schema, seed):
    request = payload(pin["tag"], settings, ctx, messages, schema, seed)
    if pin["transport"] == "deepseek_closed_think":
        del request["messages"]
        return deepseek_no_think_request(messages, request)
    return "/api/chat", request


def no_truncation_probe(client, pin, settings, folder):
    # Random-looking text avoids repeated-token compression. This is only a transport check.
    oversized = " ".join(hashlib.sha256(str(i).encode()).hexdigest() for i in range(384))
    # Put the oversized text in one message so dropping older turns cannot satisfy the check.
    messages = [{"role": "user", "content": oversized}]
    probe_settings = {**settings, "output_budget": 32}
    endpoint, request = build_request(pin, probe_settings, 2048, messages, "json", 1)
    write_json(folder / "overflow_probe_request.json", {"endpoint": endpoint, "body": request})
    try:
        response = client.call(endpoint, request)
    except ModelError as exc:
        message = str(exc)
        context_rejected = bool(re.search(
            r"(?:input|prompt|token|sequence).{0,160}(?:exceed|too long|larger than|greater than)"
            r"|(?:exceed|too long).{0,160}(?:context|maximum|limit)|context.{0,80}(?:full|overflow)",
            message, re.IGNORECASE | re.DOTALL,
        ))
        write_json(folder / "overflow_probe_result.json", {"rejected_for_context": context_rejected, "error": message})
        if context_rejected:
            return
        raise ModelError(f"Could not verify overflow handling: {message}") from exc
    write_json(folder / "overflow_probe_result.json", {"rejected_for_context": False, "response": response})
    raise ModelError("Ollama accepted the oversized prompt. Check Ollama version and truncation behavior before a live run.")


def runtime_metrics(response, process_list, pin, context, settings):
    model = next((row for row in process_list.get("models", []) if row.get("digest") == pin["digest"]), None)
    if not model:
        raise ModelError("Ollama is not reporting the pinned model digest as loaded")
    loaded_context = model.get("context_length")
    if type(loaded_context) is not int or loaded_context < context:
        raise ModelError(f"Ollama loaded context {loaded_context!r}; requested at least {context}")
    prompt_count = response.get("prompt_eval_count")
    output_count = response.get("eval_count")
    if type(prompt_count) is not int or prompt_count <= 0 or type(output_count) is not int or output_count < 0:
        raise ModelError("Ollama did not report usable input/output token counts")
    if prompt_count + settings["output_budget"] + settings["context_headroom"] > context:
        raise ModelError(f"Insufficient context headroom at {prompt_count} tokens in {context}. Full history was retained.")
    total, vram = model.get("size"), model.get("size_vram")
    if type(total) is not int or type(vram) is not int or not 0 <= vram <= total or total <= 0:
        raise ModelError("Ollama did not report usable model residency measurements")
    return {"prompt_tokens": prompt_count, "output_tokens": output_count,
            "cached_prompt_tokens": response.get("prompt_eval_cached_count"),
            "ollama_total_ns": response.get("total_duration"), "load_ns": response.get("load_duration"),
            "prompt_eval_ns": response.get("prompt_eval_duration"), "eval_ns": response.get("eval_duration"),
            "loaded_context": loaded_context, "loaded_bytes": total, "vram_bytes": vram,
            "other_resident_bytes_estimate": total - vram,
            "placement": "cpu" if not vram else ("gpu" if vram == total else "mixed")}


def decode(response, endpoint):
    message = response.get("message")
    if endpoint == "/api/generate":
        message = {"content": response.get("response"), "thinking": response.get("thinking")}
    if not isinstance(message, dict) or not isinstance(message.get("content"), str):
        return "", "Ollama did not return an assistant text reply"
    content = message["content"]
    if message.get("thinking") or message.get("tool_calls") or response.get("thinking"):
        return content, "Reply included unexpected reasoning or tool output"
    if response.get("done") is not True or response.get("done_reason") != "stop":
        return content, f"Reply did not finish normally ({response.get('done_reason')!r})"
    try:
        return strict_json(content), None
    except (ValueError, TypeError) as exc:
        return content, f"Invalid JSON: {exc}"


def reply_text(response, endpoint):
    if endpoint == "/api/generate":
        content = response.get("response")
        return content if isinstance(content, str) else canonical(content)
    message = response.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    return content if isinstance(content, str) else canonical(content)


def write_call(path, value):
    temporary = path.with_suffix(".tmp")
    with gzip.open(temporary, "wt", encoding="utf-8", newline="\n", compresslevel=3) as stream:
        stream.write(canonical(value) + "\n")
    temporary.replace(path)


def read_call(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return strict_json(stream.read())


class ModelPool:
    """Keep the active backend loaded while dispatching each resident to its pin."""

    def __init__(self, mix, *, fixture=False):
        self.settings = mix["runtime"]
        self.context = self.settings["configured_context"]
        self.fixture = fixture
        self.active = None
        self.client = None if fixture else OllamaClient(self.settings["timeout_seconds"])
        self.pins = {}
        config = {**self.settings, "models": mix["models"]}
        for model_id, model in mix["models"].items():
            if fixture:
                pin = {"model_key": model_id, "tag": model["tag"], "digest": model["step3_digest"],
                       "ollama": {"version": "fixture"}}
            else:
                pin = inventory(self.client, config, model_id, self.context, model["step3_digest"])
            self.pins[model_id] = {**pin, "transport": model["transport"]}

    def probe(self, folder):
        if self.fixture:
            return
        for model_id, pin in self.pins.items():
            self.activate(model_id)
            output = folder / model_id
            output.mkdir(parents=True, exist_ok=True)
            no_truncation_probe(self.client, pin, self.settings, output)

    def activate(self, model_id):
        if self.active == model_id:
            return
        if self.active is not None:
            old = self.pins[self.active]
            self.client.call("/api/generate", {"model": old["tag"], "keep_alive": 0})
        self.active = model_id

    def request(self, model_id, messages, schema, seed_key):
        pin = self.pins[model_id]
        seed = int(seed_key[:8], 16) & 0x7FFFFFFF
        return build_request(pin, self.settings, self.context, messages, schema, seed)

    def ask(self, model_id, endpoint, request, fixture_value, receipt):
        pin = self.pins[model_id]
        if self.fixture:
            key = "message" if endpoint == "/api/chat" else "response"
            content = canonical(fixture_value)
            response = {key: {"content": content} if key == "message" else content,
                        "done": True, "done_reason": "stop", "prompt_eval_count": 100, "eval_count": 20}
            ps = {"models": [{"digest": pin["digest"], "context_length": self.context, "size": 100, "size_vram": 0}]}
            receipt.update(response=response, runtime=ps)
        else:
            self.activate(model_id)
            response = self.client.call(endpoint, request)
            receipt["response"] = response
            ps = self.client.call("/api/ps")
            receipt["runtime"] = ps
        receipt["metrics"] = runtime_metrics(response, ps, pin, self.context, self.settings)
        return decode(response, endpoint)


class SocietyProvider:
    name = "mixed_model_router"

    def __init__(self, pool, config, output, seed, block, fixture_script=None):
        self.pool, self.config, self.output = pool, config, Path(output)
        self.rng = EventRandom(seed, block)
        self.fixture_script = fixture_script
        self.count, self.previous, self.last_stage = 0, None, None

    def check_consumed(self):
        pass

    def __call__(self, stage, who, view, attempt=0, original=None, error=None):
        day = view["day"]
        model_id = next(p["model_id"] for p in view["residents"] if p["id"] == who)
        if (day, stage) != self.last_stage:
            print(f"Day {day} | {stage}", flush=True)
            self.last_stage = (day, stage)
        repair = None
        if attempt:
            key, prior_text, prior_error = self.previous
            if key != (day, stage, who):
                raise ModelError("A repair must follow the original call for the same resident")
            repair = {"original_reply": prior_text, "error": prior_error or error}
        messages, schema = render(self.config, stage, who, view, repair)
        seed_key = self.rng.key("mixed_action_sampling", day, stage, who, attempt)
        endpoint, request = self.pool.request(model_id, messages, schema, seed_key)
        self.count += 1
        calls = self.output / "calls"
        calls.mkdir(exist_ok=True)
        name = f"{self.count:05d}.json.gz"
        context_id = digest({k: v for k, v in view.items() if k != "own_private_history"})
        result = {"call": self.count, "day": day, "stage": stage, "resident": who, "attempt": attempt,
                  "model_id": model_id, "model_digest": self.pool.pins[model_id]["digest"], "endpoint": endpoint,
                  "request_sha256": digest(request), "public_context_id": context_id, "seed_key": seed_key,
                  "utc": utc_now()}
        receipt = {**result, "request": request}
        started = time.perf_counter()
        try:
            fixture_value = self.fixture_script(stage, who, view, attempt, original, error) if self.fixture_script else None
            value, parse_error = self.pool.ask(model_id, endpoint, request, fixture_value, receipt)
            text = reply_text(receipt["response"], endpoint)
            self.previous = ((day, stage, who), text, parse_error)
            result["parse_error"] = parse_error
            return text if parse_error else value
        except (ModelError, KeyboardInterrupt) as exc:
            result["infrastructure_error"] = str(exc) or type(exc).__name__
            raise
        finally:
            result["wall_seconds"] = round(time.perf_counter() - started, 6)
            write_call(calls / name, {**receipt, **result})
            append_json(self.output / "model_calls_ANALYST.jsonl",
                        {**result, "file": name, **receipt.get("metrics", {})})


