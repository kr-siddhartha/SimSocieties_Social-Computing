"""Offline checks for all adapters and capacity reporting. No live model calls."""
import contextlib
import copy
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from finish_step3 import (ROOT, FAMILIES, CapacityLimit, FinishSuite, already_ready, code_fingerprint,
                         load_settings, run_model, update_index)
from history_fixtures import audit_schema, history_fixture
from protocol import CheckFailed, messages
from fixtures import state
from runtime import Run, write_json


def value_for(spec):
    if "enum" in spec:
        return spec["enum"][0]
    if spec["type"] == "object":
        return {key: value_for(item) for key, item in spec["properties"].items()}
    if spec["type"] == "string":
        return "A concise synthetic reply."
    if spec["type"] == "number":
        return 0
    if "null" in spec["type"]:
        return None
    raise AssertionError(spec)


class FakeRuntime:
    def __init__(self, model, canary_accepts=False, bad_marker=False, gpu=True, maximum=131072):
        self.model = model
        self.digest = "sha256:" + "b" * 64
        self.family = FAMILIES[model["id"]][0]
        self.canary_accepts = canary_accepts
        self.bad_marker = bad_marker
        self.gpu = gpu
        self.maximum = maximum
        self.loaded = False
        self.context = 16384
        self.calls = []

    def call(self, endpoint, payload=None):
        if endpoint == "/api/version":
            return {"version": "synthetic-offline-runtime"}
        if endpoint == "/api/tags":
            return {"models": [{"name": self.model["runtime_reference"], "digest": self.digest}]}
        if endpoint == "/api/show":
            return {"details": {"family": self.family, "quantization_level": "Q4_K_M"},
                    "model_info": {"general.architecture": self.family, self.family + ".context_length": self.maximum},
                    "template": "synthetic-test-template-not-a-real-model-template"}
        if endpoint == "/api/ps":
            return {"models": [{"name": self.model["runtime_reference"], "digest": self.digest,
                                "context_length": self.context, "size": 8_000_000_000,
                                "size_vram": 7_000_000_000 if self.gpu else 0}] if self.loaded else []}
        if endpoint == "/api/generate" and payload.get("keep_alive") == 0:
            self.loaded = False
            return {"done": True}
        if endpoint not in ("/api/generate", "/api/chat"):
            raise AssertionError(endpoint)
        self.calls.append((endpoint, copy.deepcopy(payload)))
        self.context = payload["options"]["num_ctx"]
        self.loaded = True
        raw = payload.get("prompt") or json.dumps(payload["messages"])
        tokens = max(32, len(raw.encode("utf-8")) // 4)
        if tokens + payload["options"]["num_predict"] + 64 > self.context and not self.canary_accepts:
            raise CheckFailed("Ollama HTTP 400: input length exceeds the context length")
        value = value_for(payload["format"])
        if "messages" in payload:
            user = next(item["content"] for item in payload["messages"] if item["role"] == "user")
        else:
            user = raw.split("<|start_header_id|>user<|end_header_id|>\n\n", 1)[1].split("<|eot_id|>", 1)[0]
        try:
            inputs = json.loads(user)
        except ValueError:
            inputs = {}
        if "own_private_token" in value:
            value["own_private_token"] = inputs["own_private_history"][0]["diagnostic_token"]
            value["public_marker"] = "PUBLIC_DAY1_WATER_22_5"
        if "begin_marker" in value:
            for key in ("begin_marker", "middle_marker", "end_marker"):
                value[key] = next(event[key] for event in inputs["world"]["public_history"] if key in event)
            if self.bad_marker:
                value["middle_marker"] = "wrong-marker"
        response = {"done": True, "done_reason": "stop", "prompt_eval_count": tokens, "eval_count": 32,
                    "load_duration": 1_000_000, "eval_duration": 1_000_000}
        if endpoint == "/api/chat":
            response["message"] = {"role": "assistant", "content": json.dumps(value)}
        else:
            response["response"] = json.dumps(value)
        return response


class FinishChecks(unittest.TestCase):
    def setUp(self):
        self.settings, self.models = load_settings()
        (ROOT / "results").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="finish_unit_", dir=ROOT / "results")
        self.root = Path(self.temp.name)
        for relative in ("finish_step3.py", "history_fixtures.py", "protocol.py", "fixtures.py", "runtime.py", "step3.py", "response_limits.py",
                         "config/finish_settings.json", "config/recommended_six_models.json"):
            destination = self.root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, destination)
        self.stdout = contextlib.redirect_stdout(io.StringIO())
        self.stdout.__enter__()
        self.environment = patch("finish_step3.environment", return_value={"synthetic": True})
        self.environment.start()
        self.sampler_start = patch("runtime.Sampler.start")
        self.sampler_stop = patch("runtime.Sampler.stop")
        self.sampler_start.start()
        self.sampler_stop.start()

    def tearDown(self):
        self.sampler_stop.stop()
        self.sampler_start.stop()
        self.environment.stop()
        self.stdout.__exit__(None, None, None)
        self.assertTrue(self.root.resolve().is_relative_to((ROOT / "results").resolve()))
        self.temp.cleanup()

    def suite(self, index=0, **options):
        model = self.models[index]
        cfg = {**self.settings, "model": model["runtime_reference"], "results_directory": "results/" + model["id"]}
        run = Run(self.root, cfg, "test")
        client = FakeRuntime(model, **options)
        suite = FinishSuite(run, model, client)
        suite.inventory()
        return suite, client

    def test_six_transports_and_no_shared_llama_stop_markers(self):
        for index, model in enumerate(self.models):
            suite, client = self.suite(index)
            suite.verify_no_truncation()
            suite.request("adapter_smoke", "smoke", "R01", state())
            endpoint, body = client.calls[-1]
            self.assertIs(body["truncate"], False)
            self.assertIs(body["shift"], False)
            self.assertIs(body["think"], False)
            if model["id"] == "llama31_8b":
                self.assertEqual(endpoint, "/api/generate")
                self.assertIn("<|begin_of_text|>", body["prompt"])
            else:
                self.assertEqual(endpoint, "/api/chat")
                self.assertNotIn("stop", body["options"])
                self.assertNotIn("prompt", body)

    def test_oversized_acceptance_cannot_pass(self):
        suite, client = self.suite(canary_accepts=True)
        with self.assertRaisesRegex(CheckFailed, "accepted the deliberately oversized"):
            suite.verify_no_truncation()
        self.assertFalse(suite.safe_contexts)
        self.assertEqual(suite.run.records, [])

    def test_ordinary_transport_error_cannot_pass_negative_check(self):
        suite, client = self.suite()
        def fail(*args, **kwargs):
            raise CheckFailed("Connection reset")
        client.call = fail
        with self.assertRaisesRegex(CheckFailed, "Cannot verify no-truncation"):
            suite.verify_no_truncation()
        self.assertFalse(suite.safe_contexts)

    def test_full_history_fixture_counts_and_no_forced_answers(self):
        world, expected = history_fixture(7)
        records = [event for event in world["public_history"] if "message" in event]
        self.assertEqual(len(records), 504)
        self.assertTrue(all(len(event["message"].split()) == 60 for event in records))
        self.assertEqual(len({event["message"] for event in records}), 504)
        for name in expected:
            self.assertNotIn("enum", audit_schema()["properties"][name])
            self.assertNotIn("const", audit_schema()["properties"][name])

    def test_real_token_counts_drive_capacity_growth(self):
        suite, client = self.suite()
        suite.verify_no_truncation()
        suite.strong_history()
        outcome = suite.history_results[-1]
        self.assertEqual(outcome["fixture"], "day7")
        self.assertGreaterEqual(outcome["measured_input_tokens_min"], 16000)
        self.assertGreater(outcome["allocated_context"], 32768)
        # Every attempted long input is identical except for its capacity.
        full = [body["prompt"] for endpoint, body in client.calls if endpoint == "/api/generate" and "history_fixture_description" in body.get("prompt", "") and len(body["prompt"]) > 250000]
        self.assertTrue(full)
        self.assertEqual(len(set(full[:-1])), 1)  # audit repeated intact at larger capacities

    def test_memory_failure_is_not_retried_at_bigger_capacities(self):
        suite, client = self.suite(bad_marker=True)
        suite.verify_no_truncation()
        world, expected = history_fixture(1)
        with self.assertRaisesRegex(CheckFailed, "one permitted repair"):
            suite.test_history(world, expected, "day1", False)
        self.assertEqual(len(suite.run.records), 2)
        self.assertEqual({record["context"] for record in suite.run.records}, {16384})

    def test_supported_capacity_limit_is_not_a_pass(self):
        suite, client = self.suite(maximum=16384)
        suite.verify_no_truncation()
        world, expected = history_fixture(7)
        with self.assertRaises(CapacityLimit):
            suite.test_history(world, expected, "day7", True)
        self.assertNotIn("strong_history", suite.completed)

    def test_positive_gpu_residency_is_required(self):
        suite, client = self.suite(gpu=False)
        suite.verify_no_truncation()
        with self.assertRaisesRegex(CheckFailed, "CPU-only"):
            suite.smoke()

    def test_complete_qwen_run_and_resumability(self):
        model = self.models[1]
        client = FakeRuntime(model)
        ok = run_model(self.root, self.settings, self.models, model, client=client)
        self.assertTrue(ok)
        index = json.loads((self.root / "results/FINAL_STEP3_STATUS.json").read_text())
        self.assertFalse(index["step3_complete_for_selected_six"])
        item = index["models"][model["id"]]
        self.assertEqual(item["status"], "technical_ready")
        self.assertEqual(len(item["history_results"]), 3)
        count = len(client.calls)
        self.assertTrue(run_model(self.root, self.settings, self.models, model, client=client))
        self.assertEqual(len(client.calls), count)
        (self.root / "config/finish_settings.json").write_text(json.dumps({**self.settings, "temperature": 0.6}))
        self.assertFalse(already_ready(self.root, model, client, code_fingerprint(self.root)))

    def test_all_six_are_required_for_global_completion(self):
        fingerprint = code_fingerprint(self.root)
        for model in self.models[:-1]:
            index = update_index(self.root, self.models, model["id"], {"status": "technical_ready", "code_fingerprint": fingerprint})
            self.assertFalse(index["step3_complete_for_selected_six"])
        index = update_index(self.root, self.models, self.models[-1]["id"], {"status": "technical_ready", "code_fingerprint": fingerprint})
        self.assertTrue(index["step3_complete_for_selected_six"])

    def test_llama_reuses_only_matching_successful_prior_evidence(self):
        suite, client = self.suite()
        for stage in ("smoke", "actions", "memory"):
            folder = self.root / "results" / (stage + "_historical_fixture")
            write_json(folder / "status.json", {"status": "technical_checks_passed_scientific_validation_pending"})
            write_json(folder / "metadata.json", {"selected_model": {"digest": client.digest}})
            write_json(folder / "config_snapshot.json", {**suite.cfg, "suite_version": "synthetic_historical_test"})
            write_json(folder / "summary.json", {"valid_attempts": {"smoke": 3, "actions": 38, "memory": 60}[stage]})
        suite.inherited_llama_core()
        self.assertEqual(set(suite.completed), {"smoke", "actions", "memory"})
        write_json(self.root / "results/memory_historical_fixture/metadata.json", {"selected_model": {"digest": "wrong"}})
        suite.completed = []
        with self.assertRaisesRegex(CheckFailed, "Matching successful"):
            suite.inherited_llama_core()


if __name__ == "__main__":
    unittest.main(verbosity=2)
