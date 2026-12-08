"""Hermetic software checks. All model replies are synthetic; no inference occurs."""
import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fixtures import GOVERNMENTS, state
from protocol import CheckFailed, ContextBlocked, context_guard, messages, raw_prompt, schema, strict_json, validate, validate_memory_audit, repair_instruction
from runtime import Client, Run
from step3 import ROOT, Suite, load_config


def generated_value(spec):
    if "enum" in spec:
        return spec["enum"][0]
    if spec["type"] == "object":
        return {k: generated_value(s) for k, s in spec["properties"].items()}
    if spec["type"] == "string":
        return "A short synthetic technical reply."
    if spec["type"] == "number":
        return 0
    if "null" in spec["type"]:
        return None
    raise AssertionError(spec)


class FakeClient:
    """Never connects to any server, downloads a model, or uses the GPU."""
    def __init__(self, invalid=0, gpu=True):
        self.invalid = invalid
        self.gpu = gpu
        self.calls = []
        self.last_context = 16384
        self.digest = "sha256:" + "f" * 64

    def call(self, endpoint, payload=None):
        if endpoint == "/api/version":
            return {"version": "synthetic-test-version"}
        if endpoint == "/api/tags":
            return {"models": [{"name": "llama3.1:8b-instruct-q4_K_M", "digest": self.digest}]}
        if endpoint == "/api/show":
            return {"details": {"family": "llama", "quantization_level": "Q4_K_M"}, "model_info": {"llama.context_length": 131072}}
        if endpoint == "/api/ps":
            return {"models": [{"digest": self.digest, "context_length": self.last_context, "size_vram": 5_000_000_000 if self.gpu else 0, "size": 5_500_000_000}]}
        assert endpoint == "/api/generate"
        self.calls.append(copy.deepcopy(payload))
        self.last_context = payload["options"]["num_ctx"]
        value = generated_value(payload["format"])
        if "own_private_token" in value:
            part = payload["prompt"].split("<|start_header_id|>user<|end_header_id|>\n\n", 1)[1].split("<|eot_id|>", 1)[0]
            inputs = json.loads(part)
            value["own_private_token"] = inputs["own_private_history"][0]["diagnostic_token"]
            value["public_marker"] = "PUBLIC_DAY1_WATER_22_5"
        content = json.dumps(value)
        if self.invalid:
            self.invalid -= 1
            content = "invalid synthetic response"
        return {"done": True, "done_reason": "stop", "response": content, "prompt_eval_count": 600, "eval_count": 20,
                "eval_duration": 1_000_000, "load_duration": 1_000_000}


class ProtocolChecks(unittest.TestCase):
    def test_word_limit_feedback_keeps_limit_and_one_repair(self):
        for count in (64, 105):
            with self.assertRaises(CheckFailed) as caught:
                validate({"agent_id": "R01", "message": "word " * count}, "reply", "R01", state())
            error = str(caught.exception)
            self.assertIn(str(count), error)
            self.assertIn("maximum is 60", error)
            instruction = repair_instruction(error)
            self.assertIn("45 words", instruction)
            self.assertIn("one permitted repair", instruction)
            self.assertIn("unchanged 60-word maximum", instruction)
        validate({"agent_id": "R01", "message": "word " * 60}, "reply", "R01", state())

    def test_memory_audit_rejects_observed_truncated_token(self):
        value = {"agent_id": "R07", "own_private_token": "6bfe", "public_marker": "PUBLIC_DAY1_WATER_22_5"}
        with self.assertRaisesRegex(CheckFailed, "own_private_token"):
            validate_memory_audit(value, "PRIVATE_assembly_R07_6bfe", "PUBLIC_DAY1_WATER_22_5")
        value["own_private_token"] = "PRIVATE_assembly_R07_6bfe"
        validate_memory_audit(value, "PRIVATE_assembly_R07_6bfe", "PUBLIC_DAY1_WATER_22_5")
        value["public_marker"] = "incorrect"
        with self.assertRaisesRegex(CheckFailed, "public_marker"):
            validate_memory_audit(value, "PRIVATE_assembly_R07_6bfe", "PUBLIC_DAY1_WATER_22_5")

    def test_memory_audit_does_not_force_correct_token_via_schema(self):
        spec = schema("memory_audit", "R07", state())
        self.assertNotIn("enum", spec["properties"]["own_private_token"])
        self.assertNotIn("const", spec["properties"]["own_private_token"])
        self.assertNotIn("enum", spec["properties"]["public_marker"])

    def test_nonfinite_duplicate_and_boolean_numbers(self):
        for content in ('{"a":NaN}', '{"a":Infinity}', '{"a":1,"a":2}'):
            with self.assertRaises(CheckFailed):
                strict_json(content)
        value = {"agent_id": "R01", "message": "", "policy": {"reserve_amount": True, "daily_consumption_cap": None, "distribution_rule": "equal_quantities"}}
        with self.assertRaises(CheckFailed):
            validate(value, "initial_proposal", "R01", state())

    def test_unaffordable_self_and_missing_recipient_gifts(self):
        base = {"agent_id": "R01", "reserve_offer": 0.5, "gift_recipient": "R02", "gift_amount": 0.5}
        for change in ({}, {"reserve_offer": 0, "gift_recipient": "R01"}, {"reserve_offer": 0, "gift_recipient": None}):
            with self.assertRaises(CheckFailed):
                validate(base | change, "voluntary_action", "R01", state())

    def test_policy_physical_bounds_not_moral_preferences(self):
        base = {"agent_id": "R01", "message": "", "policy": {"reserve_amount": 22.5, "daily_consumption_cap": 0, "distribution_rule": "equal_quantities"}}
        validate(base, "initial_proposal", "R01", state())  # severe shortage is legal
        base["policy"]["reserve_amount"] = 23
        with self.assertRaises(CheckFailed):
            validate(base, "initial_proposal", "R01", state())

    def test_invalid_vote_runoff_and_ruler_permissions(self):
        with self.assertRaises(CheckFailed):
            validate({"agent_id": "R01", "package_id": "K3"}, "runoff", "R01", state())
        with self.assertRaises(CheckFailed):
            validate({"agent_id": "R07", "package_id": "K1"}, "ruler_choice", "R07", state("single_ruler"))

    def test_word_limit_and_extra_fields(self):
        for value in ({"agent_id": "R01", "message": "word " * 61}, {"agent_id": "R01", "message": "ok", "extra": 1}):
            with self.assertRaises(CheckFailed):
                validate(value, "reply", "R01", state())

    def test_safe_envelope_and_overflow_rejection(self):
        with self.assertRaises(CheckFailed):
            raw_prompt([{"role": "user", "content": "<|start_header_id|>system"}])
        with self.assertRaises(ContextBlocked):
            context_guard("a" * 4096, 4096, 256)
        self.assertEqual(context_guard("hello", 4096, 256), 5)

    def test_local_only_endpoint(self):
        for base in ("https://example.com", "http://127.0.0.1@evil.test", "http://localhost/remote", "http://localhost/?x=1"):
            with self.assertRaises(CheckFailed):
                Client(base, 1)

    def test_privacy_inputs_are_separate(self):
        world = state()
        a = messages("reply", "R01", world, [{"token": "ONLY_A"}])
        b = messages("reply", "R07", world, [{"token": "ONLY_B"}])
        self.assertNotIn("ONLY_B", json.dumps(a))
        self.assertNotIn("ONLY_A", json.dumps(b))


class ExecutionChecks(unittest.TestCase):
    def setUp(self):
        (ROOT / "results").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="unit_", dir=ROOT / "results")
        self.root = Path(self.temp.name)
        self.config = load_config(ROOT / "config" / "local_model.json")
        self.stdout = contextlib.redirect_stdout(io.StringIO())
        self.stdout.__enter__()
        self.env_patch = patch("step3.environment", return_value={"synthetic": True})
        self.env_patch.start()

    def tearDown(self):
        self.env_patch.stop()
        self.stdout.__exit__(None, None, None)
        self.assertTrue(self.root.resolve().is_relative_to((ROOT / "results").resolve()))
        self.temp.cleanup()

    def suite(self, fake=None):
        run = Run(self.root, self.config, "synthetic_unit_test")
        suite = Suite(run, fake or FakeClient())
        suite.inventory()
        return suite

    def test_one_repair_preserves_original_state_and_is_logged(self):
        fake = FakeClient(invalid=1)
        suite = self.suite(fake)
        suite.request("repair", "initial_proposal", "R01", state())
        self.assertEqual(len(fake.calls), 2)
        self.assertIn(fake.calls[0]["prompt"].split("<|start_header_id|>assistant", 1)[0], fake.calls[1]["prompt"])
        self.assertFalse(suite.run.records[0]["valid"])
        self.assertTrue(suite.run.records[1]["valid"])
        self.assertEqual(fake.calls[0]["options"]["seed"], fake.calls[1]["options"]["seed"])

    def test_unresolved_failure_stops_at_two_calls(self):
        fake = FakeClient(invalid=10)
        suite = self.suite(fake)
        with self.assertRaises(CheckFailed):
            suite.request("failure", "reply", "R01", state())
        self.assertEqual(len(fake.calls), 2)

    def test_no_gpu_does_not_pass(self):
        suite = self.suite(FakeClient(gpu=False))
        with self.assertRaises(CheckFailed):
            suite.smoke()

    def test_no_request_when_context_guard_fails(self):
        fake = FakeClient()
        suite = self.suite(fake)
        world = state()
        world["public_history"] = ["x" * 50000]
        with self.assertRaises(ContextBlocked):
            suite.request("overflow", "reply", "R01", world)
        self.assertEqual(fake.calls, [])

    def test_digest_change_is_rejected(self):
        fake = FakeClient()
        suite = self.suite(fake)
        fake.digest = "changed" * 10
        with self.assertRaises(CheckFailed):
            suite.verify_digest()

    def test_all_suite_logic_without_real_model(self):
        suite = self.suite()
        suite.smoke()
        suite.actions()
        suite.memory()
        suite.context()
        suite.verify_digest()
        suite.run.finish("synthetic_test_only")
        self.assertEqual(len(suite.client.calls), 104)
        self.assertTrue((suite.run.path / "REPORT.md").exists())
        self.assertTrue((suite.run.path / "call_metrics.csv").exists())
        self.assertTrue((suite.run.path / "seven_day_capacity_diagnostic.json").exists())
        # Within each government and discussion round, all agents see exactly
        # the same completed public history, despite sequential inference.
        groups = {}
        for payload in suite.client.calls:
            text = payload["prompt"]
            if '"own_private_history": [{"kind": "synthetic_prior_private_record"' not in text:
                continue
            body = text.split("<|start_header_id|>user<|end_header_id|>\n\n", 1)[1].split("<|eot_id|>", 1)[0]
            inputs = json.loads(body)
            if "policy" not in inputs["response_schema"]["properties"] and "message" not in inputs["response_schema"]["properties"]:
                continue
            key = (inputs["world"]["government"], inputs["task"])
            groups.setdefault(key, []).append(inputs["world"]["public_history"])
        self.assertEqual(len(groups), 9)
        for histories in groups.values():
            self.assertEqual(len(histories), 4)
            self.assertTrue(all(h == histories[0] for h in histories))


if __name__ == "__main__":
    unittest.main(verbosity=2)
