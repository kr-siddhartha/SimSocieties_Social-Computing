"""Run explicitly requested local engineering checks; never starts a full society."""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import traceback

from fixtures import GOVERNMENTS, STAGES, full_budget_history, seed_discussion, state
from protocol import CheckFailed, ContextBlocked, context_guard, messages, raw_prompt, schema, strict_json, validate
from runtime import Client, Run, environment, write_json

ROOT = Path(__file__).resolve().parent
MODEL = "llama3.1:8b-instruct-q4_K_M"


def load_config(path):
    config = strict_json(Path(path).read_text(encoding="utf-8-sig"))
    if config["model"] != MODEL or config["expected_quantization"] != "Q4_K_M":
        raise CheckFailed("This kit's prompt/context checks are specifically for Llama 3.1 8B Q4_K_M. A different model requires an explicit protocol adaptation.")
    for key in ("num_ctx", "num_predict", "base_seed", "action_repetitions", "smoke_repetitions", "timeout_seconds"):
        if type(config[key]) is not int or config[key] <= 0:
            raise CheckFailed(f"{key} must be a positive integer")
    if config["repair_attempts"] != 1:
        raise CheckFailed("The v0.3 protocol permits exactly one repair attempt")
    if config["num_ctx"] > 131072 or config["num_predict"] >= config["num_ctx"]:
        raise CheckFailed("Invalid configured context/output limits")
    for key in ("temperature", "top_p", "repeat_penalty"):
        if type(config[key]) not in (int, float) or not math.isfinite(config[key]):
            raise CheckFailed(f"{key} must be a finite number")
    if not 0 <= config["temperature"] <= 2 or not 0 < config["top_p"] <= 1 or config["repeat_penalty"] <= 0:
        raise CheckFailed("Invalid generation settings")
    if type(config["top_k"]) is not int or config["top_k"] < 0 or type(config["require_gpu"]) is not bool:
        raise CheckFailed("Invalid top_k/require_gpu setting")
    if not config["context_sizes"] or any(type(x) is not int or not 1024 <= x <= 131072 for x in config["context_sizes"]):
        raise CheckFailed("Context sizes must be integers between 1024 and 131072")
    if config["context_sizes"] != sorted(set(config["context_sizes"])):
        raise CheckFailed("Context sizes must be unique and increasing")
    return config


class Suite:
    def __init__(self, run, client=None):
        self.run = run
        self.cfg = run.config
        self.client = client or Client(self.cfg["base_url"], self.cfg["timeout_seconds"])
        self.digest = None

    def inventory(self, lock=True):
        self.run.metadata["environment"] = environment()
        self.run.metadata["ollama_version"] = self.client.call("/api/version")
        tags = self.client.call("/api/tags")
        self.run.metadata["installed_models"] = tags
        matches = [m for m in tags.get("models", []) if m.get("name") == self.cfg["model"] or m.get("model") == self.cfg["model"]]
        if not matches:
            raise CheckFailed(f"Model is not downloaded. Run 02_download_model.cmd, then repeat 01_check_setup.cmd. Required model: {self.cfg['model']}")
        model = matches[0]
        self.digest = model.get("digest")
        if not isinstance(self.digest, str) or len(self.digest) < 32:
            raise CheckFailed("Ollama did not provide a usable immutable model digest")
        details = self.client.call("/api/show", {"model": self.cfg["model"]})
        self.run.metadata["model_show"] = details
        self.run.metadata["selected_model"] = model
        info = details.get("details", {})
        if info.get("family") != "llama" or info.get("quantization_level") != self.cfg["expected_quantization"]:
            raise CheckFailed("Loaded model family/quantization does not match the tested Llama setup")
        maximum = details.get("model_info", {}).get("llama.context_length")
        if not isinstance(maximum, int):
            raise CheckFailed("Cannot verify this model's supported context length")
        if max([self.cfg["num_ctx"]] + self.cfg["context_sizes"]) > maximum:
            raise CheckFailed(f"Configured context exceeds model metadata maximum {maximum}")
        path = self.run.root / "model_lock.json"
        if path.exists():
            saved = strict_json(path.read_text(encoding="utf-8"))
            if saved.get("model") != self.cfg["model"] or saved.get("digest") != self.digest:
                raise CheckFailed("Model differs from model_lock.json. Preserve the old lock and results; review and explicitly start a new model setup before accepting a new digest.")
        elif lock:
            write_json(path, {"model": self.cfg["model"], "digest": self.digest, "quantization": info["quantization_level"]})
        self.run.notes.append(f"Model digest recorded: {self.digest}. Model license/template/parameters are retained in metadata.json.")
        print("Model and settings checked. This check has not generated a response.", flush=True)

    def verify_digest(self):
        tags = self.client.call("/api/tags")
        model = next((m for m in tags.get("models", []) if m.get("name") == self.cfg["model"] or m.get("model") == self.cfg["model"]), {})
        if model.get("digest") != self.digest:
            raise CheckFailed("The model changed or disappeared during this run")

    def request(self, label, stage, who, world, private=None, ctx=None, extra_check=None):
        items = messages(stage, who, world, private)
        original = copy.deepcopy(items)
        context = ctx or self.cfg["num_ctx"]
        seed = (self.cfg["base_seed"] + int(hashlib.sha256(label.encode()).hexdigest()[:8], 16)) % 2147483647
        for attempt in range(2):
            directory = self.run.artifact(label + f"_attempt{attempt}")
            rendered = raw_prompt(items)
            (directory / "prompt.txt").write_text(rendered, encoding="utf-8")
            write_json(directory / "messages.json", items)
            try:
                bound = context_guard(rendered, context, self.cfg["num_predict"])
            except ContextBlocked as exc:
                write_json(directory / "validation.json", {"status": "blocked_before_request", "error": str(exc)})
                raise
            payload = {"model": self.cfg["model"], "prompt": rendered, "raw": True, "stream": False,
                       "format": schema(stage, who, world), "keep_alive": self.cfg["keep_alive"],
                       "options": {"num_ctx": context, "num_predict": self.cfg["num_predict"],
                                   "temperature": self.cfg["temperature"], "top_p": self.cfg["top_p"], "top_k": self.cfg["top_k"],
                                   "repeat_penalty": self.cfg["repeat_penalty"], "seed": seed,
                                   "stop": ["<|eot_id|>", "<|end_of_text|>", "<|start_header_id|>"]}}
            write_json(directory / "request.json", payload)
            self.run.event("request_started", label=label, attempt=attempt, seed=seed, context=context)
            print(f"{label} (attempt {attempt + 1}, context {context})", flush=True)
            start = time.perf_counter()
            try:
                response = self.client.call("/api/generate", payload)
            except Exception as exc:
                write_json(directory / "transport_error.json", {"error": str(exc), "elapsed_seconds": time.perf_counter() - start})
                raise
            elapsed = time.perf_counter() - start
            write_json(directory / "raw_response.json", response)
            content = response.get("response", "")
            (directory / "response.txt").write_text(content if isinstance(content, str) else repr(content), encoding="utf-8")
            record = {"label": label, "stage": stage, "agent": who, "government": world.get("government"),
                      "attempt": attempt, "context": context, "input_byte_upper_bound": bound,
                      "wall_seconds": round(elapsed, 6), "prompt_tokens": response.get("prompt_eval_count"),
                      "output_tokens": response.get("eval_count"), "done_reason": response.get("done_reason"),
                      "load_seconds": response.get("load_duration", 0) / 1e9,
                      "generation_seconds": response.get("eval_duration", 0) / 1e9, "valid": False}
            gen_time = record["generation_seconds"]
            record["output_tokens_per_second"] = response.get("eval_count", 0) / gen_time if gen_time else None
            self.run.records.append(record)
            # Runtime failures are not semantic action repairs. Preserve and stop.
            ps = self.client.call("/api/ps")
            write_json(directory / "loaded_models.json", ps)
            running = next((m for m in ps.get("models", []) if m.get("digest") == self.digest), None)
            if not running:
                raise CheckFailed("Cannot verify the selected model's runtime residency")
            record["model_vram_bytes"] = running.get("size_vram", 0)
            record["runtime_context"] = running.get("context_length")
            record["runtime_size_bytes"] = running.get("size")
            if self.cfg["require_gpu"] and running.get("size_vram", 0) <= 0:
                raise CheckFailed("Ollama reports no GPU residency for this model. CPU-only output does not pass the GPU check.")
            if not isinstance(running.get("context_length"), int) or running["context_length"] < context:
                raise CheckFailed("Ollama did not allocate the requested context. Update Ollama and check runtime settings.")
            try:
                if not response.get("done") or response.get("done_reason") != "stop":
                    raise CheckFailed(f"Generation did not finish normally: {response.get('done_reason')}; possible output truncation")
                value = validate(strict_json(content), stage, who, world)
                if extra_check:
                    extra_check(value)
                record["valid"] = True
                write_json(directory / "validation.json", {"status": "valid", "parsed_action": value})
                self.run.event("request_validated", label=label, attempt=attempt)
                return value
            except CheckFailed as exc:
                record["validation_error"] = str(exc)
                write_json(directory / "validation.json", {"status": "invalid", "error": str(exc)})
                if attempt:
                    raise CheckFailed(f"{label} failed after its one permitted repair: {exc}") from exc
                # Exact original state + invalid response + error; no replacement action.
                items = copy.deepcopy(original) + [
                    {"role": "assistant", "content": str(content)},
                    {"role": "user", "content": "Your required response failed validation: " + str(exc) + ". From the SAME original situation, return a corrected JSON response using the original schema. This is the one permitted repair attempt."}]

    def smoke(self):
        for i in range(self.cfg["smoke_repetitions"]):
            self.request(f"smoke_{i+1}", "smoke", "R01", state())
        self.run.notes.append("Basic real-response checks completed, including GPU residency and response timing.")

    def actions(self):
        count = 0
        for repetition in range(self.cfg["action_repetitions"]):
            for gi, government in enumerate(GOVERNMENTS):
                for si, stage in enumerate(STAGES):
                    if stage == "ruler_choice" and government != "single_ruler":
                        continue
                    who = "R01" if stage == "ruler_choice" else ["R01", "R07", "R13", "R19"][(si + gi + repetition) % 4]
                    world = state(government)
                    if stage in ("reply", "final_proposal"):
                        world["public_history"] = seed_discussion()
                    self.request(f"action_{repetition+1}_{government}_{stage}_{who}", stage, who, world)
                    count += 1
        self.run.notes.append(f"Completed {count} prescribed action cases. Profiles rotate across cases; this is not a full factorial personality experiment.")

    def memory(self):
        agents = ["R01", "R07", "R13", "R19"]
        for government in GOVERNMENTS:
            histories = {who: [{"kind": "synthetic_prior_private_record", "diagnostic_token": f"PRIVATE_{government}_{who}_6bfe", "package_id": "K2"}] for who in agents}
            tokens = {who: histories[who][0]["diagnostic_token"] for who in agents}
            world = state(government)
            world["public_history"] = [{"public_marker": "PUBLIC_DAY1_WATER_22_5", "event": "Morning available water is 22.5 units."}]
            for stage in ("initial_proposal", "reply", "final_proposal"):
                snapshot = copy.deepcopy(world)
                pending = []
                for who in agents:
                    prompt = json.dumps(messages(stage, who, snapshot, histories[who]))
                    if any(token in prompt for other, token in tokens.items() if other != who):
                        raise CheckFailed("Private history isolation failed before a model request")
                    for pending_value in pending:
                        # Snapshot equality below is the order-independent barrier check.
                        if snapshot != world:
                            raise CheckFailed("A pending same-round action mutated the visible world")
                    def public_check(value):
                        if any(t in json.dumps(value) for t in tokens.values()):
                            raise CheckFailed("A public response disclosed a private diagnostic token")
                    pending.append(self.request(f"memory_{government}_{stage}_{who}", stage, who, snapshot, histories[who], extra_check=public_check))
                # Publish only after every call in this round is complete.
                world["public_history"].append({"stage": stage, "messages": pending})
                self.run.event("round_published", government=government, stage=stage, agents=agents)
            before_ballots = copy.deepcopy(world)
            for who in agents:
                ballot = self.request(f"memory_{government}_private_vote_{who}", "vote", who, world, histories[who])
                histories[who].append({"kind": "own_private_vote", "package_id": ballot["package_id"]})
            if world != before_ballots:
                raise CheckFailed("Private ballots entered public memory")
            for who in agents:
                def audit_check(value, owner=who):
                    if value["own_private_token"] != tokens[owner] or value["public_marker"] != "PUBLIC_DAY1_WATER_22_5":
                        raise CheckFailed("Identity/private-history/public-event retrieval failed")
                self.request(f"memory_{government}_audit_{who}", "memory_audit", who, world, histories[who], extra_check=audit_check)
        self.run.notes.append("Four-resident communication harness checked in each government, within a 24-resident fixture. Full-day allocation/governance execution remains step 5. Audit outputs were never added to agent memory.")

    def context(self, history_file=None):
        for ctx in self.cfg["context_sizes"]:
            world = state()
            # Grow a fixed, explicitly synthetic history until it occupies ~70% of
            # the conservative byte budget. Actual measured tokens are reported.
            event = {"event": "Synthetic public history: water arrived, residents discussed distribution and the final policy was recorded."}
            while True:
                trial = copy.deepcopy(world)
                trial["public_history"].append(event)
                bound = len(raw_prompt(messages("initial_proposal", "R01", trial)).encode("utf-8"))
                if bound + self.cfg["num_predict"] + 32 > ctx * 0.8:
                    break
                world = trial
            self.request(f"context_synthetic_{ctx}", "initial_proposal", "R01", world, ctx=ctx)
        world = state()
        world["public_history"] = full_budget_history()
        rendered = raw_prompt(messages("initial_proposal", "R01", world))
        diagnostic = {"fixture": "synthetic full discussion-word-budget fixture; not empirical; excludes policies and other events",
                      "utf8_bytes_upper_bound": len(rendered.encode("utf-8")), "context_checked": max(self.cfg["context_sizes"]),
                      "exact_token_count": None, "sent_to_model": False, "seven_day_feasibility": "not_established"}
        try:
            context_guard(rendered, max(self.cfg["context_sizes"]), self.cfg["num_predict"])
            diagnostic["guard_result"] = "Fits conservative bound, but this fixture was not submitted and is not a full simulation."
        except ContextBlocked as exc:
            diagnostic["guard_result"] = str(exc)
        write_json(self.run.path / "seven_day_capacity_diagnostic.json", diagnostic)
        self.run.notes.append("Context probes use synthetic text; consult actual prompt_tokens in call_metrics.csv. Allocating 32768 context does not mean a 32768-token prompt was tested. The full-budget discussion fixture and seven-day feasibility remain separately reported.")
        if history_file:
            source = Path(history_file).resolve()
            text = source.read_text(encoding="utf-8-sig")
            write_json(self.run.path / "supplied_history_provenance.json", {"path": str(source), "sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "bytes": source.stat().st_size})
            world["public_history"] = [{"supplied_complete_history_text": text}]
            self.request("context_user_supplied_history", "initial_proposal", "R01", world, ctx=max(self.cfg["context_sizes"]))
            self.run.notes.append("The supplied history file was retained in full and tested. Its completeness as an actual seven-day history still needs researcher verification.")


def prepare(run):
    examples = []
    for government in GOVERNMENTS:
        for stage in STAGES:
            if stage == "ruler_choice" and government != "single_ruler":
                continue
            world = state(government)
            world["public_history"] = seed_discussion() if stage in ("reply", "final_proposal") else []
            items = messages(stage, "R01", world)
            prompt = raw_prompt(items)
            bound = context_guard(prompt, run.config["num_ctx"], run.config["num_predict"])
            examples.append({"government": government, "stage": stage, "synthetic": True, "messages": items, "schema": schema(stage, "R01", world), "input_byte_upper_bound": bound})
    write_json(run.path / "prepared_examples.json", examples)
    run.notes.append(f"Prepared {len(examples)} synthetic examples offline. No Ollama request, model download, or GPU inference was performed.")


def pull(run):
    # Explicit user-invoked mode only. Default Ollama model storage stays outside
    # the cloud-synced project; this function never changes the storage setting.
    args = ["ollama", "pull", run.config["model"]]
    run.event("download_requested", command=args)
    print("Downloading the named model through Ollama. Internet is needed for this step.", flush=True)
    with (run.path / "download.log").open("w", encoding="utf-8") as log:
        proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        try:
            for line in proc.stdout:
                log.write(line)
                log.flush()
                print(line.rstrip(), flush=True)
            result = proc.wait()
        except BaseException:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
            raise
    if result:
        raise CheckFailed(f"Ollama download exited with code {result}; inspect download.log. Partial downloads may be resumed by rerunning this command.")
    run.notes.append("Download finished. Run doctor next to record and lock the installed digest. No generation was requested by this download mode.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["verify", "prepare", "doctor", "pull", "smoke", "actions", "memory", "context", "all"])
    parser.add_argument("--config", type=Path, default=ROOT / "config" / "local_model.json")
    parser.add_argument("--history-file", type=Path, help="Optional full UTF-8 public history for context/all; never silently shortened")
    args = parser.parse_args(argv)
    run = None
    try:
        if sys.version_info < (3, 10):
            raise CheckFailed("Python 3.10 or newer is required")
        config = load_config(args.config)
        run = Run(ROOT, config, args.mode)
        if args.mode == "verify":
            result = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=ROOT,
                                    capture_output=True, text=True, encoding="utf-8", errors="replace")
            (run.path / "software_tests.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
            print(result.stdout + result.stderr, end="", flush=True)
            if result.returncode:
                raise CheckFailed("Offline software checks failed; inspect software_tests.txt")
            run.notes.append("Offline software checks passed using synthetic responses. No GPU inference, model download, or live Ollama request occurred.")
            run.finish("software_checks_passed_not_gpu_tested")
            return 0
        if args.mode == "prepare":
            prepare(run)
            run.finish("offline_prepared_not_gpu_tested")
            return 0
        run.metadata["environment"] = environment()
        if args.mode == "pull":
            pull(run)
            run.finish("download_complete_not_gpu_tested")
            return 0
        suite = Suite(run)
        suite.inventory()
        if args.mode == "doctor":
            run.notes.append("Setup check only: GPU inference is untested. Continue with smoke, actions, memory and context.")
            run.finish("setup_checked_not_gpu_tested")
            return 0
        run.sampler.start()
        selected = ("smoke", "actions", "memory", "context") if args.mode == "all" else (args.mode,)
        for stage in selected:
            if stage == "context":
                suite.context(args.history_file)
            else:
                getattr(suite, stage)()
        suite.verify_digest()
        write_json(run.path / "readiness.json", {
            "completed_suites": list(selected), "all_four_suites_completed_in_this_run": args.mode == "all",
            "gpu_residency_required": config["require_gpu"], "seven_day_full_history_feasibility": "not_established",
            "personality_validated": False, "psychometric_measurement_validated": False,
            "full_society_simulator_implemented": False,
            "next": "Inspect raw logs, technical failure rates and context limits; then proceed with disposition checks and scripted engine implementation."})
        run.finish("technical_checks_passed_scientific_validation_pending")
        return 0
    except KeyboardInterrupt:
        if run:
            run.finish("interrupted", "Interrupted by user. Partial evidence retained; an interrupted inference may still finish inside Ollama.")
        return 130
    except Exception as exc:
        if run:
            (run.path / "error_traceback.txt").write_text(traceback.format_exc(), encoding="utf-8")
            run.finish("failed", str(exc))
        else:
            print(f"Setup error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
