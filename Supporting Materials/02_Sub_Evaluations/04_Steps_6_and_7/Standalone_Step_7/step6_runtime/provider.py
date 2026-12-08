"""Pinned Ollama runtime and reconstructable model-call evidence."""

import gzip
import hashlib
import json
import re
import subprocess
import time
import urllib.error
import urllib.request

from engine import EventRandom, canonical, digest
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


def no_truncation_probe(client, pin, settings, folder):
    # Random-looking text avoids repeated-token compression. This is only a transport check.
    oversized = " ".join(hashlib.sha256(str(i).encode()).hexdigest() for i in range(384))
    # Put the oversized text in one message so dropping older turns cannot satisfy the check.
    messages = [{"role": "user", "content": oversized}]
    probe_settings = {**settings, "output_budget": 32}
    request = payload(pin["tag"], probe_settings, 2048, messages, "json", 1)
    write_json(folder / "overflow_probe_request.json", request)
    try:
        response = client.call("/api/chat", request)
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


def decode(response):
    message = response.get("message")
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


def reply_text(response):
    message = response.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    return content if isinstance(content, str) else canonical(content)


class ModelProvider:
    name = "ollama_native_chat"

    def __init__(self, client, pin, settings, config, context, output, seed, block, *, progress=False):
        self.client, self.pin, self.settings, self.config = client, pin, settings, config
        self.context, self.output = context, output
        self.random = EventRandom(seed, block)
        self.count = 0
        self.previous = None
        self.last_stage = None
        self.progress = progress

    def check_consumed(self):
        pass  # No fixed queue of decisions in a live run.

    def __call__(self, stage, who, view, attempt=0, original=None, error=None):
        day = view["day"]
        key = (day, stage, who)
        repair = None
        if attempt:
            if self.previous is None or self.previous["key"] != key:
                raise ModelError("A repair must follow the original call for the same resident and stage")
            repair = {"original_reply": self.previous["text"], "error": self.previous["parse_error"] or error}
        elif (day, stage) != self.last_stage and self.progress:
            print(f"Day {day} | {stage} | {self.count} model calls so far", flush=True)
        self.last_stage = (day, stage)
        self.count += 1
        messages, schema = render(self.config, stage, who, view, repair)
        seed_hash = self.random.key("model_sampling", day, stage, who, attempt)
        sample_seed = int(seed_hash[:8], 16) & 0x7FFFFFFF
        request = payload(self.pin["tag"], self.settings, self.context, messages, schema, sample_seed)
        calls = self.output / "calls"
        calls.mkdir(exist_ok=True)
        call_id = f"{self.count:06d}"
        saved_request = f"calls/{call_id}_request.json.gz"
        with gzip.open(self.output / saved_request, "wt", encoding="utf-8", newline="\n") as stream:
            stream.write(canonical(request))
        receipt = {"call": self.count, "day": day, "stage": stage, "resident": who, "attempt": attempt,
                   "started_utc": utc_now(), "endpoint": "/api/chat", "model_digest": self.pin["digest"],
                   "sampling_seed_sha256": seed_hash, "request_file": saved_request,
                   "request_sha256": digest(request),
                   "public_context_id": digest({k: v for k, v in view.items() if k != "own_private_history"})}
        started = time.perf_counter()
        try:
            response = self.client.call("/api/chat", request)
            response_file = f"calls/{call_id}_response.json"
            write_json(self.output / response_file, response)
            receipt["response_file"] = response_file
            receipt["response_sha256"] = digest(response)
            processes = self.client.call("/api/ps")
            process_file = f"calls/{call_id}_ps.json"
            write_json(self.output / process_file, processes)
            receipt["runtime_file"] = process_file
            receipt.update(runtime_metrics(response, processes, self.pin, self.context, self.settings))
            value, parse_error = decode(response)
            self.previous = {"key": key, "text": reply_text(response), "parse_error": parse_error}
            receipt["parse_error"] = parse_error
            # Invalid JSON is preserved as text, so the same rejection can be replayed.
            return self.previous["text"] if parse_error is not None else value
        except (ModelError, KeyboardInterrupt) as exc:
            receipt["infrastructure_error"] = str(exc) or type(exc).__name__
            raise
        finally:
            receipt["wall_seconds"] = round(time.perf_counter() - started, 6)
            append_json(self.output / "model_calls_ANALYST.jsonl", receipt)
