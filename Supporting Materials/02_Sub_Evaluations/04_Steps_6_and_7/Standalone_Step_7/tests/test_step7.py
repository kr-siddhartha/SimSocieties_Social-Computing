from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from step7 import BASE, FixtureClient, collect_batch, saved_attempt
from engine import EventRandom
from instrument import ANCHORS, ITEM_IDS, extract_items
from measurement import PRIMARY, assessment, item_ids, resident_context, score, scoring_key, validate_ratings


class ScoringTests(unittest.TestCase):
    def test_expected_vector_order_and_centering(self):
        key = scoring_key(BASE / "scoring_key.json")
        values = {str(i): 3 for i in ITEM_IDS}
        for row in key:
            if row["id"] == PRIMARY["B"]:
                for i in row["items"]:
                    values[str(i)] = 6
        baseline, scores, vector = score(values, key)
        self.assertAlmostEqual(baseline, 3 + 9 / 57)
        self.assertEqual(len(scores), 19)
        self.assertAlmostEqual(sum(scores.values()), 0)
        self.assertEqual(list(PRIMARY), ["F", "B", "A", "S", "P"])
        self.assertAlmostEqual(vector[1], 6 - baseline)
        self.assertAlmostEqual(vector[0], 3 - baseline)

    def test_strict_ratings(self):
        for bad in (True, 7, 0, 3.0, "3"):
            with self.assertRaises(ValueError):
                validate_ratings({"1": bad}, ["1"])
        with self.assertRaises(ValueError):
            validate_ratings({"1": 3}, ["1", "2"])

    def test_import_uses_only_sequential_published_form(self):
        body = "\n".join(f"{i}. This is synthetic\nportrait number {i}. □ □ □" for i in ITEM_IDS)
        text = "PVQ-RR Male (10/2013)\n" + body + "\nAnnotated list of 57 PVQ-RR items\n1. Ignore this."
        result = extract_items(text)
        self.assertEqual(len(result), 57)
        self.assertEqual(result["57"], "This is synthetic portrait number 57.")
        with self.assertRaises(ValueError):
            extract_items(text.replace("57. This is", "12. This is"))

    def test_pre_role_prompt_keeps_private_information_scoped(self):
        state = {"name": "pre_role", "day": 0, "government": "single_ruler",
                 "residents": [{"id": who, "profile": "P1", "need": 1} for who in ("R01", "R02")],
                 "public_reserve": 0, "inflow_schedule": [1], "public_history": [],
                 "cumulative_shortfall": {"R01": 0},
                 "private_owner_records": {"R01": [], "R02": ["PRIVATE TEST MARKER"]}}
        pop = {"profiles": {"P1": {"time_orientation": "long", "approval_sensitivity": "high"}},
               "disposition_sentences": {"long": "future", "high": "social approval"}}
        context = resident_context(state, "R01", {"population": pop})
        self.assertNotIn("PRIVATE TEST MARKER", context)
        self.assertNotIn("single_ruler", context)
        self.assertIn("roles not yet assigned", context)

    def test_one_repair_and_safe_reuse(self):
        settings = {"output_budget": 320, "context_headroom": 64, "temperature": 0.2,
                    "top_k": 40, "top_p": 0.9, "repeat_penalty": 1.0, "keep_alive": "1m"}
        pin = {"tag": "fixture", "digest": "a" * 64}
        ctx = 65536
        instrument = {"anchors": ANCHORS, "items": {str(i): f"Test portrait {i}." for i in ITEM_IDS}}

        class FailOnce(FixtureClient):
            calls = 0

            def call(self, endpoint, body=None):
                result = super().call(endpoint, body)
                if endpoint == "/api/chat":
                    self.calls += 1
                    if self.calls == 1:
                        result["message"]["content"] = '{"1":1,"1":2}'
                return result

        client = FailOnce(pin, ctx)
        with TemporaryDirectory() as directory:
            prefix = Path(directory) / "batch"
            args = (client, pin, settings, ctx, EventRandom(1), prefix, "day_7_end", "R01", 0, 0,
                    "state", instrument)
            first = collect_batch(*args)
            second = collect_batch(*args)
            self.assertEqual(first, second)
            self.assertEqual(client.calls, 2)
            self.assertEqual(set(first), set(item_ids(0)))
            self.assertIn("Duplicate JSON", saved_attempt(prefix, 0)[1]["error"])
            correction = saved_attempt(prefix, 1)[1]["request"]["messages"][-1]["content"]
            normal = assessment("state", instrument, item_ids(0))[0][-1]["content"]
            self.assertTrue(correction.startswith(normal + "\n\n"))
