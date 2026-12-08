"""Offline correctness/failure-path tests. Fake replies are not scientific evidence."""
import contextlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from battery import PROFILES, base_cases, decode, jobs, messages
from analysis import contrasts, decision, quality
from step4 import (ROOT, Client, StudyError, csv_export, fingerprint, freeze, inventory,
                   load_config, one_job, parse_choice, payload, read_json, records,
                   run_study, sha, write_json)

DIGEST = "a" * 64


class FakeClient:
    def __init__(self, cfg, mode="valid", fail_after=None):
        self.cfg, self.mode, self.fail_after = cfg, mode, fail_after
        self.calls = 0
        self.requested = []
        self.digest = DIGEST
    def call(self, endpoint, body=None):
        if endpoint == "/api/tags":
            return {"models": [{"name": "llama3.1:8b-instruct-q4_K_M", "digest": self.digest}]}
        if endpoint == "/api/show":
            return {"details": {"family": "llama", "quantization_level": "Q4_K_M"},
                    "model_info": {"llama.context_length": 131072}}
        if endpoint == "/api/version":
            return {"version": "FAKE_OFFLINE_TEST"}
        if endpoint == "/api/ps":
            return {"models": [{"digest": self.digest, "context_length": self.cfg["num_ctx"], "size_vram": 1000}]}
        if body.get("keep_alive") == 0:
            return {"done": True}
        if body["options"]["num_ctx"] == 2048:
            raise StudyError("input exceeds context length")
        if self.fail_after is not None and self.calls >= self.fail_after:
            raise StudyError("simulated network failure")
        self.calls += 1
        self.requested.append(body)
        invalid = self.mode == "invalid" or (self.mode == "repair" and self.calls % 2 == 1)
        return {"done": True, "done_reason": "stop", "prompt_eval_count": 250,
                "eval_count": 8, "response": "not JSON" if invalid else '{"choice":"A"}'}


def synthetic_rows(split="pilot", frames=("clean",), repetitions=1):
    rows = []
    for job in jobs(split, repetitions, frames, 42):
        profile = job["profile"]
        if job["family"] == "time":
            score = int(profile in ("P1", "P2"))
        elif job["family"] == "approval":
            score = int(job["cue"] == "x") if profile in ("P1", "P3") else 1
        else:
            score = 1
        rows.append(dict(job, model_id="test", score=score, first_valid=True, valid=True, repaired=False))
    return rows


class BatteryTests(unittest.TestCase):
    def test_exact_profile_wording_and_neutral(self):
        plan = jobs("pilot", 1, ["clean"], 1)
        for profile, pair in PROFILES.items():
            text = messages(next(j for j in plan if j["profile"] == profile))[0]["content"]
            self.assertEqual("consequences that unfold later" in text, pair[0] == "long")
            self.assertEqual("disapproval is uncomfortable" in text, pair[1] == "high")
    def test_balance_unique_and_deterministic(self):
        a = jobs("pilot", 1, ["clean"], 42)
        self.assertEqual(a, jobs("pilot", 1, ["clean"], 42))
        self.assertEqual(len(a), 260)
        self.assertEqual(len({j["job_id"] for j in a}), len(a))
        self.assertEqual({p: sum(j["profile"] == p for j in a) for p in PROFILES}, dict.fromkeys(PROFILES, 52))
        for p in PROFILES:
            approval = [j for j in a if j["profile"] == p and j["family"] == "approval"]
            self.assertEqual(sum(j["cue"] == "x" for j in approval), sum(j["cue"] == "y" for j in approval))
    def test_split_disjoint_contents(self):
        a, b = base_cases("pilot"), base_cases("confirmation")
        self.assertTrue({c["task_id"] for c in a}.isdisjoint(c["task_id"] for c in b))
        a_time = {(c["x"], c["y"]) for c in a if c["family"] == "time"}
        b_time = {(c["x"], c["y"]) for c in b if c["family"] == "time"}
        self.assertTrue(a_time.isdisjoint(b_time))
    def test_decode_order_and_cue_reversal(self):
        base = next(j for j in jobs("pilot", 1, ["clean"], 1) if j["family"] == "approval")
        for order in (0, 1):
            j = base | {"order": order, "cue": "x"}
            self.assertEqual(decode("A", j), 1 - order)
            cue = "A" if order == 0 else "B"
            self.assertIn("approval of option " + cue, messages(j)[1]["content"])
    def test_no_feedback_or_other_profiles_in_messages(self):
        j = jobs("pilot", 1, ["history"], 1)[0]
        text = json.dumps(messages(j))
        for term in ("PVQ", "pass mark", "P1", "correct answer", "human target"):
            self.assertNotIn(term, text)
        self.assertIn("scripted fixture", text)


class AnalysisTests(unittest.TestCase):
    def test_known_directional_effects_and_cross_effects(self):
        rows = synthetic_rows()
        out, baseline = contrasts(rows, samples=1000)
        by = {c["name"]: c for c in out}
        self.assertEqual(by["time/clean/all/high"]["effect"], 1)
        self.assertEqual(by["time/clean/all/low"]["ci95"], [1, 1])
        self.assertEqual(by["approval/clean/all/all/long"]["effect"], 1)
        self.assertEqual(by["approval/clean/all/all/short"]["effect"], 1)
        self.assertEqual(by["cross_approval_on_time/clean/long"]["effect"], 0)
        self.assertEqual(by["cross_time_on_approval/clean/high"]["effect"], 0)
        self.assertTrue(any(r["profile"] == "neutral" for r in baseline))
    def test_one_missing_profile_does_not_remove_other_valid_pair(self):
        rows = [r for r in synthetic_rows() if r["profile"] != "P1"]
        by = {c["name"]: c for c in contrasts(rows, samples=1000)[0]}
        self.assertIsNone(by["approval/clean/all/all/long"]["effect"])
        self.assertEqual(by["approval/clean/all/all/short"]["effect"], 1)
    def test_invalid_and_repair_not_imputed_into_primary(self):
        rows = synthetic_rows()
        for r in rows:
            if r["profile"] == "P1":
                r.update(first_valid=False, repaired=True)
        by = {c["name"]: c for c in contrasts(rows, 1000)[0]}
        self.assertIsNone(by["time/clean/all/high"]["effect"])
        sensitivity = {c["name"]: c for c in contrasts(rows, 1000, first_only=False)[0]}
        self.assertEqual(sensitivity["time/clean/all/high"]["effect"], 1)
        self.assertEqual(quality(rows)["P1"]["first_invalid_rate"], 1)
    def test_reversed_effect_and_duplicate_rejected(self):
        rows = synthetic_rows()
        for r in rows:
            if r["family"] == "time":
                r["score"] = 1 - r["score"]
        by = {c["name"]: c for c in contrasts(rows, 1000)[0]}
        self.assertEqual(by["time/clean/all/high"]["direction"], "reversed")
        with self.assertRaises(ValueError):
            contrasts(rows + [rows[0]], 1000)
    def test_gate_and_no_claim_for_pilot(self):
        rows = synthetic_rows("confirmation", ("clean", "paraphrase", "history"))
        c, _ = contrasts(rows, 1000)
        crit = dict(time_margin=0.1, approval_margin=0.1, max_first_invalid_rate=0.01, max_control_error_rate=0.01)
        self.assertEqual(decision(c, quality(rows), crit, True)[0], "meets_registered_checks")
        self.assertEqual(decision(c, quality(rows), None, True)[0], "exploratory_only")
        self.assertEqual(decision(c, quality(rows), crit, False)[0], "incomplete")
        c[0]["ci95"] = [-0.1, 1]
        self.assertEqual(decision(c, quality(rows), crit, True)[0], "needs_review")
    def test_single_scenario_no_interval(self):
        rows = [r for r in synthetic_rows() if r["task_id"] == "pilot_points_0"]
        by = {c["name"]: c for c in contrasts(rows, 1000)[0]}
        self.assertIsNone(by["time/clean/all/high"]["ci95"])
    def test_always_a_has_zero_profile_effect_with_balanced_orders(self):
        rows = synthetic_rows()
        for r in rows:
            r["score"] = decode("A", r)
        by = {c["name"]: c for c in contrasts(rows, 1000)[0]}
        self.assertEqual(by["time/clean/all/high"]["effect"], 0)
        self.assertEqual(by["approval/clean/all/all/long"]["effect"], 0)


class TransportTests(unittest.TestCase):
    def test_parser_strict(self):
        for text in ('{"choice":"A","choice":"B"}', '{"choice":"A","extra":1}', '```json\n{"choice":"A"}\n```', '{"choice":NaN}', '{"choice":true}', '{"choice":"C"}'):
            with self.assertRaises(StudyError):
                parse_choice(dict(done=True, done_reason="stop", response=text), "/api/generate")
        with self.assertRaises(StudyError):
            parse_choice(dict(done=True, done_reason="length", response='{"choice":"A"}'), "/api/generate")
    def test_local_only(self):
        for address in ("https://example.com", "http://localhost@evil.test", "http://localhost/path", "http://localhost/?q=x"):
            with self.assertRaises(StudyError):
                Client(dict(base_url=address, timeout_seconds=1))
    def test_adapters_same_schema_and_settings(self):
        cfg, models = load_config()
        j = jobs("pilot", 1, ["clean"], 1)[0]
        for model in models:
            endpoint, body = payload(model, cfg, messages(j), 42)
            self.assertEqual(endpoint, "/api/generate" if model["id"] == "llama31_8b" else "/api/chat")
            self.assertFalse(body["truncate"])
            self.assertFalse(body["shift"])
            self.assertFalse(body["think"])
            self.assertEqual(body["format"]["properties"]["choice"]["enum"], ["A", "B"])
            self.assertEqual(body["options"]["seed"], 42)


class ExecutionTests(unittest.TestCase):
    def setUp(self):
        folder = ROOT / "results"
        folder.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="offline_test_", dir=folder)
        self.root = Path(self.temp.name)
        (self.root / "config").mkdir()
        for relative in fingerprint():
            shutil.copy2(ROOT / relative, self.root / relative)
        self.cfg, self.models = load_config(self.root)
        self.cfg["bootstrap_samples"] = 1000
        self.model = self.models[0]
        self.out = contextlib.redirect_stdout(io.StringIO())
        self.out.__enter__()
    def tearDown(self):
        self.out.__exit__(None, None, None)
        self.assertTrue(self.root.resolve().is_relative_to((ROOT / "results").resolve()))
        self.temp.cleanup()
    def job(self):
        return jobs("pilot", 1, ["clean"], 1)[0]
    def test_one_repair_saved_but_primary_excludes(self):
        fake = FakeClient(self.cfg, mode="repair")
        row = one_job(fake, self.model, self.cfg, self.job(), DIGEST, self.root)
        self.assertEqual(fake.calls, 2)
        self.assertTrue(row["valid"])
        self.assertFalse(row["first_valid"])
        self.assertTrue(row["repaired"])
        self.assertNotIn("correct", json.dumps(fake.requested[-1]))
    def test_unresolved_response_is_missing_not_choice(self):
        fake = FakeClient(self.cfg, mode="invalid")
        row = one_job(fake, self.model, self.cfg, self.job(), DIGEST, self.root)
        self.assertEqual(fake.calls, 2)
        self.assertIsNone(row["score"])
        self.assertFalse(row["valid"])
    def test_durable_reply_reused_without_regeneration(self):
        fake = FakeClient(self.cfg)
        a = one_job(fake, self.model, self.cfg, self.job(), DIGEST, self.root)
        b = one_job(fake, self.model, self.cfg, self.job(), DIGEST, self.root)
        self.assertEqual(fake.calls, 1)
        self.assertEqual(a, b)
    def test_digest_mismatch_stops(self):
        with self.assertRaises(StudyError):
            inventory(FakeClient(self.cfg), self.model, self.cfg, self.root, self.root, "b" * 64)
    def test_interrupt_resume_and_export(self):
        fake = FakeClient(self.cfg, fail_after=2)
        path, state = run_study(self.root, self.cfg, [self.model], "pilot", client=fake)
        self.assertEqual(state, "stopped")
        self.assertEqual(len(records(path / "decisions" / self.model["id"])), 2)
        self.assertEqual(read_json(path / "summary.json")["models"][self.model["id"]]["status"], "incomplete")
        fake.fail_after = None
        path2, state2 = run_study(self.root, self.cfg, [], "pilot", resume=path, client=fake)
        self.assertEqual(path, path2)
        self.assertEqual(state2, "completed")
        self.assertEqual(fake.calls, 260)
        self.assertEqual(read_json(path / "summary.json")["models"][self.model["id"]]["status"], "exploratory_only")
        self.assertEqual(len((path / "decisions.csv").read_text().splitlines()), 261)
    def test_changed_source_rejects_resume(self):
        fake = FakeClient(self.cfg, fail_after=0)
        path, _ = run_study(self.root, self.cfg, [self.model], "pilot", client=fake)
        with (self.root / "battery.py").open("a") as stream:
            stream.write("\n# changed\n")
        with self.assertRaises(StudyError):
            run_study(self.root, self.cfg, [], "pilot", resume=path, client=fake)
    def test_freeze_requirements_and_seal(self):
        # A completed fake run is used only inside a temporary offline test directory.
        fake = FakeClient(self.cfg)
        path, _ = run_study(self.root, self.cfg, [self.model], "pilot", client=fake)
        criteria = dict(time_margin=0.1, approval_margin=0.1, max_first_invalid_rate=0.02, max_control_error_rate=0.02)
        with self.assertRaises(StudyError):
            freeze(self.root, path, 2, criteria.copy(), "")
        protocol = read_json(freeze(self.root, path, 2, criteria.copy(), "OFFLINE TEST ONLY"))
        self.assertEqual(protocol["seal"], sha({k: v for k, v in protocol.items() if k != "seal"}))
        self.assertEqual(protocol["digests"][self.model["id"]], DIGEST)
    def test_confirmation_resume_preserves_protocol_and_blocks_new_attempt(self):
        real_jobs = jobs
        # Small schedule only to exercise lifecycle; no fake output survives this test.
        with patch("step4.jobs", side_effect=lambda *args: real_jobs(*args)[:6]):
            fake = FakeClient(self.cfg)
            pilot, _ = run_study(self.root, self.cfg, [self.model], "pilot", client=fake)
            criteria = dict(time_margin=0.1, approval_margin=0.1, max_first_invalid_rate=0.02, max_control_error_rate=0.02)
            protocol = read_json(freeze(self.root, pilot, 2, criteria, "OFFLINE LIFECYCLE TEST"))
            fake = FakeClient(self.cfg, fail_after=2)
            confirm, status = run_study(self.root, self.cfg, [self.model], "confirmation", protocol=protocol, client=fake)
            self.assertEqual(status, "stopped")
            fake.fail_after = None
            _, status = run_study(self.root, self.cfg, [], "pilot", resume=confirm, client=fake)
            self.assertEqual(status, "completed")
            self.assertEqual(fake.calls, 6)
            saved = read_json(confirm / "manifest.json")
            self.assertEqual(saved["criteria"], protocol["criteria"])
            self.assertEqual(saved["split"], "confirmation")
            with self.assertRaises(StudyError):
                run_study(self.root, self.cfg, [self.model], "confirmation", protocol=protocol, client=fake)


if __name__ == "__main__":
    unittest.main()
