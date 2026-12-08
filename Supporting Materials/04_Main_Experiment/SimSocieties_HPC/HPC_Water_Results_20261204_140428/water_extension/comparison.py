"""Compare the three main runs by matching each government's eight seeds."""

from itertools import combinations
import math
import random
from statistics import mean

from study_plan import GOVERNMENTS, read_json
from study_report import csv_report

OUTCOMES = {
    "distance_5_day7": ("Day 7 five-value gap", 1),
    "convergence_5": ("Five-value convergence", 1),
    "convergence_14": ("Convergence on the other 14 values", 1),
    "convergence_19": ("All 19 values convergence", 1),
    "shortfall": ("Seven-day unmet need", 1),
    "need_fraction": ("Need met (%)", 100),
    "shortfall_day4": ("Day 4 unmet need", 1),
    "reserve_day3": ("Day 3 closing reserve", 1),
    "final_reserve": ("Day 7 closing reserve", 1),
    "gift_water": ("Water given as gifts", 1),
}
PRIMARY = ("convergence_5", "shortfall", "need_fraction", "shortfall_day4")


def verify_report(path, schedule):
    if not path.is_file():
        raise ValueError(f"Generate the complete main report first: {path}")
    data = read_json(path)
    fields = ("id", "government", "block", "seed", "supply")
    expected = {tuple(job[field] for field in fields) for job in schedule}
    progress_fields = ("id", "government", "seed")
    expected_progress = {tuple(job[field] for field in progress_fields) for job in schedule}
    completed = {tuple(row[field] for field in progress_fields) for row in data["progress"] if row["status"] == "complete"}
    actual = {tuple(row[field] for field in fields) for row in data["societies"]}
    if (data["phase"] != "main" or data["complete"] is not True or len(expected) != 24
            or len(data["societies"]) != 24 or len(data["progress"]) != 24 or actual != expected or completed != expected_progress):
        raise ValueError(f"Expected 24 verified main societies with matching seed, government and water level in {path}")
    for row in data["societies"]:
        if not all(math.isfinite(row[metric]) for metric in OUTCOMES):
            raise ValueError(f"Invalid outcome in {path}: {row['id']}")
    return data


def interval(values):
    rng = random.Random(4892129)
    samples = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10_000))
    return samples[249], samples[9749]


def paired_rows(index, levels, blocks):
    paired, differences = [], []
    for low, high in combinations(levels, 2):
        for government in GOVERNMENTS:
            for outcome, (_, multiplier) in OUTCOMES.items():
                for kind in ("within_government", "government_vs_assembly"):
                    if kind == "government_vs_assembly" and (government == "assembly" or outcome not in PRIMARY):
                        continue
                    values = []
                    for block in blocks:
                        lower = index[low, government, block]
                        upper = index[high, government, block]
                        delta = upper[outcome] - lower[outcome]
                        if kind == "government_vs_assembly":
                            delta -= index[high, "assembly", block][outcome] - index[low, "assembly", block][outcome]
                        values.append(delta * multiplier)
                        differences.append({"kind": kind, "low_supply": low, "high_supply": high, "government": government,
                                            "outcome": outcome, "block": block, "seed": lower["seed"], "difference": values[-1]})
                    bottom, top = interval(values)
                    paired.append({"kind": kind, "low_supply": low, "high_supply": high, "government": government,
                                   "outcome": outcome, "matched_sets": len(values), "mean": mean(values),
                                   "ci95_low": bottom, "ci95_high": top})
    return paired, differences


def export_comparison(paths, schedules, folder):
    levels = list(paths)
    data = {level: verify_report(path, schedules[level]) for level, path in paths.items()}
    reference = data[levels[0]]["benchmark_centered_means"]
    if any(data[level]["benchmark_centered_means"] != reference for level in levels):
        raise ValueError("The human reference differs between the supply reports.")
    blocks = list(dict.fromkeys(job["block"] for job in schedules[levels[0]]))
    if len(blocks) != 8:
        raise ValueError("Expected eight matched main seeds.")
    index = {(level, row["government"], row["block"]): row
             for level, report in data.items() for row in report["societies"]}
    averages = []
    for level in levels:
        for government in GOVERNMENTS:
            rows = [index[level, government, block] for block in blocks]
            averages.append({"supply": level, "government": government, "societies": len(rows),
                             **{metric: mean(row[metric] for row in rows) * multiplier
                                for metric, (_, multiplier) in OUTCOMES.items()}})
    paired, differences = paired_rows(index, levels, blocks)
    folder.mkdir(parents=True, exist_ok=True)
    csv_report(folder / "condition_means.csv", averages)
    csv_report(folder / "matched_supply_comparisons.csv", paired)
    csv_report(folder / "matched_seed_differences.csv", differences)
    text = ["# SimSocieties across water supply levels", "", "**72/72 main societies verified in the saved reports.**",
            "", "Each of the eight seeds has all three governments at all three water levels.",
            "Pilot runs are reported with their own water level.", "",
            "| Supply | Government | Day 7 gap | Five-value convergence | Need met | Unmet need | Day 4 unmet need |",
            "|---|---|---:|---:|---:|---:|---:|"]
    text.extend(f"| {r['supply']}% | {r['government']} | {r['distance_5_day7']:.3f} | {r['convergence_5']:+.3f} | "
                f"{r['need_fraction']:.1f}% | {r['shortfall']:.2f} | {r['shortfall_day4']:.2f} |" for r in averages)
    text.extend(["", "Positive convergence means a smaller gap from the German volunteer reference by Day 7.",
                 "The comparison files report high supply minus low supply. Differences in need met use percentage points.",
                 "Rows marked government_vs_assembly show how the gap between that government and assembly changes with supply.",
                 "The 95% intervals resample the same eight seeds together for each comparison, and are pointwise.",
                 "The reference mean is treated as fixed. The sample and questionnaire language limit interpretation.", ""])
    temp = folder / "REPORT.tmp"
    temp.write_text("\n".join(text), encoding="utf-8")
    report = folder / "REPORT.md"
    temp.replace(report)
    return report
