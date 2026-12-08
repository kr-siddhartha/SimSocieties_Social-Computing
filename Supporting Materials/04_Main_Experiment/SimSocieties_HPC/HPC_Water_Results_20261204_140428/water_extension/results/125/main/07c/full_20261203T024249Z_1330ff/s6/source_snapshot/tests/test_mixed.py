import csv
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from engine import EventRandom, InvalidAction, offices, population, read_json, validate_action
from instrument import ANCHORS, extract_items
from measurement import PRIMARY, resident_context, score, scoring_key, validate_ratings
from mixed import main
from prompts import stage_fields
from provider import ModelPool, read_call
from world import BASE, load_config, read_lines


class MixedTests(unittest.TestCase):
    def test_roster_and_council_balance(self):
        config = load_config()
        for seed in (0, 1, 20261113):
            rng = EventRandom(seed, "test")
            people = population(config, rng)
            self.assertEqual(people, population(config, rng))
            self.assertEqual(len({(p["model_id"], p["profile"]) for p in people}), 16)
            self.assertEqual(Counter(p["need"] for p in people), {0.75: 4, 1: 8, 1.25: 4})
            council = offices(people, rng)["council_ids"]
            for key in ("model_id", "profile"):
                self.assertEqual(sorted(Counter(p[key] for p in people if p["id"] in council).values()),
                                 [2, 2, 2, 2])
                for group in {p[key] for p in people}:
                    self.assertEqual(sorted(p["need"] for p in people if p[key] == group), [0.75, 1, 1, 1.25])

    def test_known_score_and_strict_validation(self):
        key = scoring_key(BASE / "scoring_key.json")
        ratings = {str(i): 3 for i in range(1, 58)}
        for row in key:
            if row["id"] == PRIMARY["B"]:
                ratings.update({str(i): 6 for i in row["items"]})
        mean, scores, vector = score(ratings, key)
        self.assertAlmostEqual(mean, 3 + 9 / 57)
        self.assertAlmostEqual(sum(scores.values()), 0)
        self.assertEqual(list(PRIMARY), ["F", "B", "A", "S", "P"])
        self.assertAlmostEqual(vector[1], 6 - mean)
        with self.assertRaises(ValueError):
            validate_ratings({"1": True}, ["1"])
        raw = "\n".join(f"{i}. Synthetic test portrait {i}." for i in range(1, 58))
        self.assertEqual(len(extract_items("PVQ-RR Male (10/2013)\n" + raw)), 57)
        self.assertEqual(len(ANCHORS), 6)

    def test_public_message_schema_and_engine_reject_overlong_text(self):
        message = " ".join(["water"] * 60)
        for stage in ("initial_proposal", "reply", "final_proposal"):
            with self.subTest(stage=stage):
                pattern = stage_fields(stage, "R12", {})["message"]["pattern"]
                self.assertRegex(message, pattern)
                self.assertRegex("", pattern)
                self.assertNotRegex(message + " today", pattern)
                self.assertNotRegex('Embedded "quotes"', pattern)
        self.assertNotIn("message", stage_fields("vote", "R12", {"candidates": [{"id": "PK01"}]}))
        validate_action({"agent_id": "R12", "message": message}, "reply", "R12", {})
        with self.assertRaisesRegex(InvalidAction, "at most 60"):
            validate_action({"agent_id": "R12", "message": message + " today"}, "reply", "R12", {})

    def test_distinct_deepseek_transport(self):
        pool = ModelPool(load_config()["mix"], fixture=True)
        messages = [{"role": "user", "content": "Test"}]
        seed = EventRandom(1).key("test")
        self.assertEqual(pool.request("gemma4_e4b", messages, "json", seed)[0], "/api/chat")
        endpoint, request = pool.request("deepseek8", messages, "json", seed)
        self.assertEqual(endpoint, "/api/generate")
        self.assertTrue(request["raw"])
        self.assertIn("</think>", request["prompt"])
        self.assertNotIn("messages", request)

    def test_full_fixture_exports_and_resumes_without_new_calls(self):
        with TemporaryDirectory(prefix="mixed_test_") as temp, redirect_stdout(StringIO()):
            base = Path(temp)
            self.assertEqual(main(["--results", temp, "run", "--fixture", "--government", "council"]), 0)
            root = next(base.iterdir())
            s6, s7 = root / "s6", root / "s7"
            verification = read_json(s6 / "VERIFICATION.json")
            self.assertEqual(verification["days"], 7)
            self.assertEqual(len(verification["checkpoint_sha256"]), 6)
            self.assertEqual(len(verification["model_calls"]), 4)
            self.assertLessEqual(abs(verification["accounting_error"]), 1e-8)
            self.assertEqual(read_json(root / "PIPELINE_STATUS.json")["status"], "fixture_complete")
            rows = read_json(s7 / "reports/full/value_vectors.json")["rows"]
            self.assertEqual(len(rows), 96)
            self.assertEqual(set(Counter((row["model_id"], row["checkpoint"]) for row in rows).values()), {4})
            with (s7 / "reports/full/raw_answers.csv").open(encoding="utf-8", newline="") as file:
                self.assertEqual(len(list(csv.DictReader(file))), 5472)
            calls = sorted((s7 / "calls").glob("*.json.gz"))
            self.assertEqual(len(calls), 312)
            roster = {p["id"]: p["model_id"] for p in read_json(s6 / "SUMMARY.json")["population"]}
            for call in calls:
                row = read_call(call)
                self.assertEqual(row["model_id"], roster[row["resident"]])
            archived_models = set()
            for row in read_lines(s6 / "model_calls_ANALYST.jsonl"):
                self.assertEqual(row["model_id"], roster[row["resident"]])
                if row["stage"] == "final_proposal" and row["model_id"] not in archived_models:
                    archived_models.add(row["model_id"])
                    request = read_call(s6 / "calls" / row["file"])["request"]
                    self.assertIn("pattern", request["format"]["properties"]["message"])
            self.assertEqual(archived_models, set(roster.values()))
            state = read_json(s6 / "checkpoints/day_7_end.json")
            who = next(iter(roster))
            another = next(p for p in roster if p != who)
            state["private_owner_records"][another].append({"action": {"agent_id": another, "secret": "secret_test_value"}})
            self.assertNotIn("secret_test_value", resident_context(state, who, load_config()))
            stamps = {p.name: p.stat().st_mtime_ns for p in calls}
            self.assertEqual(main(["resume", str(root)]), 0)
            self.assertEqual(stamps, {p.name: p.stat().st_mtime_ns for p in (s7 / "calls").glob("*.json.gz")})
