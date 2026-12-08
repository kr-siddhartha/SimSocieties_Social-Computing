"""Offline regressions for the two observed failures and evidence preservation."""
import copy
import hashlib
import json
import re
import unittest
from unittest.mock import patch

import finish_step3
from finish_step3 import COMPATIBILITY, code_fingerprint, evidence_current, update_index
from fixtures import state
from protocol import CheckFailed, messages, schema, validate
from response_limits import MESSAGE_PATTERN, PROFILE, TARGET_MODELS, prepare_response, validate_response_format
from runtime import file_hash, write_json
import test_finish_step3 as test_support


class RetryChecks(unittest.TestCase):
    setUp = test_support.FinishChecks.setUp
    tearDown = test_support.FinishChecks.tearDown
    suite = test_support.FinishChecks.suite

    def test_exact_word_boundaries_and_ordinary_punctuation(self):
        for count in (0, 1, 45, 59, 60):
            message = " ".join(["Residents'" if i % 2 else "water-sharing," for i in range(count)])
            self.assertIsNotNone(re.fullmatch(MESSAGE_PATTERN, message))
            validate({"agent_id": "R01", "message": message}, "reply", "R01", state())
        self.assertIsNone(re.fullmatch(MESSAGE_PATTERN, " ".join(["word"] * 61)))

    def test_all_unicode_whitespace_and_json_escapes_cannot_hide_extra_words(self):
        whitespace = [chr(n) for n in range(0x110000) if chr(n).isspace()]
        for separator in whitespace:
            message = separator.join(["word"] * 61)
            self.assertEqual(len(message.split()), 61)
            self.assertIsNone(re.fullmatch(MESSAGE_PATTERN, message), repr(separator))
        for message in ('a "quotation"', "a\\path", "two  spaces", " newline\n", "trailing "):
            self.assertIsNone(re.fullmatch(MESSAGE_PATTERN, message))
        self.assertIsNotNone(re.fullmatch(MESSAGE_PATTERN, "Water-sharing helps residents’ needs."))

    def test_actual_recorded_failures_remain_failures(self):
        path = finish_step3.ROOT / "tests/fixtures/recorded_overlong_messages.json"
        records = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual([r["word_count"] for r in records], [71, 70, 76, 76])
        for record in records:
            self.assertEqual(len(record["message"].split()), record["word_count"])
            self.assertIsNone(re.fullmatch(MESSAGE_PATTERN, record["message"]))
            with self.assertRaisesRegex(CheckFailed, "maximum is 60"):
                validate({"agent_id": "R01", "message": record["message"]}, "reply", "R01", state())

    def test_adapter_changes_only_target_message_format(self):
        world = state()
        world["public_history"] = [{"message": "Keep this complete original history."}]
        original = messages("initial_proposal", "R01", world)
        original_spec = schema("initial_proposal", "R01", world)
        saved = copy.deepcopy((original, original_spec))
        for model in self.models:
            prepared, spec = prepare_response(model["id"], original, original_spec)
            if model["id"] in TARGET_MODELS:
                self.assertEqual(spec["properties"]["message"]["pattern"], MESSAGE_PATTERN)
                self.assertEqual(spec["properties"]["policy"], original_spec["properties"]["policy"])
                task = json.loads(prepared[1]["content"])
                self.assertEqual(task["world"], world)
                self.assertEqual(task["response_schema"], spec)
                self.assertEqual(task["identity"]["id"], "R01")
            else:
                self.assertIs(prepared, original)
                self.assertIs(spec, original_spec)
            audit_items, audit_spec = prepare_response(model["id"], original, schema("memory_audit", "R01", world))
            self.assertIs(audit_items, original)
            self.assertNotIn("message", audit_spec["properties"])
        self.assertEqual((original, original_spec), saved)

    def test_runtime_ignoring_pattern_cannot_pass_or_get_extra_repairs(self):
        suite, client = self.suite(1)
        suite.verify_no_truncation()
        original_call = client.call
        def ignore_pattern(endpoint, payload=None):
            response = original_call(endpoint, payload)
            if endpoint == "/api/chat":
                value = json.loads(response["message"]["content"])
                value["message"] = " ".join(["word"] * 61)
                response["message"]["content"] = json.dumps(value)
            return response
        client.call = ignore_pattern
        with self.assertRaisesRegex(CheckFailed, "one permitted repair.*maximum is 60"):
            suite.request("overlong_regression", "reply", "R01", state())
        self.assertEqual([r["attempt"] for r in suite.run.records], [0, 1])
        self.assertFalse(any(r["valid"] for r in suite.run.records))
        for endpoint, body in client.calls[-2:]:
            self.assertEqual(body["format"]["properties"]["message"]["pattern"], MESSAGE_PATTERN)
            self.assertEqual(body["options"]["num_predict"], self.settings["num_predict"])

    def test_repaired_message_preserves_initial_response_without_clipping(self):
        suite, client = self.suite(4)
        suite.verify_no_truncation()
        original_call = client.call
        generated = []
        def one_length_error(endpoint, payload=None):
            response = original_call(endpoint, payload)
            if endpoint == "/api/chat":
                value = json.loads(response["message"]["content"])
                if not generated:
                    value["message"] = " ".join(["word"] * 76)
                generated.append(copy.deepcopy(value))
                response["message"]["content"] = json.dumps(value)
            return response
        client.call = one_length_error
        value = suite.request("length_repair", "initial_proposal", "R01", state())
        self.assertEqual(value, generated[1])
        self.assertEqual(value["policy"], generated[0]["policy"])
        first = next(suite.run.path.glob("calls/*/response.txt"))
        self.assertEqual(len(json.loads(first.read_text())["message"].split()), 76)
        self.assertEqual([r["valid"] for r in suite.run.records], [False, True])
        self.assertEqual(suite.run.metadata["message_format_profile"], PROFILE)
        validate_response_format(value, client.calls[-1][1]["format"])

    def test_four_unaffected_full_api_transcripts_match_original_runner(self):
        golden = json.loads((finish_step3.ROOT / "tests/fixtures/unchanged_interface_transcripts.json").read_text())
        for i, model in enumerate(self.models):
            if model["id"] in TARGET_MODELS:
                continue
            suite, client = self.suite(i)
            suite.verify_no_truncation()
            for stage in ("smoke", "actions", "memory"):
                getattr(suite, stage)()
            suite.strong_history()
            encoded = json.dumps(client.calls, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
            saved = golden["request_transcripts"][model["id"]]
            self.assertEqual(len(client.calls), saved["requests"])
            self.assertEqual(hashlib.sha256(encoded).hexdigest(), saved["sha256"], model["id"])

    def prior_pass(self, model_id):
        result = {"status": "technical_ready", "code_fingerprint": "old-audited-fingerprint",
                  "digest": "same-immutable-model-digest", "result_file": f"results/{model_id}/old/STEP3_RESULT.json"}
        write_json(self.root / result["result_file"], result)
        accepted = {**{key: result[key] for key in ("result_file", "code_fingerprint", "digest")},
                    "result_sha256": file_hash(self.root / result["result_file"])}
        return result, accepted

    def test_receipt_cannot_accept_failed_targets_modified_evidence_or_new_settings(self):
        model_id = "llama31_8b"
        result, accepted = self.prior_pass(model_id)
        receipt = {"current_code_fingerprint": code_fingerprint(self.root),
                   "unchanged_model_evidence": {model_id: accepted}}
        write_json(self.root / COMPATIBILITY, receipt)
        self.assertTrue(evidence_current(self.root, model_id, result))
        self.assertFalse(evidence_current(self.root, model_id, {**result, "status": "failed"}))
        self.assertFalse(evidence_current(self.root, "qwen35_9b", result))
        self.assertFalse(evidence_current(self.root, "phi4_mini", result))
        report = self.root / result["result_file"]
        original = report.read_bytes()
        report.write_bytes(original + b" ")
        self.assertFalse(evidence_current(self.root, model_id, result))
        report.write_bytes(original)
        self.assertTrue(evidence_current(self.root, model_id, result))
        write_json(self.root / "config/finish_settings.json", {**self.settings, "temperature": 0.6})
        self.assertFalse(evidence_current(self.root, model_id, result))

    def test_global_completion_requires_four_audited_passes_and_two_new_passes(self):
        fingerprint = code_fingerprint(self.root)
        receipt = {"current_code_fingerprint": fingerprint, "unchanged_model_evidence": {}}
        for model in self.models:
            if model["id"] in TARGET_MODELS:
                continue
            result, accepted = self.prior_pass(model["id"])
            receipt["unchanged_model_evidence"][model["id"]] = accepted
            write_json(self.root / COMPATIBILITY, receipt)
            index = update_index(self.root, self.models, model["id"], result)
            self.assertFalse(index["step3_complete_for_selected_six"])
        for i, mid in enumerate(sorted(TARGET_MODELS)):
            result = {"status": "technical_ready", "code_fingerprint": fingerprint}
            index = update_index(self.root, self.models, mid, result)
            self.assertEqual(index["step3_complete_for_selected_six"], i == 1)

    def test_retry_command_selects_only_qwen_and_phi_without_downloads(self):
        with patch.object(finish_step3, "ROOT", self.root), patch.object(finish_step3, "show_status"), \
                patch.object(finish_step3, "run_model", return_value=True) as run_model:
            self.assertEqual(finish_step3.main(["retry-qwen-phi"]), 0)
        self.assertEqual([call.args[3]["id"] for call in run_model.call_args_list], ["qwen35_9b", "phi4_mini"])
        self.assertTrue(all(call.kwargs["download"] is False for call in run_model.call_args_list))

    def test_phi_full_run_requires_every_suite_and_records_format_revision(self):
        model = next(m for m in self.models if m["id"] == "phi4_mini")
        client = test_support.FakeRuntime(model)
        self.assertTrue(finish_step3.run_model(self.root, self.settings, self.models, model, client=client))
        index = json.loads((self.root / finish_step3.INDEX).read_text())
        result = index["models"][model["id"]]
        self.assertEqual(set(result["completed_suites"]), {"smoke", "actions", "memory", "strong_history"})
        self.assertEqual(result["message_format_profile"], PROFILE)
        self.assertFalse(index["step3_complete_for_selected_six"])
        folder = (self.root / result["result_file"]).parent
        summary = json.loads((folder / "summary.json").read_text())
        self.assertEqual(summary["valid_attempts"], 107)


if __name__ == "__main__":
    unittest.main()
