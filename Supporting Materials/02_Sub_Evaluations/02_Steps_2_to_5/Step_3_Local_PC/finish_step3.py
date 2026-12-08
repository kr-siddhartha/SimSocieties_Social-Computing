"""Finish Step 3 with native model adapters and verified no-truncation history tests."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import traceback

from fixtures import state
from history_fixtures import audit_messages, audit_schema, history_fixture, validate_audit
from protocol import CheckFailed, check_schema, messages, raw_prompt, repair_instruction, schema, strict_json, validate
from runtime import Client, Run, environment, file_hash, timestamp, write_json
from response_limits import PROFILE, TARGET_MODELS, prepare_response, validate_response_format
from step3 import Suite, pull

ROOT = Path(__file__).resolve().parent
INDEX = "results/FINAL_STEP3_STATUS.json"
COMPATIBILITY = "config/step3_evidence_compatibility.json"
FAMILIES = {
    "llama31_8b": ["llama"], "qwen35_9b": ["qwen35", "qwen3_5"],
    "ministral3_8b": ["mistral3"], "granite41_8b": ["granite"],
    "phi4_mini": ["phi3"], "gemma4_e4b": ["gemma4"],
}


class CapacityLimit(CheckFailed):
    """Input or output headroom exceeds a tested capacity; never silently shortened."""


def capacity_error(exc):
    text = str(exc).lower()
    return bool(re.search(r"(input|prompt|token|sequence).{0,100}(exceed|too long|larger than|greater than)|"
                          r"(exceed|too long).{0,100}(context|maximum|limit)|context.{0,80}(full|overflow|length exceeded)", text))


def load_settings(root=ROOT):
    cfg = strict_json((root / "config/finish_settings.json").read_text(encoding="utf-8-sig"))
    for key in ("num_ctx", "num_predict", "base_seed", "smoke_repetitions", "action_repetitions", "timeout_seconds",
                "minimum_full_history_input_tokens", "history_output_margin", "canary_context", "canary_text_bytes"):
        if type(cfg[key]) is not int or cfg[key] <= 0:
            raise CheckFailed(f"Invalid positive integer setting: {key}")
    if cfg["repair_attempts"] != 1 or cfg["require_gpu"] is not True:
        raise CheckFailed("This study requires one repair and positive GPU residency")
    for key in ("temperature", "top_p", "repeat_penalty"):
        if type(cfg[key]) not in (float, int) or not 0 <= cfg[key] <= 2:
            raise CheckFailed(f"Invalid sampling setting: {key}")
    if not 0 < cfg["top_p"] <= 1 or cfg["repeat_penalty"] <= 0:
        raise CheckFailed("Invalid top_p or repetition penalty")
    if type(cfg["top_k"]) is not int or cfg["top_k"] < 0:
        raise CheckFailed("Invalid top_k")
    if cfg["history_days"] != [1, 3, 7]:
        raise CheckFailed("Keep the registered 1/3/7-day history fixture suite")
    contexts = cfg["history_contexts"]
    if not contexts or contexts != sorted(set(contexts)) or any(type(n) is not int or not 4096 <= n <= 131072 for n in contexts):
        raise CheckFailed("History capacities must be unique increasing integers, at most 131072")
    if cfg["canary_text_bytes"] < 131072 or cfg["canary_context"] > 4096:
        raise CheckFailed("The no-truncation negative check needs deliberately oversized text and a small context")
    models = strict_json((root / "config/recommended_six_models.json").read_text(encoding="utf-8-sig"))["models"]
    if len(models) != 6 or {m["id"] for m in models} != set(FAMILIES):
        raise CheckFailed("Registry must contain the final Llama-plus-five selection")
    Client(cfg["base_url"], cfg["timeout_seconds"])  # validate local-only address
    return cfg, models


def code_fingerprint(root=ROOT):
    paths = ["finish_step3.py", "history_fixtures.py", "protocol.py", "fixtures.py", "runtime.py", "step3.py",
             "config/finish_settings.json", "config/recommended_six_models.json", "response_limits.py"]
    return hashlib.sha256(json.dumps({p: file_hash(root / p) for p in paths}, sort_keys=True).encode()).hexdigest()


def evidence_current(root, model_id, result, fingerprint=None):
    """Accept exact current evidence or an explicit, hash-bound unaffected pass.

    A compatibility receipt never changes an old result or accepts either model
    that needs the new adapter. Any later source/settings change invalidates it.
    """
    fingerprint = fingerprint or code_fingerprint(root)
    if result.get("status") != "technical_ready":
        return False
    if result.get("code_fingerprint") == fingerprint:
        return True
    if model_id in TARGET_MODELS:
        return False
    path = root / COMPATIBILITY
    if not path.exists():
        return False
    try:
        receipt = strict_json(path.read_text(encoding="utf-8"))
        if receipt.get("current_code_fingerprint") != fingerprint:
            return False
        accepted = receipt.get("unchanged_model_evidence", {}).get(model_id, {})
        if not accepted or any(accepted.get(k) != result.get(k) for k in ("result_file", "digest", "code_fingerprint")):
            return False
        report = (root / result["result_file"]).resolve()
        if not report.is_relative_to((root / "results" / model_id).resolve()):
            return False
        return (file_hash(report) == accepted.get("result_sha256")
                and strict_json(report.read_text(encoding="utf-8")) == result)
    except (OSError, KeyError, TypeError, ValueError):
        return False


def empty_index(models):
    return {"updated_utc": timestamp(), "step3_complete_for_selected_six": False,
            "scope": "Technical readiness on constructed full-budget fixtures; not an actual seven-day society or scientific validation.",
            "models": {m["id"]: {"name": m["name"], "status": "not_tested_with_finish_runner"} for m in models}}


def update_index(root, models, model_id, result):
    path = root / INDEX
    index = strict_json(path.read_text(encoding="utf-8")) if path.exists() else empty_index(models)
    index["models"] = {m["id"]: index.get("models", {}).get(m["id"], {"name": m["name"], "status": "not_tested_with_finish_runner"}) for m in models}
    index["models"][model_id] = result
    fingerprint = code_fingerprint(root)
    index["step3_complete_for_selected_six"] = all(
        evidence_current(root, model_id, value, fingerprint) for model_id, value in index["models"].items())
    index["updated_utc"] = timestamp()
    write_json(path, index)
    return index


def show_status(root=ROOT):
    cfg, models = load_settings(root)
    path = root / INDEX
    index = strict_json(path.read_text(encoding="utf-8")) if path.exists() else empty_index(models)
    fingerprint = code_fingerprint(root)
    complete = True
    print("\nSTEP 3 - FINAL SIX MODELS")
    for model in models:
        result = index.get("models", {}).get(model["id"], {})
        label = result.get("status", "not_tested_with_finish_runner")
        if label == "technical_ready" and not evidence_current(root, model["id"], result, fingerprint):
            label = "needs_check_after_code_or_settings_change"
        complete &= label == "technical_ready"
        print(f"  {model['name']}: {label}")
        if label == "technical_ready" and result.get("code_fingerprint") != fingerprint:
            print("    Earlier pass retained by the saved compatibility audit; this model's interface is unchanged.")
        if result.get("error"):
            print("    " + result["error"])
        if result.get("report"):
            print("    " + str(root / result["report"]))
    print("\nSTEP 3 COMPLETE FOR ALL SIX: " + ("YES - technical checks only" if complete else "NO"))
    print("No real seven-day society or personality/measurement validation is implied.")
    return complete


def context_limit(show):
    info = show.get("model_info", {})
    prefixes = [info.get("general.architecture"), show.get("details", {}).get("family")]
    for prefix in prefixes:
        value = info.get(str(prefix) + ".context_length")
        if type(value) is int and value > 0:
            return value
    values = {v for k, v in info.items() if k.endswith(".context_length") and type(v) is int and v > 0 and not k.startswith("clip.")}
    if len(values) == 1:
        return values.pop()
    raise CheckFailed("Cannot identify this model's supported context from its metadata")


class FinishSuite(Suite):
    """Reuse existing physical action/memory checks with model-specific transport."""
    def __init__(self, run, model, client=None):
        super().__init__(run, client)
        self.model = model
        self.safe_contexts = set()
        self.minimum_context = None
        self.maximum_context = None
        self.completed = []
        self.history_results = []
        self.transport = "generate_raw_llama3" if model["id"] == "llama31_8b" else "native_chat"
        if model["id"] in TARGET_MODELS:
            self.run.metadata["message_format_profile"] = PROFILE
            self.run.notes.append("Qwen/Phi use " + PROFILE + ": a schema pattern constrains message generation to plain text and at most 60 words. The decoded response is also validated; nothing is clipped. One repair remains the maximum. Other models retain their original interface. Disclose this model-specific format adapter in the final methods.")

    def inventory(self, lock=True):
        self.run.metadata["environment"] = environment()
        self.run.metadata["ollama_version"] = self.client.call("/api/version")
        tags = self.client.call("/api/tags")
        self.run.metadata["installed_models"] = tags
        selected = next((m for m in tags.get("models", []) if self.cfg["model"] in (m.get("name"), m.get("model"))), None)
        if not selected:
            raise CheckFailed("Selected model is not installed: " + self.cfg["model"] + ". Run the per-model download launcher or use --download.")
        self.digest = selected.get("digest")
        if not isinstance(self.digest, str) or len(self.digest) < 32:
            raise CheckFailed("No immutable model digest was returned")
        self.run.metadata["selected_model"] = selected
        show = self.client.call("/api/show", {"model": self.cfg["model"]})
        self.run.metadata["model_show"] = show
        details = show.get("details", {})
        if details.get("family") not in FAMILIES[self.model["id"]]:
            raise CheckFailed(f"Unexpected family {details.get('family')}; expected {FAMILIES[self.model['id']]}")
        if details.get("quantization_level") != "Q4_K_M":
            raise CheckFailed("Exact Q4_K_M variant is required; do not silently substitute another precision")
        if selected.get("remote_host") or selected.get("remote_model"):
            raise CheckFailed("Cloud-backed models are not allowed in this local GPU suite")
        self.maximum_context = context_limit(show)
        if self.cfg["num_ctx"] > self.maximum_context:
            raise CheckFailed("The standard action context exceeds this model's advertised limit")
        self.run.metadata["adapter"] = {"transport": self.transport, "think": False,
            "truncate": False, "shift": False, "maximum_context": self.maximum_context,
            "prompt_source": "Explicit legacy Llama-3 envelope" if self.transport.startswith("generate") else "Ollama's native per-model chat renderer, recorded in model_show"}
        path = self.run.root / "model_locks" / (self.model["id"] + ".json")
        # Honour the pre-existing Llama fingerprint; no version substitution.
        legacy = self.run.root / "model_lock.json"
        if self.model["id"] == "llama31_8b" and legacy.exists():
            if strict_json(legacy.read_text(encoding="utf-8")).get("digest") != self.digest:
                raise CheckFailed("Llama differs from the fingerprint used by your earlier tests")
        if path.exists():
            pinned = strict_json(path.read_text(encoding="utf-8"))
            if pinned.get("digest") != self.digest or pinned.get("model") != self.cfg["model"]:
                raise CheckFailed("Model differs from its saved model_locks file. Preserve old evidence and review the change before accepting it.")
        elif lock:
            write_json(path, {"model": self.cfg["model"], "digest": self.digest, "family": details["family"], "quantization": "Q4_K_M"})

    def payload(self, items, spec, ctx, seed, output=None):
        body = {"model": self.cfg["model"], "stream": False, "format": spec,
                "truncate": False, "shift": False, "think": False, "keep_alive": self.cfg["keep_alive"],
                "options": {"num_ctx": ctx, "num_predict": output or self.cfg["num_predict"],
                            "temperature": self.cfg["temperature"], "top_p": self.cfg["top_p"],
                            "top_k": self.cfg["top_k"], "repeat_penalty": self.cfg["repeat_penalty"], "seed": seed}}
        if self.transport == "generate_raw_llama3":
            body.update(prompt=raw_prompt(items), raw=True)
            body["options"]["stop"] = ["<|eot_id|>", "<|end_of_text|>", "<|start_header_id|>"]
            return "/api/generate", body
        body["messages"] = items
        return "/api/chat", body

    def call_saved(self, label, stage, who, world, items, spec, ctx, seed, attempt=0, output=None):
        directory = self.run.artifact(label + f"_attempt{attempt}")
        endpoint, payload = self.payload(items, spec, ctx, seed, output)
        write_json(directory / "request.json", payload)
        write_json(directory / "messages.json", items)
        if "prompt" in payload:
            (directory / "prompt.txt").write_text(payload["prompt"], encoding="utf-8")
        self.run.event("request_started", label=label, context=ctx, stage=stage, attempt=attempt)
        print(f"{self.model['name']}: {label}, context {ctx}, attempt {attempt + 1}", flush=True)
        start = time.perf_counter()
        try:
            response = self.client.call(endpoint, payload)
        except Exception as exc:
            write_json(directory / "transport_error.json", {"error": str(exc), "elapsed_seconds": time.perf_counter() - start})
            self.run.event("request_error", label=label, error=str(exc), context=ctx)
            if capacity_error(exc):
                raise CapacityLimit(str(exc)) from exc
            raise
        elapsed = time.perf_counter() - start
        write_json(directory / "raw_response.json", response)
        message = response.get("message", {})
        content = response.get("response", "") if endpoint == "/api/generate" else message.get("content", "")
        (directory / "response.txt").write_text(content if isinstance(content, str) else repr(content), encoding="utf-8")
        record = {"label": label, "stage": stage, "agent": who, "government": world.get("government"), "attempt": attempt,
                  "context": ctx, "prompt_tokens": response.get("prompt_eval_count"), "output_tokens": response.get("eval_count"),
                  "wall_seconds": round(elapsed, 6), "load_seconds": response.get("load_duration", 0) / 1e9,
                  "generation_seconds": response.get("eval_duration", 0) / 1e9, "done_reason": response.get("done_reason"), "valid": False}
        if record["generation_seconds"] and type(record["output_tokens"]) is int:
            record["output_tokens_per_second"] = record["output_tokens"] / record["generation_seconds"]
        self.run.records.append(record)
        ps = self.client.call("/api/ps")
        write_json(directory / "loaded_models.json", ps)
        running = next((m for m in ps.get("models", []) if m.get("digest") == self.digest), None)
        if not running:
            raise CheckFailed("Runtime did not report the selected model fingerprint")
        record.update(model_vram_bytes=running.get("size_vram", 0), runtime_size_bytes=running.get("size"), runtime_context=running.get("context_length"))
        if self.cfg["require_gpu"] and running.get("size_vram", 0) <= 0:
            raise CheckFailed("CPU-only output does not pass this GPU test")
        if type(running.get("context_length")) is not int or running["context_length"] < ctx:
            raise CheckFailed("Requested context was not actually allocated")
        if type(record["prompt_tokens"]) is not int or record["prompt_tokens"] <= 0:
            raise CheckFailed("Runtime did not return a measured input-token count")
        if message.get("thinking") or response.get("thinking") or message.get("tool_calls"):
            raise CheckFailed("Unexpected reasoning/tool output despite the registered non-thinking JSON-only mode")
        if record["prompt_tokens"] + (output or self.cfg["num_predict"]) + self.cfg["history_output_margin"] > ctx:
            write_json(directory / "validation.json", {"status": "insufficient_output_headroom", "measured_prompt_tokens": record["prompt_tokens"]})
            raise CapacityLimit("Measured input leaves insufficient reserved output space; the next documented capacity is needed")
        return response, content, record, directory

    def verify_no_truncation(self, ctx=None):
        """A deliberately oversized non-scientific request MUST be rejected."""
        ctx = ctx or self.cfg["canary_context"]
        if ctx in self.safe_contexts:
            return
        # High-entropy deterministic hexadecimal material is deliberately far
        # beyond the 2048-token negative-check window. It is never society data.
        chunks = [hashlib.sha256(f"overflow-canary-{i}".encode()).hexdigest() for i in range(self.cfg["canary_text_bytes"] // 64)]
        items = [{"role": "system", "content": "Synthetic oversized-input rejection check. Return a JSON object with message received if this input is processed."},
                 {"role": "user", "content": " ".join(chunks)}]
        directory = self.run.artifact("oversize_rejection_check")
        endpoint, payload = self.payload(items, {"type": "object", "properties": {"message": {"type": "string"}}, "required": ["message"]}, ctx, 20261112, output=16)
        write_json(directory / "request.json", payload)
        try:
            response = self.client.call(endpoint, payload)
        except Exception as exc:
            write_json(directory / "rejection.json", {"error": str(exc), "context_specific": capacity_error(exc)})
            if not capacity_error(exc):
                raise CheckFailed("Cannot verify no-truncation behavior: " + str(exc)) from exc
            self.safe_contexts.add(ctx)
            self.run.metadata["no_truncation_negative_check"] = {"passed": True, "context": ctx, "error": str(exc),
                "interpretation": "The active transport rejected deliberately oversized text with truncate=false and shift=false. This is a capability check, not a model decision."}
            return
        write_json(directory / "unexpected_acceptance.json", response)
        raise CheckFailed("Ollama accepted the deliberately oversized negative check. No-truncation behavior is unverified; stop and use a current compatible Ollama version. This kit will not test long experimental inputs with an unverified truncation policy.")

    def perform(self, label, stage, who, world, items, spec, checker, ctx=None):
        if not self.safe_contexts:
            raise CheckFailed("No-truncation capability must be verified before model decisions")
        ctx = ctx or self.cfg["num_ctx"]
        items, spec = prepare_response(self.model["id"], items, spec)
        original = copy.deepcopy(items)
        seed = (self.cfg["base_seed"] + int(hashlib.sha256(label.encode()).hexdigest()[:8], 16)) % 2147483647
        for attempt in range(2):
            response, content, record, directory = self.call_saved(label, stage, who, world, items, spec, ctx, seed, attempt)
            try:
                if not response.get("done") or response.get("done_reason") != "stop":
                    raise CheckFailed("Output was not completed normally: " + str(response.get("done_reason")))
                value = strict_json(content)
                check_schema(value, spec)
                checker(value)
                validate_response_format(value, spec)
                record["valid"] = True
                write_json(directory / "validation.json", {"status": "valid", "parsed_action": value})
                return value
            except CheckFailed as exc:
                record["validation_error"] = str(exc)
                write_json(directory / "validation.json", {"status": "invalid", "error": str(exc)})
                if attempt:
                    raise CheckFailed(f"{label} failed after its one permitted repair: {exc}") from exc
                items = copy.deepcopy(original) + [{"role": "assistant", "content": str(content)},
                                                  {"role": "user", "content": repair_instruction(exc)}]

    def request(self, label, stage, who, world, private=None, ctx=None, extra_check=None):
        def checker(value):
            validate(value, stage, who, world)
            if extra_check:
                extra_check(value)
        return self.perform(label, stage, who, world, messages(stage, who, world, private), schema(stage, who, world), checker, ctx)

    def inherited_llama_core(self):
        evidence = {}
        for stage in ("smoke", "actions", "memory"):
            candidates = sorted((self.run.root / "results").glob(stage + "_*/status.json"), key=lambda p: p.stat().st_mtime, reverse=True)
            for path in candidates:
                folder = path.parent
                status = strict_json(path.read_text(encoding="utf-8"))
                if status.get("status") != "technical_checks_passed_scientific_validation_pending":
                    continue
                meta = strict_json((folder / "metadata.json").read_text(encoding="utf-8"))
                cfg = strict_json((folder / "config_snapshot.json").read_text(encoding="utf-8"))
                if meta.get("selected_model", {}).get("digest") != self.digest or cfg.get("model") != self.cfg["model"]:
                    continue
                keys = ("num_ctx", "num_predict", "temperature", "top_p", "top_k", "repeat_penalty", "base_seed", "repair_attempts",
                        "require_gpu", "smoke_repetitions", "action_repetitions")
                if any(cfg.get(k) != self.cfg[k] for k in keys):
                    continue
                counts = folder / "summary.json"
                required = {"smoke": self.cfg["smoke_repetitions"], "actions": 19 * self.cfg["action_repetitions"], "memory": 60}[stage]
                if not counts.exists() or strict_json(counts.read_text(encoding="utf-8")).get("valid_attempts", 0) < required:
                    continue
                evidence[stage] = {"folder": str(folder.relative_to(self.run.root)), "status_sha256": file_hash(path),
                                   "config_sha256": file_hash(folder / "config_snapshot.json"), "historical_suite_version": cfg.get("suite_version")}
                break
        write_json(self.run.path / "inherited_llama_core.json", evidence)
        if set(evidence) != {"smoke", "actions", "memory"}:
            raise CheckFailed("Matching successful earlier Llama core reports were not found. Use the per-model full Llama check instead of the history-only launcher.")
        self.completed.extend(["smoke", "actions", "memory"])
        self.run.notes.append("Earlier Llama core passes were imported by exact model digest and matching generation settings. Their original suite versions and failure rates remain separate; no statistical results were pooled.")

    def strong_history(self, history_file=None):
        for days in self.cfg["history_days"]:
            world, expected = history_fixture(days)
            write_json(self.run.path / f"history_day{days}.json", world)
            outcome = self.test_history(world, expected, f"day{days}", require_long=days == 7)
            self.history_results.append(outcome)
            write_json(self.run.path / "history_results.json", self.history_results)
        if history_file:
            path = Path(history_file).resolve()
            payload = strict_json(path.read_text(encoding="utf-8-sig"))
            world, expected = payload["world"], payload["expected_markers"]
            write_json(self.run.path / "supplied_history.json", payload)
            self.history_results.append(self.test_history(world, expected, "supplied_history", require_long=True))
        self.completed.append("strong_history")

    def test_history(self, world, expected, label, require_long):
        available = [c for c in self.cfg["history_contexts"] if c <= self.maximum_context]
        for ctx in available:
            start_index = len(self.run.records)
            try:
                self.perform("history_" + label + "_audit", "history_audit", "R01", world, audit_messages(world), audit_schema(),
                             lambda v: validate_audit(v, expected), ctx=ctx)
                self.request("history_" + label + "_action", "initial_proposal", "R01", world, ctx=ctx)
            except CapacityLimit as exc:
                self.run.event("history_capacity_rejected", fixture=label, context=ctx, error=str(exc))
                continue
            records = self.run.records[start_index:]
            passed_inputs = [r["prompt_tokens"] for r in records if r.get("valid")]
            if require_long and min(passed_inputs) < self.cfg["minimum_full_history_input_tokens"]:
                raise CheckFailed("Full-history fixture did not reach the registered actual-input threshold; a short test cannot pass this capacity requirement")
            outcome = {"fixture": label, "status": "passed", "allocated_context": ctx,
                       "measured_input_tokens_min": min(passed_inputs), "measured_input_tokens_max": max(passed_inputs),
                       "maximum_model_vram_bytes": max(r["model_vram_bytes"] for r in records),
                       "wall_seconds_including_repairs": sum(r["wall_seconds"] for r in records),
                       "complete_input_retained": True, "no_truncation_negative_check_passed": True,
                       "fixture_sha256": hashlib.sha256(json.dumps(world, sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
                       "scope": "Constructed fixture only; real end-to-end trajectory testing is a later step."}
            return outcome
        raise CapacityLimit(f"Complete {label} history did not fit with output headroom at any permitted capacity {available}. No events were removed. This hardware/protocol capacity requirement is not met.")


def release_selected(client, models, run=None):
    """Release only the six models this kit is authorized to test, not other apps' models."""
    names = {m["runtime_reference"] for m in models}
    loaded = client.call("/api/ps").get("models", [])
    for model in loaded:
        name = model.get("name") or model.get("model")
        if name in names:
            client.call("/api/generate", {"model": name, "keep_alive": 0})
            if run:
                run.event("selected_model_released", model=name)


def already_ready(root, model, client, fingerprint):
    path = root / INDEX
    if not path.exists():
        return False
    entry = strict_json(path.read_text(encoding="utf-8")).get("models", {}).get(model["id"], {})
    if not evidence_current(root, model["id"], entry, fingerprint):
        return False
    installed = client.call("/api/tags").get("models", [])
    candidate = next((m for m in installed if model["runtime_reference"] in (m.get("name"), m.get("model"))), {})
    if candidate.get("digest") != entry.get("digest"):
        return False
    report = root / entry.get("result_file", "nonexistent")
    if not report.exists():
        return False
    saved = strict_json(report.read_text(encoding="utf-8"))
    return saved == entry and evidence_current(root, model["id"], saved, fingerprint)


def run_model(root, settings, models, model, download=False, history_only=False, force=False, history_file=None, client=None):
    client = client or Client(settings["base_url"], settings["timeout_seconds"])
    fingerprint = code_fingerprint(root)
    if not force and already_ready(root, model, client, fingerprint):
        print(model["name"] + ": saved technical pass is valid for this interface and model digest; skipping.", flush=True)
        return True
    cfg = {**settings, "model": model["runtime_reference"], "results_directory": "results/" + model["id"]}
    run = Run(root, cfg, "history" if history_only else "full")
    result = {"name": model["name"], "model": model["runtime_reference"], "status": "running",
              "code_fingerprint": fingerprint, "report": str((run.path / "REPORT.md").relative_to(root)),
              "result_file": str((run.path / "STEP3_RESULT.json").relative_to(root)), "started_utc": timestamp()}
    if model["id"] in TARGET_MODELS:
        result["message_format_profile"] = PROFILE
    update_index(root, models, model["id"], result)
    suite = FinishSuite(run, model, client)
    final_status = "failed"
    error = None
    try:
        release_selected(client, models, run)
        tags = client.call("/api/tags")
        present = any(model["runtime_reference"] in (m.get("name"), m.get("model")) for m in tags.get("models", []))
        if not present and download:
            pull(run)
        suite.inventory()
        run.sampler.start()
        suite.verify_no_truncation()
        if history_only:
            suite.inherited_llama_core()
        else:
            for stage in ("smoke", "actions", "memory"):
                getattr(suite, stage)()
                suite.completed.append(stage)
                run.event("suite_completed", suite=stage)
        suite.strong_history(history_file)
        suite.verify_digest()
        if set(suite.completed) != {"smoke", "actions", "memory", "strong_history"}:
            raise CheckFailed("Not all required technical suites have completed")
        final_status = "technical_ready"
    except KeyboardInterrupt:
        final_status = "interrupted"
        error = "Interrupted by user; partial results retained. An in-flight Ollama computation may take time to stop."
    except Exception as exc:
        error = str(exc)
        final_status = "history_capacity_not_met" if isinstance(exc, CapacityLimit) else "failed"
        (run.path / "error_traceback.txt").write_text(traceback.format_exc(), encoding="utf-8")
    finally:
        if settings["release_models_after_run"]:
            try:
                release_selected(client, [model], run)
            except Exception as exc:
                run.notes.append("Could not release the model after this run: " + str(exc))
    result.update(status=final_status, error=error, digest=suite.digest, completed_suites=suite.completed,
                  history_results=suite.history_results, finished_utc=timestamp(),
                  actual_seven_day_society_run=False, personality_validated=False, questionnaire_validated=False)
    write_json(run.path / "STEP3_RESULT.json", result)
    run.finish(final_status, error)
    # Put the actionable result beside the general engineering report.
    summary = ["# Step 3 result for " + model["name"], "", "Status: **" + final_status + "**", "",
               "Completed suites: " + ", ".join(suite.completed), "",
               "Passing means the registered constructed seven-day full-budget fixture and technical checks passed; it does not mean a real society ran or that personality/value measurements are validated.", ""]
    if error:
        summary += ["What remains: " + error, ""]
    for outcome in suite.history_results:
        summary += [f"- {outcome['fixture']}: actual input {outcome['measured_input_tokens_min']:,}-{outcome['measured_input_tokens_max']:,} tokens; allocated capacity {outcome['allocated_context']:,}; model GPU memory up to {outcome['maximum_model_vram_bytes']/1e9:.2f} GB."]
    (run.path / "READ_THIS_RESULT.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    update_index(root, models, model["id"], result)
    if final_status == "interrupted":
        raise KeyboardInterrupt
    return final_status == "technical_ready"


class SessionLock:
    def __init__(self, root):
        self.path = root / "results/.finish_session.lock"

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            descriptor = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError as exc:
            raise CheckFailed("Another finish-runner session may be active. Use only one test window. If a previous session was force-closed, confirm it has stopped before removing results/.finish_session.lock.") from exc
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump({"pid": os.getpid(), "started_utc": timestamp()}, stream)
        return self

    def __exit__(self, *args):
        self.path.unlink(missing_ok=True)


def verify_software(root, settings):
    cfg = {**settings, "results_directory": "results"}
    run = Run(root, cfg, "verify_finish")
    completed = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=root,
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
    text = completed.stdout + completed.stderr
    (run.path / "software_tests.txt").write_text(text, encoding="utf-8")
    print(text, end="", flush=True)
    run.notes.append("Offline software tests use synthetic server replies. They do not download models, connect to Ollama, or run GPU inference.")
    run.finish("software_checks_passed_not_gpu_tested" if completed.returncode == 0 else "failed", None if completed.returncode == 0 else "Offline tests failed")
    return completed.returncode


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["verify", "status", "llama-history", "other-five", "all-six", "one", "download", "prepare-history", "retry-qwen-phi"])
    parser.add_argument("--model", choices=list(FAMILIES))
    parser.add_argument("--download", action="store_true", help="Download a missing selected model before its checks")
    parser.add_argument("--force", action="store_true", help="Repeat models already passed under the current code/settings")
    parser.add_argument("--history-file", type=Path, help="Optional JSON with world and expected_markers for an additional captured-history check")
    args = parser.parse_args(argv)
    try:
        settings, models = load_settings()
        if args.mode == "verify":
            return verify_software(ROOT, settings)
        if args.mode == "status":
            show_status()
            return 0
        if args.mode == "prepare-history":
            run = Run(ROOT, {**settings, "results_directory": "results"}, "prepared_history")
            for days in settings["history_days"]:
                world, expected = history_fixture(days)
                write_json(run.path / f"history_day{days}.json", {"world": world, "expected_markers": expected})
            run.notes.append("Constructed fixtures only. No model requests or GPU inference were performed.")
            run.finish("offline_prepared_not_gpu_tested")
            return 0
        if args.mode in ("one", "download") and not args.model:
            raise CheckFailed("Specify --model for this command")
        selected = [m for m in models if
                    (args.mode == "llama-history" and m["id"] == "llama31_8b") or
                    (args.mode == "other-five" and m["id"] != "llama31_8b") or
                    (args.mode == "retry-qwen-phi" and m["id"] in TARGET_MODELS) or
                    args.mode == "all-six" or
                    (args.mode in ("one", "download") and m["id"] == args.model)]
        if not selected:
            raise CheckFailed("No selected model matched")
        passed = True
        with SessionLock(ROOT):
            for model in selected:
                if args.mode == "download":
                    run = Run(ROOT, {**settings, "model": model["runtime_reference"], "results_directory": "results/" + model["id"]}, "download")
                    try:
                        pull(run)
                        run.finish("download_complete_not_gpu_tested")
                    except Exception as exc:
                        run.finish("failed", str(exc))
                        passed = False
                    continue
                try:
                    success = run_model(ROOT, settings, models, model, download=args.download,
                                        history_only=args.mode == "llama-history", force=args.force, history_file=args.history_file)
                    passed &= success
                except KeyboardInterrupt:
                    raise
                except Exception as exc:
                    passed = False
                    print(model["name"] + ": setup failed: " + str(exc), flush=True)
        show_status()
        return 0 if passed else 1
    except KeyboardInterrupt:
        print("Stopped. Partial results have been retained.", flush=True)
        return 130
    except Exception as exc:
        print("Setup error: " + str(exc), file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
