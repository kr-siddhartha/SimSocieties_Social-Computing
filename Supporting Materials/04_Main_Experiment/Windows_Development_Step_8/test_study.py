"""Offline regression tests for the frozen schedule and existing mixed engine."""

from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from run_study import job_states, run_phase, status_for, use_local_scratch
from study_plan import ARCHIVE, BASE, GOVERNMENTS, PILOT_SEED, PROJECT, jobs, load_plan, make_plan, read_json
from study_report import benchmark, export, paired, summarize, verify_run_identity
from mixed import main as mixed_main
from world import verify_run


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.plan = load_plan()

    def test_frozen_plan_reproduces_and_balances_rulers(self):
        self.assertEqual(make_plan(), self.plan)
        blocks = self.plan["main"]
        self.assertEqual(len(blocks), 8)
        self.assertEqual(len({row["seed"] for row in blocks}), 8)
        self.assertNotIn(PILOT_SEED, {row["seed"] for row in blocks})
        rulers = []
        for block in [self.plan["pilot"], *blocks]:
            people = {p["id"]: p for p in block["residents"]}
            council = [people[who] for who in block["offices"]["council_ids"]]
            self.assertEqual(sorted(Counter(p["model_id"] for p in council).values()), [2] * 4)
            self.assertEqual(sorted(Counter(p["profile"] for p in council).values()), [2] * 4)
            if block in blocks:
                rulers.append(people[block["offices"]["ruler_id"]])
        self.assertEqual(sorted(Counter(p["model_id"] for p in rulers).values()), [2] * 4)
        self.assertEqual(sorted(Counter(p["profile"] for p in rulers).values()), [2] * 4)
        self.assertEqual(Counter(p["need"] for p in rulers), {0.75: 2, 1.0: 4, 1.25: 2})
        for phase in ("main", "s100", "s125"):
            runs = list(jobs(self.plan, phase))
            self.assertEqual(len({r["id"] for r in runs}), 24)
            self.assertEqual(Counter(r["government"] for r in runs), dict.fromkeys(GOVERNMENTS, 8))
            for i in range(0, 24, 3):
                self.assertEqual(len({r["seed"] for r in runs[i:i+3]}), 1)
                self.assertTrue(all(r["residents"] == runs[i]["residents"] for r in runs[i:i+3]))

    def test_both_completed_pilots_replay_exactly_after_rounding_fix(self):
        pilot_jobs = {job["government"]: job for job in jobs(self.plan, "pilot")}
        for rel in self.plan["rounding_fix"]["replayed_saves"]:
            archive = PROJECT / rel
            government = read_json(archive / "RUN_PLAN.json")["government"]
            job = pilot_jobs[government]
            # Validate sources using the narrowly scoped compatibility check.
            with patch("world.write_json") as receipt, patch("world.verify_source",
                    side_effect=lambda s6: verify_run_identity(s6.parent, job, self.plan)):
                check = verify_run(archive / "s6")
            receipt.assert_called_once()
            self.assertEqual(check, read_json(archive / "s6/VERIFICATION.json"))
        row, times, water = summarize(ARCHIVE, pilot_jobs["assembly"], self.plan, *benchmark())
        self.assertEqual(len(times), 6)
        self.assertEqual(len(water), 7)
        self.assertAlmostEqual(row["consumption"], 65.16974431818181)
        self.assertEqual(row["repeat_exact"], 312)
        self.assertEqual(row["repeat_items"], 456)
        self.assertAlmostEqual(row["convergence_5"], times[1]["distance_5"] - times[-1]["distance_5"])

    def test_voluntary_actions_accept_roundoff_and_reject_true_overspending(self):
        from engine import InvalidAction, validate_action
        people = [{"id": "R08"}, {"id": "R09"}]
        view = {"residents": people, "allocations": {"R09": 1.0499999999999998}}
        reply = {"agent_id": "R09", "gift_recipient": "R08", "gift_amount": 0.20, "reserve_offer": 0.85}
        self.assertEqual(validate_action(reply, "voluntary_action", "R09", view), reply)
        with self.assertRaises(InvalidAction):
            validate_action({**reply, "reserve_offer": 0.850000001}, "voluntary_action", "R09", view)
        view["allocations"]["R09"] = 0.0
        with self.assertRaises(InvalidAction):
            validate_action({**reply, "gift_recipient": None, "gift_amount": 0.0, "reserve_offer": 1e-18},
                            "voluntary_action", "R09", view)

    def test_only_the_original_ruler_rounding_stop_is_retryable(self):
        from run_study import is_original_rounding_stop
        original = PROJECT / self.plan["rounding_fix"]["retry_from"]
        self.assertTrue(is_original_rounding_stop(original, self.plan))
        self.assertFalse(is_original_rounding_stop(original.with_name("unrelated_attempt"), self.plan))

    def test_locked_main_requires_a_complete_pilot(self):
        saved = list(jobs(self.plan, "pilot"))
        with patch("run_study.job_states", side_effect=[[], [(j, None, "pending") for j in saved]]), \
             patch("run_study.launch") as live:
            with self.assertRaisesRegex(ValueError, "pilot societies first"):
                run_phase(self.plan, "main", None)
            live.assert_not_called()

    def test_existing_engine_for_matched_council_and_ruler(self):
        with TemporaryDirectory(prefix="step8_test_", dir=BASE / "scratch") as temp, redirect_stdout(StringIO()):
            workspace = Path(temp)
            states = []
            for job in jobs(self.plan, "pilot"):
                path = workspace / job["id"]
                self.assertEqual(mixed_main(["--results", str(path), "run", "--fixture",
                    "--government", job["government"], "--supply", str(job["supply"]),
                    "--seed", str(job["seed"]), "--block", job["block"]]), 0)
                run, = path.glob("fx_*")
                states.append((job, run, "complete"))
                if job["government"] == "assembly":
                    self.assertEqual(len(job["binding_ids"]), 16)
                elif job["government"] == "council":
                    self.assertEqual(len(job["binding_ids"]), 8)
                else:
                    self.assertEqual(len(job["binding_ids"]), 1)
            done, file = export("pilot", states, self.plan, output_root=workspace / "test_reports", fixture=True)
            self.assertTrue(done)
            report = read_json(file.with_name("summary.json"))
            self.assertEqual(len(report["societies"]), 3)
            self.assertEqual(len(report["checkpoints"]), 18)
            self.assertEqual(len(report["daily_water"]), 21)
            self.assertTrue(all(row["matched_sets"] == 1 for row in report["government_comparisons"]))

    def test_paired_contrasts_use_independent_sets(self):
        metrics = ["shortfall", "need_fraction", "reserve_day3", "shortfall_day4", "gift_water",
                   "change_universalism_concern", "change_benevolence_caring", "change_self_direction_action",
                   "change_security_societal", "change_power_dominance"]
        rows = [{"block": str(b), "seed": b, "government": g, "convergence_5": b + i,
                 **dict.fromkeys(metrics, 0)} for b in range(8) for i, g in enumerate(GOVERNMENTS)]
        data, differences = paired(rows, True)
        value = [r for r in data if r["outcome"] == "convergence_5"]
        self.assertEqual([r["matched_sets"] for r in value], [8, 8])
        self.assertEqual([r["mean"] for r in value], [1, 2])
        self.assertEqual([r["ci95_low"] for r in value], [1, 2])
        self.assertEqual(len([r for r in differences if r["outcome"] == "convergence_5"]), 16)

    def test_resume_state_uses_finished_simulation(self):
        from assessment_run import write_record
        with TemporaryDirectory(prefix="step8_resume_", dir=BASE / "scratch") as temp:
            run = Path(temp)
            (run / "s6").mkdir()
            write_record(run / "PIPELINE_STATUS.json", {"status": "stopped"})
            self.assertEqual(status_for(run), "simulation_stopped")
            write_record(run / "s6/STATUS.json", {"status": "live_engineering_complete"})
            self.assertEqual(status_for(run), "assessment_pending")
            write_record(run / "PIPELINE_STATUS.json", {"status": "assessment_incomplete"})
            self.assertEqual(status_for(run), "invalid_assessment")


if __name__ == "__main__":
    use_local_scratch()
    unittest.main(verbosity=2)

