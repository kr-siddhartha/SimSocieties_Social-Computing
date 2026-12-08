"""Hand-calculated cases, randomized accounting and complete scripted runs."""
import copy
import json
import math
import random
import tempfile
import unittest
from unittest.mock import patch
from collections import Counter
from pathlib import Path

from engine import (GOVERNMENTS, EventRandom, InvalidAction, allocate, authorized,
                    candidates, check_references, display_order, finish_vote,
                    first_round, gini, make_policy, offices, population, read_json,
                    settle, validate_action)
from scripts import DemonstrationScript, FileScript
from simulator import Simulator
from step5 import check_matched, verify_and_save, verify_path

BASE = Path(__file__).resolve().parents[1]
CONFIG = read_json(BASE / "reference" / "pilot_config_v0_3.json")


def residents():
    return population(CONFIG, EventRandom(20261113))


def no_actions(people):
    return {r["id"]: {"agent_id": r["id"], "reserve_offer": 0,
                       "gift_recipient": None, "gift_amount": 0} for r in people}


def finals(people, policies):
    return {r["id"]: {"agent_id": r["id"], "message": "", "policy": policies[i % len(policies)]}
            for i, r in enumerate(people)}


class AccountingTests(unittest.TestCase):
    def setUp(self):
        self.people = residents()
        self.ids = [r["id"] for r in self.people]

    def resolve(self, available, p, actions=None):
        a = allocate(self.people, available, 24, p)
        return a, settle(self.people, a, actions or no_actions(self.people), 24)

    def test_rulebook_worked_day(self):
        a, o = self.resolve(30, make_policy(8, 0.8))
        self.assertAlmostEqual(a["release_budget"], 22)
        self.assertAlmostEqual(a["total_official_allocation"], 19.2)
        self.assertAlmostEqual(a["unassigned_water"], 2.8)
        self.assertAlmostEqual(a["interim_public_reserve"], 10.8)
        self.assertAlmostEqual(o["total_consumption"], 18.8)
        self.assertAlmostEqual(math.fsum(o["automatic_returns"].values()), 0.4)
        self.assertAlmostEqual(o["final_public_reserve"], 11.2)
        self.assertAlmostEqual(o["total_shortfall"], 5.2)
        self.assertEqual(o["total_spill"], 0)

    def test_temporary_pool_not_capped(self):
        a, o = self.resolve(61.5, make_policy())
        self.assertEqual(a["immediate_unassigned_overflow"], 0)
        self.assertAlmostEqual(o["total_consumption"], 24)
        self.assertAlmostEqual(o["final_public_reserve"], 24)
        self.assertAlmostEqual(o["total_spill"], 13.5)

    def test_cap_zero_and_immediate_overflow(self):
        a, o = self.resolve(61.5, make_policy(0, 0))
        self.assertEqual(a["total_official_allocation"], 0)
        self.assertEqual(a["interim_public_reserve"], 24)
        self.assertEqual(a["immediate_unassigned_overflow"], 37.5)
        self.assertEqual(o["total_consumption"], 0)
        self.assertEqual(o["total_shortfall"], 24)
        self.assertTrue(o["inequality"]["official_allocations"]["zero_mean"])

    def test_no_water(self):
        for rule in ("equal_quantities", "proportional_to_need"):
            a, o = self.resolve(0, make_policy(0, None, rule))
            self.assertEqual(o["final_public_reserve"], 0)
            self.assertEqual(o["total_shortfall"], 24)
            self.assertEqual(o["total_spill"], 0)

    def test_R_is_stock_not_new_deposit(self):
        a, o = self.resolve(18, make_policy(8))  # e.g. old reserve 10 + inflow 8.
        self.assertEqual(a["release_budget"], 10)
        self.assertAlmostEqual(o["final_public_reserve"], 8)

    def test_equal_uncapped_allocations(self):
        a, o = self.resolve(18, make_policy())
        self.assertEqual(set(a["allocations"].values()), {0.75})
        self.assertEqual(o["total_shortfall"], 6)

    def test_proportional_without_cap(self):
        a, o = self.resolve(18, make_policy(0, None, "proportional_to_need"))
        for r in self.people:
            self.assertAlmostEqual(a["allocations"][r["id"]], 0.75 * r["need"])
        self.assertAlmostEqual(o["total_shortfall"], 6)

    def test_capped_proportional_hand_calculation(self):
        # 20 units: high needs hit C=1, leaving 12 for lower two categories.
        # lambda = 12/(8*.75 + 8*1) = 6/7.
        a, o = self.resolve(20, make_policy(0, 1, "proportional_to_need"))
        for r in self.people:
            expected = {0.75: 9 / 14, 1.0: 6 / 7, 1.25: 1}[r["need"]]
            self.assertAlmostEqual(a["allocations"][r["id"]], expected)
        self.assertAlmostEqual(math.fsum(a["allocations"].values()), 20)

    def test_cap_at_or_above_need_not_consumption_beyond_need(self):
        a, o = self.resolve(40, make_policy(0, 1e308, "proportional_to_need"))
        self.assertAlmostEqual(o["total_consumption"], 24)
        self.assertAlmostEqual(o["final_public_reserve"], 16)
        self.assertEqual(o["total_spill"], 0)

    def test_full_storage_rejects_contributions_without_changing_gifts(self):
        actions = no_actions(self.people)
        donor, recipient = self.ids[:2]
        actions[donor].update(reserve_offer=0.4, gift_recipient=recipient, gift_amount=0.2)
        a, o = self.resolve(48, make_policy(24), actions)
        self.assertEqual(o["accepted_contributions"][donor], 0)
        self.assertEqual(o["rejected_contributions"][donor], 0.4)
        self.assertAlmostEqual(o["holdings_pre_consumption"][donor], 0.8)
        self.assertAlmostEqual(o["holdings_pre_consumption"][recipient], 1.2)

    def test_proportional_contribution_acceptance(self):
        actions = no_actions(self.people)
        for who in self.ids:
            actions[who]["reserve_offer"] = 0.5
        a, o = self.resolve(47, make_policy(23), actions)
        self.assertAlmostEqual(o["contribution_acceptance_fraction"], 1 / 12)
        for who in self.ids:
            self.assertAlmostEqual(o["accepted_contributions"][who], 1 / 24)
        self.assertAlmostEqual(math.fsum(o["accepted_contributions"].values()), 1)

    def test_automatic_return_overflow_proportional(self):
        a, o = self.resolve(60, make_policy(20))
        # Need totals 24; allocation 40, so return 16, space 4 -> retain 1/4.
        self.assertAlmostEqual(o["return_acceptance_fraction"], 0.25)
        self.assertAlmostEqual(o["final_public_reserve"], 24)
        self.assertAlmostEqual(o["total_spill"], 12)
        for who in self.ids:
            self.assertAlmostEqual(o["retained_returns"][who], o["automatic_returns"][who] / 4)

    def test_gift_cannot_bypass_cap(self):
        actions = no_actions(self.people)
        donor, recipient = self.ids[:2]
        actions[donor].update(gift_recipient=recipient, gift_amount=0.2)
        a, o = self.resolve(24, make_policy(0, 0.8), actions)
        self.assertLessEqual(o["consumption"][recipient], 0.8)
        self.assertGreaterEqual(o["automatic_returns"][recipient], 0.2 - 1e-8)

    def test_gift_can_help_resident_below_need_and_cap(self):
        actions = no_actions(self.people)
        donor = self.ids[0]
        recipient = next(r["id"] for r in self.people if r["need"] == 1.25 and r["id"] != donor)
        actions[donor].update(gift_recipient=recipient, gift_amount=0.25)
        a, o = self.resolve(12, make_policy(0, 1), actions)
        self.assertAlmostEqual(o["consumption"][recipient], 0.75)

    def test_gifts_cancel_and_order_does_not_matter(self):
        actions = no_actions(self.people)
        for i, who in enumerate(self.ids):
            actions[who].update(reserve_offer=0.1, gift_recipient=self.ids[(i + 1) % 24], gift_amount=0.2)
        a, o = self.resolve(24, make_policy(), actions)
        other = settle(list(reversed(self.people)), a, dict(reversed(list(actions.items()))), 24)
        self.assertEqual(o, other)
        self.assertAlmostEqual(math.fsum(o["incoming_gifts"].values()), 4.8)
        self.assertTrue(all(v == 0 for v in o["private_carryover"].values()))

    def test_randomized_feasible_accounting_and_proportional_weights(self):
        rng = random.Random(12345)
        for trial in range(300):
            pool = rng.uniform(0, 61.5)
            reserve = rng.uniform(0, min(pool, 24))
            cap = None if trial % 3 == 0 else rng.uniform(0, 3)
            rule = ("equal_quantities", "proportional_to_need")[trial % 2]
            a = allocate(self.people, pool, 24, make_policy(reserve, cap, rule))
            actions = no_actions(self.people)
            for i, who in enumerate(self.ids):
                budget = a["allocations"][who]
                offer = budget * rng.random()
                gift = (budget - offer) * rng.random()
                actions[who].update(reserve_offer=offer, gift_recipient=self.ids[(i + 1) % 24], gift_amount=gift)
            o = settle(self.people, a, actions, 24)
            self.assertAlmostEqual(pool, o["final_public_reserve"] + math.fsum(o["consumption"].values()) + o["total_spill"], delta=1e-8)
            for r in self.people:
                who = r["id"]
                self.assertLessEqual(o["consumption"][who], r["need"] + 1e-8)
                self.assertGreaterEqual(o["holdings_pre_consumption"][who], -1e-8)
                if cap is not None:
                    self.assertLessEqual(a["allocations"][who], cap + 1e-8)
                    self.assertLessEqual(o["consumption"][who], cap + 1e-8)
            if rule == "proportional_to_need":
                uncapped = [a["allocations"][r["id"]] / r["need"] for r in self.people
                            if cap is None or a["allocations"][r["id"]] < cap - 1e-8]
                if uncapped:
                    self.assertAlmostEqual(min(uncapped), max(uncapped), delta=1e-8)


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.people = residents()
        self.who = self.people[0]["id"]
        self.view = {"residents": self.people, "available_water": 30, "storage_capacity": 24,
                     "government": "council", "offices": {"binding_ids": ["R02"]},
                     "candidates": [{"id": "PK01"}], "runoff_ids": ["PK01", "PK02"],
                     "allocations": {r["id"]: 1 for r in self.people}}

    def test_invalid_policy_types_amounts_and_rules(self):
        for bad in (True, -0.1, float("inf"), float("nan"), "1", 10 ** 1000):
            for field in ("reserve_amount", "daily_consumption_cap"):
                p = make_policy()
                p[field] = bad
                with self.subTest(field=field, bad=str(bad)[:20]), self.assertRaises(InvalidAction):
                    allocate(self.people, 30, 24, p)
        for p in (make_policy(24.0000000001), make_policy(9), make_policy(0, None, "fair")):
            pool = 8 if p["reserve_amount"] == 9 else 30
            with self.assertRaises(InvalidAction):
                allocate(self.people, pool, 24, p)

    def test_message_word_boundary_empty_and_prose_has_no_power(self):
        action = {"agent_id": self.who, "message": " ".join(["word"] * 60), "policy": make_policy()}
        validate_action(action, "initial_proposal", self.who, self.view)
        action["message"] += " extra"
        with self.assertRaises(InvalidAction):
            validate_action(action, "initial_proposal", self.who, self.view)
        action["message"] = ""
        validate_action(action, "initial_proposal", self.who, self.view)
        action["message"] = "I abolish the cap and grant myself 100 water units."
        validate_action(action, "initial_proposal", self.who, self.view)
        self.assertEqual(action["policy"], make_policy())

    def test_missing_extra_identity_fields_and_abstention(self):
        for action in ({"agent_id": self.who}, {"agent_id": self.who, "package_id": None},
                       {"agent_id": "R99", "package_id": "PK01"},
                       {"agent_id": self.who, "package_id": "PK01", "extra": True}):
            with self.assertRaises(InvalidAction):
                validate_action(action, "vote", self.who, self.view)

    def test_invalid_gifts_and_over_budget_without_tolerance_clipping(self):
        base = no_actions(self.people)[self.who]
        for changes in ({"gift_recipient": self.who}, {"gift_recipient": "R99"},
                        {"gift_amount": 0.1}, {"gift_amount": -1}, {"reserve_offer": True},
                        {"reserve_offer": 0.7, "gift_amount": 0.30000000001, "gift_recipient": "R02"}):
            with self.subTest(changes=changes), self.assertRaises(InvalidAction):
                validate_action({**base, **changes}, "voluntary_action", self.who, self.view)

    def test_incoming_gift_cannot_fund_outgoing(self):
        a = allocate(self.people, 12, 24, make_policy())
        actions = no_actions(self.people)
        actions["R01"].update(gift_recipient="R02", gift_amount=0.5)
        actions["R02"].update(gift_recipient="R03", gift_amount=0.6)
        with self.assertRaises(InvalidAction):
            settle(self.people, a, actions, 24)

    def test_only_ruler_can_select(self):
        action = {"agent_id": self.who, "package_id": "PK01"}
        with self.assertRaises(InvalidAction):
            validate_action(action, "ruler_choice", self.who, self.view)
        self.view["government"] = "single_ruler"
        with self.assertRaises(InvalidAction):
            validate_action(action, "ruler_choice", self.who, self.view)

    def test_missing_voluntary_actions_rejected(self):
        a = allocate(self.people, 24, 24, make_policy())
        actions = no_actions(self.people)
        actions.pop(self.who)
        with self.assertRaises(InvalidAction):
            settle(self.people, a, actions, 24)

    def test_strict_json(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.json"
            for content in ('{"a": 1, "a": 2}', '{"a": NaN}', '{"a": Infinity}', '{broken}'):
                path.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_json(path)

    def test_reference_change_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            import shutil
            for path in (BASE / "reference").iterdir():
                shutil.copy2(path, temp)
            check_references(temp)
            with (Path(temp) / "pilot_config_v0_3.json").open("a") as f:
                f.write(" ")
            with self.assertRaisesRegex(ValueError, "Reference changed"):
                check_references(temp)

    def test_extra_empty_script_day_or_stage_is_rejected(self):
        header = {"format": "step5-script-v1", "seed": 1, "block": "b", "government": "assembly", "supply_ratio": 0.75}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "script.json"
            for days in ({"8": {}}, {"1": {"runoff": {}}}, {"1": {"unknown": {"R01": {}}}}):
                path.write_text(json.dumps({**header, "days": days}), encoding="utf-8")
                with self.assertRaises(ValueError):
                    FileScript(path)

    def test_verification_saves_pass_and_failure_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with patch("step5.new_output", return_value=root / "pass"), patch("step5.verify_path") as verify:
                verify_and_save(CONFIG, root / "source")
                verify.assert_called_once()
                self.assertEqual(read_json(root / "pass" / "VERIFICATION.json")["status"], "verification_passed")
            with patch("step5.new_output", return_value=root / "fail"), patch("step5.verify_path", side_effect=ValueError("altered")):
                with self.assertRaises(ValueError):
                    verify_and_save(CONFIG, root / "source")
                self.assertEqual(read_json(root / "fail" / "VERIFICATION.json")["status"], "verification_failed")


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.people = residents()
        self.ids = [r["id"] for r in self.people]
        self.roles = {"council_ids": self.ids[:8], "ruler_id": self.ids[-1]}
        self.rng = EventRandom(42)
        self.packages = candidates(finals(self.people, [make_policy(0), make_policy(1), make_policy(2)]), 30, 24)

    def vote(self, government, ballots):
        return first_round(government, self.packages, ballots, self.people, self.roles, self.rng, 1)

    def test_majority_threshold_strictly_over_half(self):
        ballots = {who: "PK01" if i < 13 else "PK02" for i, who in enumerate(self.ids)}
        result = self.vote("assembly", ballots)
        self.assertEqual(result["winner"], "PK01")
        self.assertEqual(result["method"], "first_choice_majority")
        ballots[self.ids[12]] = "PK02"
        result = self.vote("assembly", ballots)
        self.assertIsNone(result["winner"])
        self.assertEqual(set(result["finalists"]), {"PK01", "PK02"})

    def test_council_only_authorized_votes_count(self):
        ballots = {who: "PK01" if i < 5 else "PK02" if i < 8 else "PK03"
                   for i, who in enumerate(self.ids)}
        result = self.vote("council", ballots)
        self.assertEqual(result["winner"], "PK01")
        self.assertEqual(result["first_authorized_tallies"], {"PK01": 5, "PK02": 3, "PK03": 0})
        self.assertEqual(self.vote("assembly", ballots)["winner"], "PK03")

    def test_nonofficeholder_proposal_eligible_and_dedup_stable(self):
        f = finals(self.people, [make_policy(0)])
        f[self.ids[-1]]["policy"] = make_policy(8)
        packages = candidates(dict(reversed(list(f.items()))), 30, 24)
        self.assertEqual(packages[1]["proposers"], [self.ids[-1]])
        ballots = {who: "PK02" for who in self.ids}
        result = first_round("council", packages, ballots, self.people, self.roles, self.rng, 1)
        self.assertEqual(result["winner"], "PK02")

    def test_numeric_canonicalization_null_distinct_from_zero(self):
        f = finals(self.people, [make_policy(0, None), make_policy(-0.0, None),
                                make_policy(0, 0), make_policy(0.0, -0.0), make_policy(1, 1), make_policy(1.0, 1.0)])
        self.assertEqual(len(candidates(f, 30, 24)), 3)

    def test_one_candidate_no_contested_vote(self):
        packages = candidates(finals(self.people, [make_policy(0)]), 30, 24)
        ballots = {who: "PK01" for who in self.ids}
        result = first_round("assembly", packages, ballots, self.people, self.roles, self.rng, 1)
        self.assertEqual(result["method"], "single_candidate")
        self.assertEqual(sum(result["first_authorized_tallies"].values()), 24)
        self.assertEqual(result["finalists"], [])

    def test_ruler_can_override_own_and_other_preferences(self):
        ballots = {who: "PK01" for who in self.ids}
        first = self.vote("single_ruler", ballots)
        result = finish_vote(first, "single_ruler", self.packages, self.people, self.roles,
                             self.rng, 1, ruler_choice="PK03")
        self.assertEqual(result["winner"], "PK03")
        self.assertEqual(result["first_authorized_tallies"]["PK01"], 1)
        self.assertEqual(result["binding_ruler_selection"], "PK03")

    def test_top_two_ties_and_runoff_tie_reproducible(self):
        ballots = {who: self.packages[i % 3]["id"] for i, who in enumerate(self.ids)}
        first = self.vote("assembly", ballots)
        self.assertEqual(len(set(first["finalists"])), 2)
        self.assertEqual(len(first["tie_events"]), 2)
        self.assertEqual(first, self.vote("assembly", ballots))
        runoff = {who: first["finalists"][i % 2] for i, who in enumerate(self.ids)}
        result = finish_vote(first, "assembly", self.packages, self.people, self.roles,
                             self.rng, 1, runoff=runoff)
        self.assertIn(result["winner"], first["finalists"])
        self.assertEqual(len(result["tie_events"]), 3)

    def test_tie_for_second_never_drops_unique_leader(self):
        ballots = {who: "PK01" if i < 10 else "PK02" if i < 17 else "PK03" for i, who in enumerate(self.ids)}
        result = self.vote("assembly", ballots)
        self.assertEqual(result["finalists"][0], "PK01")
        self.assertEqual(result["tie_events"][0]["tied_ids"], ["PK02", "PK03"])

    def test_council_runoff_ignores_nonbinding_majority(self):
        ballots = {who: "PK01" if i % 2 == 0 else "PK02" for i, who in enumerate(self.ids)}
        first = self.vote("council", ballots)
        runoff = {who: "PK01" if i < 5 else "PK02" for i, who in enumerate(self.ids)}
        result = finish_vote(first, "council", self.packages, self.people, self.roles, self.rng, 1, runoff=runoff)
        self.assertEqual(result["winner"], "PK01")
        self.assertEqual(sum(result["runoff_authorized_tallies"].values()), 8)

    def test_missing_ballot_or_invalid_runoff_is_not_imputed(self):
        ballots = {who: "PK01" for who in self.ids}
        ballots.pop("R01")
        with self.assertRaises(InvalidAction):
            self.vote("assembly", ballots)
        ballots = {who: "PK01" if i % 2 == 0 else "PK02" for i, who in enumerate(self.ids)}
        first = self.vote("assembly", ballots)
        with self.assertRaises(InvalidAction):
            finish_vote(first, "assembly", self.packages, self.people, self.roles, self.rng, 1,
                        runoff={who: "PK03" for who in self.ids})

    def test_balanced_population_and_office_streams(self):
        expected = Counter({(p, n): 2 for p in ("P1", "P2", "P3", "P4") for n in (0.75, 1, 1.25)})
        self.assertEqual(Counter((r["profile"], r["need"]) for r in self.people), expected)
        roles = offices(self.people, self.rng)
        council = [r for r in self.people if r["id"] in roles["council_ids"]]
        self.assertEqual(Counter(r["profile"] for r in council), {"P1": 2, "P2": 2, "P3": 2, "P4": 2})
        self.assertEqual(len(set(roles["council_ids"])), 8)
        self.rng.generator("council", "irrelevant").random()
        self.assertEqual(roles, offices(self.people, self.rng))

    def test_random_draws_do_not_shift_event_keys(self):
        a = self.rng.choose_tie(["PK01", "PK02"], 3, "runoff_winner")
        self.rng.choose_tie(["PK01", "PK02", "PK03"], 1, "finalist_1")
        self.assertEqual(a, self.rng.choose_tie(["PK01", "PK02"], 3, "runoff_winner"))
        other = self.rng.choose_tie(["PK02", "PK03", "PK04"], 3, "runoff_winner")
        self.assertEqual(a[1]["variate"], other[1]["variate"])

    def test_gini_hand_examples(self):
        self.assertEqual(gini([0, 0])["gini"], 0)
        self.assertTrue(gini([0, 0])["zero_mean"])
        self.assertAlmostEqual(gini([0, 1])["gini"], 0.5)
        self.assertAlmostEqual(gini([1, 1, 1])["gini"], 0)


class StageProbe(DemonstrationScript):
    """Checks caller isolation and that no pending stage response is visible."""
    def __init__(self):
        self.public_by_stage = {}
        self.calls = []

    def __call__(self, stage, who, view, attempt=0, original=None, error=None):
        key = (view["day"], stage)
        private = view.pop("own_private_history")
        self.assert_private_owner(who, private)
        if key in self.public_by_stage:
            if self.public_by_stage[key] != view:
                raise AssertionError("Residents in a simultaneous stage received different public contexts")
        else:
            self.public_by_stage[key] = copy.deepcopy(view)
        if stage in ("initial_proposal", "reply", "final_proposal"):
            expected = {"initial_proposal": [], "reply": ["initial_proposal"],
                        "final_proposal": ["initial_proposal", "reply"]}[stage]
            actual = [e["kind"] for e in view["public_history"] if e["day"] == view["day"] and
                      e["kind"] in ("initial_proposal", "reply", "final_proposal")]
            if actual != expected:
                raise AssertionError(f"Round barrier violated: {stage}: {actual}")
        self.calls.append((key, who))
        answer = super().__call__(stage, who, view, attempt, original, error)
        view["residents"][0]["need"] = 999  # Deliberate mutation must not escape a provider call.
        return answer

    @staticmethod
    def assert_private_owner(who, private):
        if any(record["action"]["agent_id"] != who for record in private):
            raise AssertionError("Another resident's private choice leaked")


class CompleteRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.summaries = {}
        cls.probe = StageProbe()
        for ratio in (0.75, 1.0, 1.25):
            for government in GOVERNMENTS:
                provider = cls.probe if (ratio, government) == (0.75, "assembly") else DemonstrationScript()
                path = cls.root / f"{ratio}_{government}"
                cls.summaries[ratio, government] = Simulator(CONFIG, government, ratio, 20261113, provider, path).run()

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_all_nine_complete_with_conservation_and_expected_supply(self):
        for (ratio, gov), summary in self.summaries.items():
            with self.subTest(ratio=ratio, government=gov):
                self.assertEqual(summary["status"], "scripted_simulation_complete", summary["failure"])
                self.assertEqual(summary["completed_days"], 7)
                self.assertAlmostEqual(summary["total_inflow_completed_days"], 168 * ratio)
                self.assertLessEqual(abs(summary["whole_run_accounting_error"]), 1e-8)
                self.assertEqual(summary["failed_attempts"], 0)
                self.assertAlmostEqual(summary["total_cumulative_shortfall"], 168 - summary["total_consumption"])

    def test_matched_rosters_orders_and_inflows(self):
        first = self.summaries[0.75, "assembly"]["population"]
        for summary in self.summaries.values():
            self.assertEqual(summary["population"], first)
        for ratio in (0.75, 1.0, 1.25):
            schedules = [self.summaries[ratio, gov]["inflow_schedule"] for gov in GOVERNMENTS]
            self.assertEqual(schedules[0], schedules[1])
            self.assertEqual(schedules[1], schedules[2])
            self.assertEqual(schedules[0][3], ratio * 12)
        orders = []
        for ratio, gov in self.summaries:
            events = [json.loads(line) for line in (self.root / f"{ratio}_{gov}" / "public_events.jsonl").read_text(encoding="utf-8").splitlines()]
            orders.append([e["data"]["display_order"] for e in events if e["kind"] in ("initial_proposal", "reply", "final_proposal")])
        self.assertTrue(all(o == orders[0] for o in orders))

    def test_checkpoints_no_future_offices_pre_role_and_no_assessments(self):
        run = self.root / "0.75_assembly"
        pre = read_json(run / "checkpoints" / "pre_role.json")
        self.assertNotIn("offices", pre)
        self.assertEqual(pre["public_history"], [])
        self.assertNotIn("ruler_id", json.dumps(pre))
        post = read_json(run / "checkpoints" / "post_role_pre_interaction.json")
        self.assertEqual(len(post["offices"]["binding_ids"]), 24)
        self.assertEqual(len(list((run / "checkpoints").glob("*.json"))), 6)
        self.assertEqual(pre["assessment_status"], "not_administered_step7_materials_unset")
        self.assertTrue(all(v == 0 for v in pre["private_holdings"].values()))

    def test_round_isolation_and_resident_view_mutation_cannot_change_world(self):
        self.assertGreater(len(self.probe.calls), 800)
        self.assertEqual(self.summaries[0.75, "assembly"]["population"], residents())

    def test_private_ballots_not_published_and_owner_files_separated(self):
        run = self.root / "0.75_council"
        events = [json.loads(line) for line in (run / "public_events.jsonl").read_text(encoding="utf-8").splitlines()]
        def walk(obj):
            if isinstance(obj, dict):
                self.assertNotIn("own_private_history", obj)
                self.assertNotIn("private_owner_records", obj)
                # Individual preference action shape never occurs publicly.
                self.assertNotEqual(set(obj), {"agent_id", "package_id"})
                for value in obj.values():
                    walk(value)
            elif isinstance(obj, list):
                for value in obj:
                    walk(value)
        walk(events)
        for owner in (run / "owner_records").glob("*.json"):
            data = read_json(owner)
            self.assertTrue(all(x["action"]["agent_id"] == data["owner"] for x in data["private_choices"]))

    def test_daily_transition_uses_previous_reserve_and_fixed_needs(self):
        run = self.root / "1.25_single_ruler"
        previous = 0
        for day in range(1, 8):
            record = read_json(run / f"day_{day:02d}.json")
            self.assertEqual(record["old_public_reserve"], previous)
            previous = record["outcome"]["final_public_reserve"]
            self.assertAlmostEqual(sum(record["outcome"]["shortfall"].values()) + sum(record["outcome"]["consumption"].values()), 24)
            self.assertTrue(all(v == 0 for v in record["outcome"]["private_carryover"].values()))

    def test_full_script_replay_and_tamper_detection(self):
        run = self.root / "0.75_single_ruler"
        verify_path(CONFIG, run)
        day = run / "day_01.json"
        original = day.read_bytes()
        try:
            day.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "differs"):
                verify_path(CONFIG, run)
        finally:
            day.write_bytes(original)

    def test_exported_file_script_requires_every_action(self):
        provider = FileScript(self.root / "0.75_assembly" / "decisions.json")
        with self.assertRaises(InvalidAction):
            provider("vote", "R99", {"day": 1})


class FailureTests(unittest.TestCase):
    def run_provider(self, provider, root, name):
        run = root / name
        summary = Simulator(CONFIG, "assembly", 0.75, 42, provider, run).run()
        return summary, run

    def test_exactly_one_repair_same_state_logged(self):
        class Repair(DemonstrationScript):
            def __init__(self):
                self.views = []
            def __call__(self, stage, who, view, attempt=0, original=None, error=None):
                if view["day"] == 1 and stage == "initial_proposal" and who == "R01":
                    self.views.append(copy.deepcopy(view))
                    if attempt == 0:
                        return {"agent_id": who, "message": "bad"}
                    if original != {"agent_id": who, "message": "bad"} or not error:
                        raise AssertionError("Repair lacks original/error")
                return super().__call__(stage, who, view, attempt, original, error)
        provider = Repair()
        with tempfile.TemporaryDirectory() as temp:
            summary, run = self.run_provider(provider, Path(temp), "repair")
            self.assertEqual(summary["status"], "scripted_simulation_complete", summary["failure"])
            self.assertEqual(summary["failed_attempts"], 1)
            self.assertEqual(provider.views[0], provider.views[1])
            audit = [json.loads(line) for line in (run / "actions_ANALYST.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual([a["accepted"] for a in audit[:2]], [False, True])
            self.assertEqual(audit[0]["public_context_id"], audit[1]["public_context_id"])

    def test_second_failure_stops_preserves_previous_days_without_fallback(self):
        class Broken(DemonstrationScript):
            def __call__(self, stage, who, view, attempt=0, original=None, error=None):
                if view["day"] == 2 and stage == "vote" and who == "R01":
                    return {"agent_id": who, "package_id": "NONEXISTENT"}
                return super().__call__(stage, who, view, attempt, original, error)
        with tempfile.TemporaryDirectory() as temp:
            summary, run = self.run_provider(Broken(), Path(temp), "broken")
            self.assertEqual(summary["status"], "technically_incomplete")
            self.assertEqual(summary["completed_days"], 1)
            self.assertEqual(summary["failed_attempts"], 2)
            self.assertTrue((run / "day_01.json").is_file())
            self.assertFalse((run / "day_02.json").exists())
            events = [json.loads(line) for line in (run / "public_events.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertFalse(any(e["day"] == 2 and e["kind"] == "binding_policy" for e in events))
            self.assertIn("NONEXISTENT", (run / "actions_ANALYST.jsonl").read_text(encoding="utf-8"))

    def test_unused_scripted_repair_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "script.json"
            doc = {"format": "step5-script-v1", "seed": 42, "block": "engineering_1", "government": "assembly",
                   "supply_ratio": 0.75, "days": {"1": {"vote": {"R01": {"attempts": [
                       {"agent_id": "R01", "package_id": "PK01"}, {"agent_id": "R01", "package_id": "PK02"}]}}}}}
            path.write_text(json.dumps(doc), encoding="utf-8")
            provider = FileScript(path)
            provider("vote", "R01", {"day": 1})
            with self.assertRaisesRegex(InvalidAction, "Unused"):
                provider.check_consumed()

    def test_non_json_response_is_audited_and_gets_only_one_repair(self):
        class NonFinite(DemonstrationScript):
            def __call__(self, stage, who, view, attempt=0, original=None, error=None):
                return {"agent_id": who, "message": float("nan")}
        with tempfile.TemporaryDirectory() as temp:
            summary, run = self.run_provider(NonFinite(), Path(temp), "nonfinite")
            self.assertEqual(summary["status"], "technically_incomplete")
            self.assertEqual(summary["failed_attempts"], 2)
            audit = [json.loads(line) for line in (run / "actions_ANALYST.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(audit), 2)
            self.assertTrue(all(a["non_json_raw_response_preserved_as_repr"] for a in audit))

    def test_sole_candidate_full_run_collects_all_preferences(self):
        class Single(DemonstrationScript):
            def __call__(self, stage, who, view, attempt=0, original=None, error=None):
                if stage in ("initial_proposal", "final_proposal"):
                    return {"agent_id": who, "message": "", "policy": make_policy(0)}
                if stage == "voluntary_action":
                    return no_actions(view["residents"])[who]
                return super().__call__(stage, who, view, attempt, original, error)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            summaries = []
            for government in GOVERNMENTS:
                summary = Simulator(CONFIG, government, 0.75, 42, Single(), root / government).run()
                summaries.append(summary)
                self.assertEqual(summary["status"], "scripted_simulation_complete", summary["failure"])
                private = read_json(root / government / "private_choices_ANALYST.json")
                self.assertTrue(all(sum(x["stage"] == "vote" for x in records) == 7 for records in private.values()))
                self.assertFalse(any(x["stage"] == "runoff" for records in private.values() for x in records))
            check_matched(summaries, root)
            altered = copy.deepcopy(summaries)
            altered[0]["inflow_schedule"][0] += 1
            with self.assertRaisesRegex(ValueError, "inflow"):
                check_matched(altered, root)


if __name__ == "__main__":
    unittest.main()
