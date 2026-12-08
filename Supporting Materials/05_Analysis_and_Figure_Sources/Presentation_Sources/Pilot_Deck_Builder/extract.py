
import json
from pathlib import Path
import tarfile
from math import isclose

source = Path("C:/Users/Anvay 4/iCloudDrive/Desktop/Social Computing/SimSocieties_New_Version/Step_8_Experiment/reports/pilot/summary.json")
pilot = {"75": json.loads(source.read_text(encoding="utf-8"))}
with tarfile.open("C:/Siddhartha_Garvit_Social Computing/SimSocieties_HPC/water-pilot-reports.tar.gz", "r:gz") as archive:
    for level in ("100", "125"):
        with archive.extractfile(f"{level}/pilot/summary.json") as data:
            pilot[level] = json.load(data)

for level, summary in pilot.items():
    assert summary["complete"]
    assert summary["benchmark_centered_means"] == pilot["75"]["benchmark_centered_means"]
    assert len(summary["societies"]) == 3 and len(summary["checkpoints"]) == 18 and len(summary["daily_water"]) == 21
    assert all(row["seed"] == 20261113 and isclose(row["supply"], int(level)/100) for row in summary["societies"])
    assert all(row["n"] == 16 for row in summary["checkpoints"])
    for row in summary["societies"]:
        assert isclose(row["distance_5_before"] - row["distance_5_day7"], row["convergence_5"])
        water = [w for w in summary["daily_water"] if w["government"] == row["government"]]
        assert len(water) == 7 and isclose(sum(w["shortfall"] for w in water), row["shortfall"], abs_tol=1e-10)
Path("pilot.json").write_text(json.dumps(pilot), encoding="utf-8")

