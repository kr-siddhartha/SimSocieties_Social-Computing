"""Simultaneous scripted stages, private audit records, checkpoints and outputs."""
from __future__ import annotations

import copy
import csv
import json
import math
import platform
import shutil
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

from engine import (GOVERNMENTS, REFERENCE_HASHES, EventRandom, InvalidAction,
                    allocate, candidates, canonical, digest, display_order, finish_vote,
                    first_round, offices, population, settle, validate_action, visible_offices)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def append_json(path, value):
    with Path(path).open("a", encoding="utf-8") as f:
        f.write(canonical(value) + "\n")


def snapshot_code(output):
    base = Path(__file__).resolve().parent
    snapshot = output / "source_snapshot"
    snapshot.mkdir()
    for pattern in ("*.py", "*.md", "*.cmd", "*.json"):
        for source in sorted(base.glob(pattern)):
            shutil.copy2(source, snapshot / source.name)
    shutil.copytree(base / "reference", snapshot / "reference")
    shutil.copytree(base / "tests", snapshot / "tests", ignore=shutil.ignore_patterns("__pycache__"))
    manifest = {}
    import hashlib
    for source in sorted(snapshot.rglob("*")):
        if source.is_file():
            manifest[source.relative_to(snapshot).as_posix()] = hashlib.sha256(source.read_bytes()).hexdigest()
    write_json(output / "source_hashes.json", manifest)


class Simulator:
    def __init__(self, config, government, ratio, seed, provider, output, block="engineering_1",
                 *, execution="scripted", day_limit=None):
        if government not in GOVERNMENTS or type(ratio) not in (int, float) or ratio not in config["water"]["supply_ratios"]:
            raise ValueError("Unsupported government or supply ratio")
        self.config, self.government, self.ratio = copy.deepcopy(config), government, ratio
        self.rng, self.provider = EventRandom(seed, block), provider
        self.residents = population(config, self.rng)
        self.ids = [r["id"] for r in self.residents]
        self.call_order = [r["id"] for r in sorted(self.residents, key=lambda person: person["model_id"])]
        self.reverse_calls = False
        self.capacity = math.fsum(r["need"] for r in self.residents) * config["water"]["public_reserve_capacity_in_total_need_days"]
        self.schedule = [ratio * math.fsum(r["need"] for r in self.residents) * m
                         for m in config["water"]["daily_inflow_multipliers"]]
        self.day_limit = len(self.schedule) if day_limit is None else day_limit
        if not 1 <= self.day_limit <= len(self.schedule):
            raise ValueError("Execution limit must fall within the simulated horizon")
        self.execution = execution
        self.purpose = {
            "scripted": "scripted_engineering_only_no_LLM_or_measurement_claims",
            "fixture": "step6_offline_integration_fixture_only",
            "live": "step6_live_engineering_only_provisional_dispositions",
        }[execution]
        self.output = Path(output)
        self.output.mkdir(parents=True, exist_ok=False)
        (self.output / "checkpoints").mkdir()
        self.events, self.private, self.days = [], {who: [] for who in self.ids}, []
        self.audit_sequence, self.accepted, self.failed_attempts = 0, 0, 0
        self.reserve = config["water"]["initial_public_reserve"]
        self.cumulative = {who: 0 for who in self.ids}
        self.roles = None  # Selected only AFTER the pre-role snapshot is written.
        self.day, self.stage = 0, "initialization"
        self.export = {"format": "mixed-step6-script-v1", "seed": seed, "block": block,
                       "government": government, "supply_ratio": ratio, "days": {}}
        self.metadata = {"kit_version": "1.0", "design_id": config["design_id"],
                         "purpose": self.purpose,
                         "provider": provider.name, "seed": seed, "block": block,
                         "government": government, "supply_ratio": ratio,
                         "reference_sha256": REFERENCE_HASHES, "started_utc": utc_now(),
                         "python": sys.version, "platform": platform.platform(),
                         "rng": "python_random_from_sha256_event_keys_v1",
                         "stream_root_keys": {s: self.rng.key(s) for s in
                                              ("population", "council", "ruler", "message_order", "tie_breaks")}}

    def emit(self, kind, data):
        event = {"sequence": len(self.events) + 1, "day": self.day, "stage": self.stage,
                 "kind": kind, "data": copy.deepcopy(data)}
        self.events.append(event)
        append_json(self.output / "public_events.jsonl", event)

    def checkpoint(self, name):
        state = {"name": name, "day": self.day, "government": self.government,
                 "residents": copy.deepcopy(self.residents), "public_reserve": self.reserve,
                 "private_holdings": {who: 0 for who in self.ids},
                 "cumulative_shortfall": self.cumulative.copy(), "inflow_schedule": self.schedule,
                 "public_history": copy.deepcopy(self.events),
                 "private_owner_records": copy.deepcopy(self.private),
                 "assessment_status": "recorded_before_questionnaire"}
        if self.roles is not None:
            state["offices"] = visible_offices(self.government, self.residents, self.roles)
        write_json(self.output / "checkpoints" / f"{name}.json", state)

    def collect(self, stage, public, people=None):
        self.stage = stage
        # Freeze the public stage context BEFORE any resident is called.
        public = copy.deepcopy(public)
        context_id = digest(public)
        append_json(self.output / "request_contexts_ANALYST.jsonl",
                    {"day": self.day, "stage": stage, "context_id": context_id, "public_view": public})
        result = {}
        if people is None:
            people = self.call_order[::-1] if self.reverse_calls else self.call_order
            self.reverse_calls = not self.reverse_calls
        for who in people:
            view = copy.deepcopy(public)
            view["own_private_history"] = copy.deepcopy(self.private[who])
            # Do not publish any accepted pending decision, even to later callers.
            original, error = None, None
            attempts = []
            for attempt in range(2):
                raw = None
                self.audit_sequence += 1
                audit = {"sequence": self.audit_sequence, "utc": utc_now(), "day": self.day,
                         "stage": stage, "agent_id": who, "attempt": attempt,
                         "public_context_id": context_id, "own_private_history": view["own_private_history"],
                         "repair_original": original, "repair_error": error}
                try:
                    raw = self.provider(stage, who, copy.deepcopy(view), attempt, copy.deepcopy(original), error)
                    # Require an ordinary JSON value; arbitrary Python objects never enter records.
                    canonical(raw)
                    attempts.append(copy.deepcopy(raw))
                    accepted = validate_action(raw, stage, who, view)
                except (InvalidAction, ValueError, TypeError, OverflowError) as exc:
                    self.failed_attempts += 1
                    error = str(exc)
                    audit.update(raw_response=raw, accepted=False, validation_error=error)
                    try:
                        append_json(self.output / "actions_ANALYST.jsonl", audit)
                    except (TypeError, ValueError):
                        audit["raw_response"] = repr(raw)
                        audit["repair_original"] = repr(original)
                        audit["non_json_raw_response_preserved_as_repr"] = True
                        append_json(self.output / "actions_ANALYST.jsonl", audit)
                    if attempt == 1:
                        raise InvalidAction(f"Unresolved required action on day {self.day}, {stage}, {who}: {error}") from exc
                    original = copy.deepcopy(raw)
                    continue
                except RuntimeError as exc:
                    audit.update(raw_response=None, accepted=False, infrastructure_error=str(exc))
                    append_json(self.output / "actions_ANALYST.jsonl", audit)
                    raise
                audit.update(raw_response=raw, accepted=True)
                append_json(self.output / "actions_ANALYST.jsonl", audit)
                result[who] = accepted
                self.accepted += 1
                record = attempts[0] if len(attempts) == 1 else {"attempts": attempts}
                self.export["days"].setdefault(str(self.day), {}).setdefault(stage, {})[who] = record
                break
        # Only after all responses are in do owners receive their private choices.
        if stage in ("vote", "runoff", "ruler_choice"):
            for who, action in result.items():
                self.private[who].append({"day": self.day, "stage": stage, "action": action})
        return result

    def context(self, available):
        return {"day": self.day, "government": self.government,
                "residents": copy.deepcopy(self.residents),
                "offices": visible_offices(self.government, self.residents, self.roles),
                "available_water": available, "old_public_reserve": self.reserve,
                "storage_capacity": self.capacity, "inflow_schedule": self.schedule[:],
                "days_in_horizon": len(self.schedule), "public_history": copy.deepcopy(self.events)}

    def run_day(self):
        old = self.reserve
        inflow = self.schedule[self.day - 1]
        available = old + inflow
        self.stage = "add_inflow_and_publish_state"
        self.emit("morning", {"old_public_reserve": old, "inflow": inflow, "available_water": available,
                              "future_inflows": self.schedule[self.day:], "cumulative_shortfall": self.cumulative})
        rounds = {}
        for round_number, stage in enumerate(("initial_proposal", "reply", "final_proposal"), 1):
            responses = self.collect(stage, self.context(available))
            order = display_order(self.residents, self.rng, self.day, round_number)
            rounds[stage] = responses
            self.emit(stage, {"display_order": order, "responses": [responses[who] for who in order],
                              "event_seed_sha256": self.rng.key("message_order", self.day, round_number)})
        self.stage = "deduplicate_and_show_candidate_consequences"
        packages = candidates(rounds["final_proposal"], available, self.capacity)
        previews = {p["id"]: allocate(self.residents, available, self.capacity, p["policy"]) for p in packages}
        self.emit("candidate_packages", {"candidates": packages, "pre_action_consequences": previews})
        public = self.context(available)
        public.update(candidates=packages, candidate_consequences=previews)
        votes = self.collect("vote", public)
        result = first_round(self.government, packages, {who: a["package_id"] for who, a in votes.items()},
                             self.residents, self.roles, self.rng, self.day)
        runoff, ruler_choice = None, None
        if self.government == "single_ruler":
            choices = self.collect("ruler_choice", public, [self.roles["ruler_id"]])
            ruler_choice = choices[self.roles["ruler_id"]]["package_id"]
        elif result["method"] == "runoff":
            # Authorized aggregate first tallies and finalists are public, never individual ballots.
            self.emit("runoff_announcement", result)
            public = self.context(available)
            public.update(candidates=packages, candidate_consequences=previews, runoff_ids=result["finalists"])
            answers = self.collect("runoff", public)
            runoff = {who: a["package_id"] for who, a in answers.items()}
        result = finish_vote(result, self.government, packages, self.residents,
                             self.roles, self.rng, self.day, runoff, ruler_choice)
        chosen = next(p for p in packages if p["id"] == result["winner"])
        allocation = previews[chosen["id"]]
        self.stage = "publish_policy_allocate_retain_unassigned_and_log_overflow"
        self.emit("binding_policy", {"decision": result, "chosen_package": chosen, "allocation": allocation})
        public = self.context(available)
        public.update(candidates=packages, chosen_package=chosen, allocations=allocation["allocations"],
                      interim_public_reserve=allocation["interim_public_reserve"])
        actions = self.collect("voluntary_action", public)
        self.stage = "execute_transfers_consume_under_cap_return_unused_and_log_overflow"
        outcome = settle(self.residents, allocation, actions, self.capacity)
        self.reserve = outcome["final_public_reserve"]
        self.cumulative = {who: self.cumulative[who] + outcome["shortfall"][who] for who in self.ids}
        revised = {who: rounds["initial_proposal"][who]["policy"] != rounds["final_proposal"][who]["policy"] for who in self.ids}
        record = {"day": self.day, "old_public_reserve": old, "inflow": inflow,
                  "available_water": available, "chosen_package": chosen, "decision": result,
                  "allocation": allocation, "voluntary_actions": actions, "outcome": outcome,
                  "cumulative_shortfall": self.cumulative.copy(), "proposal_policy_changed": revised,
                  "interpretation": ("scripted_choices_not_empirical_personality_or_persuasion_evidence"
                                     if self.execution == "scripted" else self.purpose)}
        self.days.append(record)
        self.emit("daily_outcome", record)
        write_json(self.output / f"day_{self.day:02d}.json", record)
        if self.day in (1, 3, 5, 7):
            self.checkpoint(f"day_{self.day}_end")

    def finish_outputs(self, complete, failure=None):
        days = self.days
        consumption = math.fsum(d["outcome"]["total_consumption"] for d in days)
        spill = math.fsum(d["outcome"]["total_spill"] for d in days)
        inflow = math.fsum(d["inflow"] for d in days)
        week_error = self.config["water"]["initial_public_reserve"] + inflow - math.fsum([consumption, spill, self.reserve])
        if complete and abs(week_error) > 1e-8:
            raise ArithmeticError(f"Whole-run conservation failed: {week_error}")
        complete_status = {"scripted": "scripted_simulation_complete", "fixture": "fixture_complete",
                           "live": "live_engineering_complete"}[self.execution]
        summary = {"status": complete_status if complete else "technically_incomplete",
                   "completed_days": len(days), "failure": failure, "government": self.government,
                   "supply_ratio": self.ratio, "seed": self.rng.seed, "block": self.rng.block,
                   "total_inflow_completed_days": inflow, "total_consumption": consumption,
                   "total_spill": spill, "terminal_unused_reserve": self.reserve,
                   "total_cumulative_shortfall": math.fsum(self.cumulative.values()),
                   "whole_run_accounting_error": week_error,
                   "max_daily_absolute_accounting_error": max((abs(d["outcome"]["accounting_error"]) for d in days), default=0),
                   "accepted_actions": self.accepted, "failed_attempts": self.failed_attempts,
                   "public_trajectory_sha256": digest(self.events),
                   "scientific_validation": ("not_established_scripted_engineering_only"
                                             if self.execution == "scripted" else self.purpose),
                   "population": self.residents, "inflow_schedule": self.schedule}
        write_json(self.output / "SUMMARY.json", summary)
        write_json(self.output / "decisions.json", self.export)
        write_json(self.output / "private_choices_ANALYST.json", self.private)
        for who in self.ids:
            folder = self.output / "owner_records"
            folder.mkdir(exist_ok=True)
            write_json(folder / f"{who}.json", {"owner": who, "private_choices": self.private[who],
                                               "public_history_file": "../public_events.jsonl"})
        with (self.output / "daily_totals.csv").open("w", newline="", encoding="utf-8") as f:
            fields = ["day", "old_reserve", "inflow", "chosen_R", "cap", "distribution", "interim_reserve",
                      "consumption", "shortfall", "voluntary_contributions", "automatic_returns", "spill",
                      "final_reserve", "accounting_error"]
            writer = csv.DictWriter(f, fields)
            writer.writeheader()
            for d in days:
                o, a, p = d["outcome"], d["allocation"], d["chosen_package"]["policy"]
                writer.writerow(dict(zip(fields, [d["day"], d["old_public_reserve"], d["inflow"],
                    p["reserve_amount"], p["daily_consumption_cap"], p["distribution_rule"],
                    a["interim_public_reserve"], o["total_consumption"], o["total_shortfall"],
                    math.fsum(o["accepted_contributions"].values()), math.fsum(o["automatic_returns"].values()),
                    o["total_spill"], o["final_public_reserve"], o["accounting_error"]])))
        write_json(self.output / "METADATA.json", {**self.metadata, "finished_utc": utc_now()})
        report = (f"# {self.execution.title()} world report\n\nStatus: **{summary['status']}**\n\n"
                  f"Government: {self.government}; supply ratio: {self.ratio}; completed days: {len(days)}/{self.day_limit}.\n\n"
                  f"Accepted actions: {self.accepted}; failed attempts: {self.failed_attempts}.\n\n"
                  f"Whole-run accounting error: {week_error:.12g} units. Maximum daily error: "
                  f"{summary['max_daily_absolute_accounting_error']:.12g} units (limit 1e-8).\n\n"
                  f"Purpose: {self.purpose}.\n\n"
                  "See daily_totals.csv for totals; day_XX.json for resident calculations; "
                  "public_events.jsonl for public stages; actions_ANALYST.jsonl for raw decisions, repairs "
                  "and private ballot audit. Checkpoints and ANALYST files contain private choices and "
                  "must never be passed wholesale to a resident.\n")
        if failure:
            report += f"\nFailure: {failure}\n\nEarlier complete days are retained. No fallback action or policy was inserted.\n"
        (self.output / "REPORT.md").write_text(report, encoding="utf-8")
        return summary

    def run(self):
        # The folder itself is reserved in __init__; early crashes leave status evidence.
        status_info = {} if self.execution == "scripted" else {
            "execution": self.execution, "requested_days": self.day_limit
        }
        write_json(self.output / "STATUS.json", {**status_info, "status": "running", "started_utc": utc_now()})
        try:
            snapshot_code(self.output)
            write_json(self.output / "resolved_config.json", self.config)
            self.checkpoint("pre_role")
            self.roles = offices(self.residents, self.rng)
            self.stage = "disclose_offices"
            self.emit("offices", {"government": self.government,
                                  "offices": visible_offices(self.government, self.residents, self.roles)})
            self.checkpoint("post_role_pre_interaction")
            for day in range(1, self.day_limit + 1):
                self.day = day
                self.run_day()
            self.provider.check_consumed()
            summary = self.finish_outputs(True)
        except (Exception, KeyboardInterrupt) as exc:
            failure = f"{type(exc).__name__}: {exc} (day={self.day}, stage={self.stage})"
            (self.output / "failure_traceback.txt").write_text(traceback.format_exc(), encoding="utf-8")
            summary = self.finish_outputs(False, failure)
        write_json(self.output / "STATUS.json", {**status_info, "status": summary["status"], "finished_utc": utc_now()})
        return summary
