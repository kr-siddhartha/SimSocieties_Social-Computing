
from collections import Counter
from itertools import product
import json
from math import isclose
from pathlib import Path
from statistics import mean
import sys

project = Path(__file__).resolve().parents[1] / "04_Main_Experiment" / "SimSocieties_HPC"
if sys.platform == "win32":
    project = Path('\\\\?\\' + str(project))
ext = project / "HPC_Water_Results_20261204_140428" / "water_extension"
base = project / "HPC_Results" / "Step_8_Experiment"
sys.path.insert(0, str(project / "Step_8_Experiment"))
import study_plan
import study_report

plan = study_plan.load_plan()
human, key = study_report.benchmark()
levels = (75,100,125)
govts = study_plan.GOVERNMENTS
metrics = ("distance_5_before","distance_5_day7","convergence_5","need_fraction","shortfall","shortfall_day4","reserve_day3","final_reserve","gift_water","spill")
values = tuple(study_report.PRIMARY.values())
completions = {}
runs = []
checkpoints = []
daily = []
stopped = []
for level in levels:
    main = (base if level == 75 else ext) / "results" / (str(level) if level != 75 else "") / "main"
    statuses = Counter()
    for frozen in study_plan.jobs(plan, "main"):
        job = {**frozen, "supply": level / 100}
        candidates = sorted((main/job["id"]).glob("full_*"))
        assert len(candidates)==1, (level, job["id"], candidates)
        folder = candidates[0]
        status = study_plan.read_json(folder / "PIPELINE_STATUS.json")
        statuses[status["status"]] += 1
        saved = study_plan.read_json(folder / "RUN_PLAN.json")
        assert all(job[k] == saved[k] for k in ("government","supply","seed","block"))
        if status["status"] != "full_complete":
            assert status["status"]=="stopped", status
            stopped.append((level,job["id"],status["reason"]))
            continue
        society, ck, days = study_report.summarize(folder, job, plan, human, key)
        assert isclose(society["need_fraction"], 1-society["shortfall"]/112,abs_tol=1e-12)
        assert isclose(society["shortfall"],sum(d["shortfall"] for d in days),abs_tol=1e-12)
        runs.append(society)
        checkpoints.extend(ck)
        daily.extend(days)
    completions[level] = dict(statuses)
    print(f"Audited {level}% {dict(statuses)}", flush=True)
saved75 = study_plan.read_json(base/"reports/main/summary.json")
assert saved75["benchmark_centered_means"] == human
check75 = {row["id"]: row for row in runs if row["supply"]==.75}
for row in saved75["societies"]:
    assert all(isclose(check75[row["id"]][metric], row[metric], abs_tol=1e-12) for metric in metrics)
blocks = sorted({row["block"] for row in runs})
index = {(round(row["supply"]*100),row["government"],row["block"]):row for row in runs}
def cell(l,g,subset):
    return [index[l,g,b] for b in subset if (l,g,b) in index]
complete = [b for b in blocks if all((l,g,b) in index for l,g in product(levels,govts))]
print("complete blocks", complete)
print("Failures:", *stopped, sep="\n")
def stat(rows,fields):
    return {field:round(mean(r[field] for r in rows),5) for field in fields}
def focus(rows):
    return (len(rows),sum(r["convergence_5"]>0 for r in rows),stat(rows,metrics))
for k, inclusion in (("ALL",blocks),("MATCHED",complete)):
    print(k, "cell averages")
    for l,g in product(levels,govts):
        print(l,g,focus(cell(l,g,inclusion)))
    print(k,"pooled means by level")
    for l in levels:
        sample = [r for g in govts for r in cell(l,g,inclusion)]
        print(l,focus(sample),stat(sample, [f"change_{value}" for value in values]+["convergence_14","convergence_19"]))
print("Primary 75% paired results")
for r in saved75["government_comparisons"]:
    if r["outcome"] in ("convergence_5","need_fraction","shortfall_day4"):
        print(r)
print("Higher supply paired comparisons, same four blocks")
for lo,hi in ((75,100),(100,125),(75,125)):
    for g in govts:
        for m in ("convergence_5","distance_5_day7","need_fraction"):
            ds=[index[hi,g,b][m]-index[lo,g,b][m] for b in complete]
            print(lo,hi,g,m, round(mean(ds),5), sum(d>0 for d in ds), [round(x,5) for x in ds])
print("Matched checkpoint gaps")
for l,g in product(levels,govts):
    pairs = [r for r in checkpoints if r["supply"]==l/100 and r["government"]==g and r["block"] in complete]
    print(l,g,[round(mean(r["distance_5"] for r in pairs if r["checkpoint"]==point),4) for point in study_report.CHECKPOINTS])
print("Matched daily extra water and unmet need")
for l in levels:
    table = [r for r in daily if r["supply"]==l/100 and r["block"] in complete]
    print(l,[(day,round(mean(r["inflow"] for r in table if r["day"]==day),2),round(mean(r["shortfall"] for r in table if r["day"]==day),2)) for day in range(1,8)])
print("Positive convergence runs", [(r["id"],r["supply"],round(r["convergence_5"],5)) for r in runs if r["convergence_5"]>0])
Path("main_verified.json").write_text(json.dumps({"completions":completions,"matched":complete,"societies":runs,"checkpoints":checkpoints,"daily_water":daily,"failures":stopped,"reference":human},indent=2),encoding="utf-8")

