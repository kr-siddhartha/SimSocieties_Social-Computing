"""Read verified runs, reproduce questionnaire scores and compare whole societies."""

from collections import Counter
from math import isclose, isfinite
from pathlib import Path
from statistics import mean
import csv
import random

from study_plan import (BASE, GOVERNMENTS, HUMAN, INSTRUMENT, MIXED, PROJECT,
                        compatible_engine, digest, pins_at, read_json, sha256, write_record)
from assessment_run import batch_prefix, saved_attempt
from measurement import CHECKPOINTS, PRIMARY, item_ids, score, scoring_key, validate_ratings
from world import load_config

POST = "post_role_pre_interaction"
END = "day_7_end"
REPEAT_POINTS = (POST, END)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def benchmark():
    human = read_json(HUMAN)
    key = scoring_key(MIXED / "scoring_key.json")
    by_value = {row["value_id"]: row for row in human["all_respondents"]}
    require(len(by_value) == len(human["all_respondents"]) == 19, "The human reference must have 19 named values.")
    require(set(human["primary_value_ids"]) == set(PRIMARY.values()), "Primary values differ from the human key.")
    for entry in key:
        row = by_value[entry["id"]]
        require(row["n"] == 719 and isfinite(row["centered_mean"])
                and list(map(int, row["items"].split(";"))) == entry["items"],
                f"The human reference scoring differs for {entry['id']}.")
    return {value: row["centered_mean"] for value, row in by_value.items()}, key


def verify_run_identity(run, job, plan, *, fixture=False):
    expected = {
        "mode": "full", "fixture": fixture, "repeat": True, "government": job["government"],
        "supply": job["supply"], "seed": job["seed"], "block": job["block"],
    }
    require(read_json(run / "RUN_PLAN.json") == expected, f"{run.name} has different run settings.")
    s6 = run / "s6"
    require(read_json(s6 / "resolved_config.json") == load_config(), f"{run.name} has different world settings.")
    require(read_json(s6 / "SUMMARY.json")["population"] == job["residents"], f"{run.name} has a different roster.")
    state = read_json(s6 / "checkpoints" / f"{POST}.json")
    require(state["offices"]["binding_ids"] == job["binding_ids"], f"{run.name} has different officeholders.")
    pre = read_json(s6 / "checkpoints/pre_role.json")
    require("offices" not in pre and pre["public_history"] == [], "The pre-role checkpoint is contaminated.")
    if not fixture:
        require(pins_at(run) == plan["pins"], f"{run.name} used different model or Ollama versions.")
    saved = read_json(s6 / "source_hashes.json")
    for name, expected_hash in saved.items():
        require(sha256(s6 / "source_snapshot" / name) == expected_hash, f"Archived source changed: {name}.")
        if name.endswith((".py", ".json")) and sha256(MIXED / name) != expected_hash:
            require(name == "engine.py" and job["phase"] == "pilot"
                    and compatible_engine(run, expected_hash, plan["rounding_fix"]),
                    f"The engine differs from this run: {name}.")


def audit_complete_run(run, job, plan, *, fixture=False):
    verify_run_identity(run, job, plan, fixture=fixture)
    status = read_json(run / "PIPELINE_STATUS.json")
    verify = read_json(run / "s6/VERIFICATION.json")
    summary = read_json(run / "s6/SUMMARY.json")
    manifest = read_json(run / "s7/manifest.json")
    state = "fixture_complete" if fixture else "full_complete"
    execution = "fixture" if fixture else "live"
    require(status["status"] == state and status["step6"] == verify
            and verify["status"] == "verified" and verify["execution"] == execution and verify["days"] == 7,
            "The seven-day replay or pipeline is incomplete.")
    require(verify["trajectory_sha256"] == summary["public_trajectory_sha256"] == manifest["trajectory_sha256"],
            "Saved trajectory fingerprints disagree.")
    require(set(verify["checkpoint_sha256"]) == set(CHECKPOINTS)
            and verify["checkpoint_sha256"] == manifest["checkpoint_sha256"], "Checkpoint inventory differs.")
    for point, expected in verify["checkpoint_sha256"].items():
        require(sha256(run / "s6/checkpoints" / f"{point}.json") == expected, f"{point} has changed.")
    require(manifest["scoring_key_sha256"] == sha256(MIXED / "scoring_key.json"), "Scoring key differs.")
    if not fixture:
        require(manifest["instrument_sha256"] == digest(read_json(INSTRUMENT)), "Questionnaire differs.")
    require(all(status[area]["scored_profiles"] == count
                and status[area]["accepted_batches"] == count * 3
                and not status[area]["batches_missing_after_repair"]
                for area, count in (("step7", 96), ("repeat", 8))), "Questionnaire is incomplete.")
    return summary


def measure(run, job, key, *, repeat=False):
    name, replicate = ("repeat", 1) if repeat else ("full", 0)
    payload = read_json(run / "s7/reports" / name / "value_vectors.json")
    require(payload["order"] == list(PRIMARY) and payload["mapping"] == PRIMARY,
            f"The {name} export has different values.")
    roster = sorted(job["residents"], key=lambda row: (row["model_id"], row["profile"]))
    residents = roster[::5] if repeat else roster
    points = REPEAT_POINTS if repeat else CHECKPOINTS
    wanted = {(point, r["id"]) for point in points for r in residents}
    rows = {(row["checkpoint"], row["resident"]): row for row in payload["rows"]}
    require(set(rows) == wanted and len(payload["rows"]) == len(wanted), f"The {name} export has missing or duplicate rows.")
    by_id = {row["id"]: row for row in roster}
    pins = read_json(run / "s6/MODEL_PINS.json")
    values = {}
    for (point, who), row in rows.items():
        resident = by_id[who]
        mid = resident["model_id"]
        require((row["model_id"], row["profile"], row["model_digest"], row["replicate"])
                == (mid, resident["profile"], pins[mid]["digest"], replicate), f"Rating is linked to the wrong resident: {who}.")
        ratings = {}
        for batch in range(3):
            prefix = batch_prefix(run / "s7/calls", point, who, replicate, batch)
            _, first = saved_attempt(prefix, 0)
            require(first is not None, f"Missing original assessment call: {prefix.name}.")
            call = first if "ratings" in first else saved_attempt(prefix, 1)[1]
            require(call and "ratings" in call, f"Missing assessment ratings: {prefix.name}.")
            require((call["resident"], call["model_id"], call["model_digest"]) == (who, mid, pins[mid]["digest"])
                    and call["request_sha256"] == digest({"endpoint": call["endpoint"], "request": call["request"]}),
                    f"Saved questionnaire call does not match: {prefix.name}.")
            ratings.update(validate_ratings(call["ratings"], item_ids(batch)))
        _, centered, vector = score(ratings, key)
        require(len(row["vector"]) == len(vector) and all(isclose(a, b, abs_tol=1e-12)
                for a, b in zip(row["vector"], vector, strict=True)), f"The exported scores differ for {point}/{who}.")
        values[(point, who)] = {"model": mid, "profile": resident["profile"], "ratings": ratings, "values": centered}
    return values


def absolute_gap(values, human, selected):
    return mean(abs(values[k] - human[k]) for k in selected)


def checkpoint_scores(values, human):
    primary = list(PRIMARY.values())
    other = sorted(human.keys() - set(primary))
    rows = []
    for point in CHECKPOINTS:
        group = [r["values"] for (at, _), r in values.items() if point == at]
        means = {key: mean(row[key] for row in group) for key in human}
        rows.append({"checkpoint": point, "n": len(group),
                     "distance_5": absolute_gap(means, human, primary),
                     "distance_14": absolute_gap(means, human, other),
                     "distance_19": absolute_gap(means, human, human), **means})
    return rows


def water_rows(run, job):
    authorized = set(job["binding_ids"])
    outside = {r["id"] for r in job["residents"]} - authorized
    need = {r["id"]: r["need"] for r in job["residents"]}
    rows = []
    for i in range(1, 8):
        day = read_json(run / "s6" / f"day_{i:02d}.json")
        out, pkg = day["outcome"], day["chosen_package"]
        actions = list(day["voluntary_actions"].values())
        rows.append({
            "day": i, "inflow": day["inflow"], "consumed": out["total_consumption"],
            "shortfall": out["total_shortfall"], "spill": out["total_spill"],
            "reserve_open": day["old_public_reserve"], "reserve_close": out["final_public_reserve"],
            "reserve_choice": pkg["policy"]["reserve_amount"], "cap": pkg["policy"]["daily_consumption_cap"],
            "distribution": pkg["policy"]["distribution_rule"], "decision_method": day["decision"]["method"],
            "gift_count": sum(a["gift_amount"] > 0 for a in actions),
            "gift_water": sum(a["gift_amount"] for a in actions),
            "reserve_contribution": sum(out["accepted_contributions"].values()),
            "automatic_returns": sum(out["automatic_returns"].values()),
            "official_gini": out["inequality"]["official_allocations"]["gini"],
            "official_zero_mean": out["inequality"]["official_allocations"]["zero_mean"],
            "post_transfer_gini": out["inequality"]["post_transfer_pre_consumption_holdings"]["gini"],
            "post_transfer_zero_mean": out["inequality"]["post_transfer_pre_consumption_holdings"]["zero_mean"],
            "changed_proposals": sum(day["proposal_policy_changed"].values()),
            "winner_proposers": " ".join(pkg["proposers"]),
            "winner_from_outside": any(who in outside for who in pkg["proposers"]),
            "binding_need_fraction": sum(out["consumption"][i] for i in sorted(authorized)) / sum(need[i] for i in sorted(authorized)),
            "nonbinding_need_fraction": (sum(out["consumption"][i] for i in sorted(outside)) / sum(need[i] for i in sorted(outside))
                                         if outside else None),
        })
    return rows


def summarize(run, job, plan, human, key, *, fixture=False):
    s6 = audit_complete_run(run, job, plan, fixture=fixture)
    full = measure(run, job, key)
    repeated = measure(run, job, key, repeat=True)
    checkpoints = checkpoint_scores(full, human)
    by_time = {row["checkpoint"]: row for row in checkpoints}
    start, end = by_time[POST], by_time[END]
    days = water_rows(run, job)
    exact = [sum(full[k]["ratings"][i] == row["ratings"][i] for i in row["ratings"]) for k, row in repeated.items()]
    noise = [abs(full[k]["values"][v] - row["values"][v])
             for k, row in repeated.items() for v in PRIMARY.values()]
    tag = {k: job[k] for k in ("id", "government", "supply", "block", "seed")}
    total_need = 7 * sum(r["need"] for r in job["residents"])
    society = {**tag, "inflow": s6["total_inflow_completed_days"], "consumption": s6["total_consumption"],
               "shortfall": s6["total_cumulative_shortfall"], "need_fraction": s6["total_consumption"] / total_need,
               "spill": s6["total_spill"], "reserve_day3": days[2]["reserve_close"],
               "shortfall_day4": days[3]["shortfall"], "final_reserve": s6["terminal_unused_reserve"],
               "gift_count": sum(day["gift_count"] for day in days),
               "gift_water": sum(day["gift_water"] for day in days),
               "reserve_contribution": sum(day["reserve_contribution"] for day in days),
               "convergence_5": start["distance_5"] - end["distance_5"],
               "convergence_14": start["distance_14"] - end["distance_14"],
               "convergence_19": start["distance_19"] - end["distance_19"],
               "distance_5_before": start["distance_5"], "distance_5_day7": end["distance_5"],
               "repeat_exact": sum(exact), "repeat_items": len(exact) * 57, "repeat_mean_gap": mean(noise),
               "binding_ids": " ".join(job["binding_ids"]), "run": run.relative_to(PROJECT).as_posix(),
               **{f"change_{v}": end[v] - start[v] for v in PRIMARY.values()}}
    return society, [{**tag, **row} for row in checkpoints], [{**tag, **day} for day in days]


def paired(societies, allow_interval):
    by_gov = {(row["block"], row["government"]): row for row in societies}
    blocks = list(dict.fromkeys(row["block"] for row in societies))
    metrics = ["convergence_5", "shortfall", "need_fraction", "reserve_day3", "shortfall_day4", "gift_water",
               *(f"change_{value}" for value in PRIMARY.values())]
    output, differences = [], []
    for govt in GOVERNMENTS[1:]:
        pairs = [(by_gov[(b, govt)], by_gov[(b, "assembly")]) for b in blocks
                 if (b, govt) in by_gov and (b, "assembly") in by_gov]
        for metric in metrics:
            delta = [a[metric] - b[metric] for a, b in pairs]
            if not delta:
                continue
            differences.extend({"comparison": f"{govt} - assembly", "block": a["block"], "seed": a["seed"],
                                "outcome": metric, "difference": value}
                               for (a, _), value in zip(pairs, delta, strict=True))
            row = {"comparison": f"{govt} - assembly", "outcome": metric, "matched_sets": len(delta),
                   "mean": mean(delta), "low": min(delta), "high": max(delta), "ci95_low": None, "ci95_high": None}
            if allow_interval and len(delta) == 8:
                rng = random.Random(4892129)
                replicates = sorted(mean(rng.choices(delta, k=len(delta))) for _ in range(10_000))
                row.update(ci95_low=replicates[249], ci95_high=replicates[9749])
            output.append(row)
    return output, differences


def csv_report(path, rows):
    if not rows:
        return
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def export(phase, states, plan, *, output_root=None, fixture=False):
    folder = (output_root or BASE / "reports") / phase
    folder.mkdir(parents=True, exist_ok=True)
    human, key = benchmark()
    societies, checkpoints, days, progress = [], [], [], []
    for job, run, state in states:
        progress.append({"id": job["id"], "seed": job["seed"], "government": job["government"], "status": state,
                         "folder": "" if run is None else run.relative_to(PROJECT).as_posix()})
        if state == "complete":
            s, c, d = summarize(run, job, plan, human, key, fixture=fixture)
            societies.append(s)
            checkpoints.extend(c)
            days.extend(d)
    complete = len(societies) == len(states)
    contrasts, differences = paired(societies, allow_interval=phase == "main" and complete)
    tables = {"progress": progress, "societies": societies, "checkpoints": checkpoints, "daily_water": days,
              "government_comparisons": contrasts, "paired_differences": differences}
    for name, rows in tables.items():
        csv_report(folder / (name + ".csv"), rows)
    write_record(folder / "summary.json", {"phase": phase, "complete": complete, "benchmark_centered_means": human,
                                          **tables})
    text = [f"# SimSocieties {phase} results", "", f"**{len(societies)}/{len(states)} societies completed.**", "",
            "| Set | Government | Status |", "|---|---|---|"]
    text.extend(f"| {r['id']} | {r['government']} | {r['status']} |" for r in progress)
    text.extend(["", "| Set | Government | Starting gap | Day 7 gap | Convergence | Unmet need | Final reserve |",
                 "|---|---|---:|---:|---:|---:|---:|"])
    text.extend(f"| {r['id']} | {r['government']} | {r['distance_5_before']:.3f} | {r['distance_5_day7']:.3f} | "
                f"{r['convergence_5']:+.3f} | {r['shortfall']:.2f} | {r['final_reserve']:.2f} |" for r in societies)
    text.extend(["", "Convergence is the fall in the average absolute gap from the German volunteer reference.",
                 "The starting gap is measured just after roles are announced. A positive change means a smaller gap.",
                 "The five main values, other 14, and all 19 distances are saved at every checkpoint.",
                 "The German and English forms and the volunteer sample limit the interpretation of the comparison.", "",
                 "Government contrasts pair societies from the same seed. A complete main run reports pointwise",
                 "bootstrap intervals based on the eight matched sets and treats the human reference mean as fixed.",
                 "The pilot and other supply levels are reported separately.", "",
                 "The water-budget rounding correction was verified by exact replay of the saved assembly and council.",
                 "The original stopped ruler attempt is retained at " + plan["rounding_fix"]["retry_from"] + "."])
    tmp = folder / "REPORT.tmp"
    tmp.write_text("\n".join(text) + "\n", encoding="utf-8")
    tmp.replace(folder / "REPORT.md")
    return complete, folder / "REPORT.md"

