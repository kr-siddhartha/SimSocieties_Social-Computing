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
from finish_step3 import (COMPATIBILITY, ROOT, CapacityLimit, FinishSuite, already_ready, code_fingerprint,
                         evidence_current, load_settings, run_model, update_index)
from history_fixtures import audit_schema, history_fixture
from model_support import _DEEPSEEK_ASSISTANT, _DEEPSEEK_USER
from protocol import CheckFailed, messages, validate, validate_memory_audit
from fixtures import state
from response_limits import MARKER_PATTERN, MESSAGE_PATTERN, PUBLIC_INSTRUCTION, PUBLIC_REPAIR
from runtime import Run, file_hash, write_json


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
        self.family = model["families"][0]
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
        elif self.model["id"] == "deepseek8":
            user = raw.split(_DEEPSEEK_USER, 1)[1].split(_DEEPSEEK_ASSISTANT, 1)[0]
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
                         "config/finish_settings.json", "config/models.json", "model_support.py"):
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

    def test_candidate_transports_and_no_shared_llama_stop_markers(self):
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
            elif model["id"] == "deepseek8":
                self.assertEqual(endpoint, "/api/generate")
                self.assertIs(body["raw"], True)
                self.assertTrue(body["prompt"].endswith(_DEEPSEEK_ASSISTANT + "<think>\n\n</think>\n\n"))
                self.assertNotIn("messages", body)
                self.assertNotIn("<|eot_id|>", body["options"]["stop"])
            else:
                self.assertEqual(endpoint, "/api/chat")
                self.assertNotIn("stop", body["options"])
                self.assertNotIn("prompt", body)

    def test_retry_prompts_keep_budget_and_memory_validation(self):
        world = dict(state(), official_allocation=0.8)
        action = json.loads(messages("voluntary_action", "R19", world)[-1]["content"])
        self.assertIn("reserve_offer + gift_amount <= 0.8", action["task"])
        value = {"agent_id": "R19", "reserve_offer": 0.5, "gift_recipient": "R01", "gift_amount": 0.5}
        with self.assertRaisesRegex(CheckFailed, "exceeds own official allocation"):
            validate(value, "voluntary_action", "R19", world)
        self.assertEqual(validate(dict(value, gift_amount=0.3), "voluntary_action", "R19", world)["gift_amount"], 0.3)

        audit = json.loads(messages("memory_audit", "R01", world)[-1]["content"])
        self.assertIn("Do not replace underscores with spaces", audit["task"])
        with self.assertRaisesRegex(CheckFailed, "public_marker is incorrect"):
            validate_memory_audit({"own_private_token": "token", "public_marker": "PUBLIC_DAY1 WATER_22_5"},
                                  "token", "PUBLIC_DAY1_WATER_22_5")

    def test_deepseek_runs_all_history_fixtures_through_raw_adapter(self):
        model = next(item for item in self.models if item["id"] == "deepseek8")
        client = FakeRuntime(model)
        self.assertTrue(run_model(self.root, self.settings, self.models, model, client=client))
        index = json.loads((self.root / "results/step3/STATUS.json").read_text())
        item = index["models"][model["id"]]
        self.assertEqual(item["status"], "technical_ready")
        self.assertEqual([outcome["fixture"] for outcome in item["history_results"]], ["day1", "day3", "day7"])
        self.assertTrue(all(endpoint == "/api/generate" and body["raw"] for endpoint, body in client.calls))

    def test_message_length_retry_sends_the_constraint_to_ollama(self):
        for index, model in enumerate(self.models):
            with self.subTest(model=model["id"]):
                suite, client = self.suite(index)
                suite.verify_no_truncation()
                suite.request("bounded_proposal", "initial_proposal", "R01", state())
                _, body = client.calls[-1]
                rules = body["format"]["properties"]["message"]
                if model["id"] in ("apertus8", "smollm3", "deepseek8"):
                    self.assertEqual(rules["pattern"], MESSAGE_PATTERN)
                    self.assertRegex(" ".join(["word"] * 60), rules["pattern"])
                    self.assertNotRegex(" ".join(["word"] * 61), rules["pattern"])
                else:
                    self.assertNotIn("pattern", rules)

    def test_olmo_audit_enforces_format_but_does_not_supply_the_answer(self):
        suite, client = self.suite()
        suite.verify_no_truncation()
        world = state()
        correct = "PUBLIC_DAY1_WATER_22_5"
        world["public_history"] = [{"public_marker": correct}]
        private = [{"diagnostic_token": "PRIVATE_R01_CODE"}]
        suite.request("copy_marker", "memory_audit", "R01", world, private)
        _, body = client.calls[-1]
        marker_spec = body["format"]["properties"]["public_marker"]
        self.assertEqual(marker_spec, {"type": "string", "pattern": MARKER_PATTERN})
        task = json.loads(body["messages"][-1]["content"])
        self.assertEqual(task["response_schema"], body["format"])
        self.assertNotIn(correct, task["task"])
        self.assertRegex("OTHER_MARKER_42", MARKER_PATTERN)
        self.assertNotRegex("PUBLIC_DAY1 WATER_22_5", MARKER_PATTERN)
        with self.assertRaisesRegex(CheckFailed, "public_marker is incorrect"):
            validate_memory_audit({"own_private_token": "token", "public_marker": "OTHER_MARKER_42"},
                                  "token", correct)

    def test_apertus_cannot_publish_a_private_token_after_repair(self):
        suite, client = self.suite(1)
        suite.verify_no_truncation()
        normal_call = client.call

        def include_private_record(endpoint, payload=None):
            response = normal_call(endpoint, payload)
            if endpoint == "/api/chat":
                data = json.loads(payload["messages"][1]["content"])
                output = json.loads(response["message"]["content"])
                output["message"] = data["own_private_history"][0]["diagnostic_token"]
                response["message"]["content"] = json.dumps(output)
            return response

        client.call = include_private_record
        with self.assertRaisesRegex(CheckFailed, "one permitted repair: A public response disclosed"):
            suite.memory()
        self.assertEqual(len(suite.run.records), 2)
        self.assertFalse(any(record["valid"] for record in suite.run.records))
        first, second = [body for _, body in client.calls[-2:]]
        self.assertIn(PUBLIC_INSTRUCTION, json.loads(first["messages"][1]["content"])["task"])
        self.assertIn(PUBLIC_REPAIR, second["messages"][-1]["content"])
        self.assertNotIn("round_published", (suite.run.path / "events.jsonl").read_text(encoding="utf-8"))

    def test_compatibility_requires_the_exact_saved_pass_and_current_source(self):
        model_id = "smollm3"
        relative = "results/step3/smollm3/example/STEP3_RESULT.json"
        path = self.root / relative
        result = {"status": "technical_ready", "code_fingerprint": "older", "digest": "stable",
                  "result_file": relative}
        write_json(path, result)
        fingerprint = code_fingerprint(self.root)
        write_json(self.root / COMPATIBILITY, {"current_code_fingerprint": fingerprint,
                   "unchanged_model_evidence": {model_id: {**result, "result_sha256": file_hash(path)}}})
        self.assertTrue(evidence_current(self.root, model_id, result))
        self.assertFalse(evidence_current(self.root, "apertus8", result))
        self.assertFalse(evidence_current(self.root, model_id, result, "future"))
        self.assertFalse(evidence_current(self.root, model_id, {**result, "extra": True}))
        write_json(path, {**result, "status": "failed"})
        self.assertFalse(evidence_current(self.root, model_id, result))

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
        full = [json.dumps(body["messages"]) for endpoint, body in client.calls
                if endpoint == "/api/chat" and "history_fixture_description" in json.dumps(body["messages"])
                and len(json.dumps(body["messages"])) > 250000]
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

    def test_complete_candidate_run_and_reuse(self):
        model = self.models[1]
        client = FakeRuntime(model)
        ok = run_model(self.root, self.settings, self.models, model, client=client)
        self.assertTrue(ok)
        index = json.loads((self.root / "results/step3/STATUS.json").read_text())
        self.assertFalse(index["step3_complete_for_all_candidates"])
        item = index["models"][model["id"]]
        self.assertEqual(item["status"], "technical_ready")
        self.assertEqual(len(item["history_results"]), 3)
        count = len(client.calls)
        self.assertTrue(run_model(self.root, self.settings, self.models, model, client=client))
        self.assertEqual(len(client.calls), count)
        (self.root / "config/finish_settings.json").write_text(json.dumps({**self.settings, "temperature": 0.6}))
        self.assertFalse(already_ready(self.root, model, client, code_fingerprint(self.root)))

