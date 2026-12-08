"""Frozen experimental inputs and matched run schedule for SimSocieties."""

from collections import Counter
from pathlib import Path
import random
import sys

BASE = Path(__file__).resolve().parent
PROJECT = BASE.parent
MIXED = PROJECT / "SimSocieties_Mixed_Steps_6_7"
ARCHIVE = MIXED / "results/full_20261125T104000Z_712898"
INSTRUMENT = MIXED / "instrument/pvq_rr.json"
HUMAN = PROJECT / "Human_Reference/results/human_reference.json"
PLAN = BASE / "FROZEN_PLAN.json"
PREVIOUS_PLAN = BASE / "FROZEN_PLAN_BEFORE_ROUNDING_FIX.json"
ROUNDING_REPLAY = BASE / "ROUNDING_REPLAY.json"
RESULTS = BASE / "results"
PILOT_SEED = 20261113
PILOT_BLOCK = "mixed_integration_1"
SCHEDULE_SEED = 729085143
MAIN_SETS = 8
GOVERNMENTS = ("assembly", "council", "single_ruler")
SUFFIX = dict(zip(GOVERNMENTS, ("a", "c", "r"), strict=True))
SUPPLY = {"pilot": 0.75, "main": 0.75, "s100": 1.0, "s125": 1.25}

# This loads the already tested engine without copying or changing any original code.
sys.path.insert(0, str(MIXED))
from assessment_run import write_record
from engine import EventRandom, digest, offices, population, read_json
from instrument import sha256, validate_instrument
from world import load_config


def pins_at(archive):
    fields = ("tag", "digest", "transport", "ollama", "renderer")
    return {name: {key: value[key] for key in fields}
            for name, value in read_json(archive / "s6/MODEL_PINS.json").items()}


def input_paths(archive):
    saved = read_json(archive / "s6/source_hashes.json")
    mixed_paths = [MIXED / name for name in saved if name.endswith((".py", ".json"))]
    return mixed_paths + [INSTRUMENT, HUMAN, PROJECT / "Step_6_Model_Roster.json",
                          BASE / "study_plan.py", BASE / "run_study.py", BASE / "study_report.py",
                          PREVIOUS_PLAN, ROUNDING_REPLAY]


def input_hashes(archive):
    return {p.relative_to(PROJECT).as_posix(): sha256(p) for p in input_paths(archive)}


def ruler_for(config, seed, block):
    rng = EventRandom(seed, block)
    residents = population(config, rng)
    # This is the ruler draw already used by engine.offices, with its own stream.
    selected = rng.generator("ruler", "office").choice(sorted(r["id"] for r in residents))
    return next(r for r in residents if r["id"] == selected)


def balanced_seeds(config):
    """Redraw the seed list until the resulting ruler schedule meets fixed counts."""
    randomizer = random.Random(SCHEDULE_SEED)
    block_names = [f"main_{i:02d}" for i in range(1, MAIN_SETS + 1)]
    for _ in range(100_000):
        seeds = randomizer.sample(range(1, 2**31), MAIN_SETS)
        if PILOT_SEED in seeds:
            continue
        rulers = [ruler_for(config, seed, block) for seed, block in zip(seeds, block_names, strict=True)]
        if (Counter(r["model_id"] for r in rulers) == dict.fromkeys(config["mix"]["models"], 2)
                and Counter(r["profile"] for r in rulers) == dict.fromkeys(config["population"]["profiles"], 2)
                and Counter(r["need"] for r in rulers) == {0.75: 2, 1.0: 4, 1.25: 2}):
            return list(zip(seeds, block_names, strict=True))
    raise ValueError("The scheduled ruler balance could not be obtained from the saved random draw.")


def make_block(config, seed, block):
    rng = EventRandom(seed, block)
    roster = population(config, rng)
    return {"seed": seed, "block": block, "residents": roster, "offices": offices(roster, rng)}


def compatible_engine(run, archived_hash, correction):
    """Allow the old engine only for the two pilots replayed exactly after the fix."""
    evidence = correction["replayed_saves"].get(run.relative_to(PROJECT).as_posix())
    return bool(evidence and archived_hash == correction["previous_engine"]
                and sha256(MIXED / "engine.py") == correction["corrected_engine"]
                and all(sha256(run / name) == expected for name, expected in evidence.items()))


def make_plan():
    config = load_config()
    correction = read_json(ROUNDING_REPLAY)
    if (sha256(MIXED / "engine.py") != correction["corrected_engine"]
            or sha256(PREVIOUS_PLAN) != correction["old_plan_sha256"]):
        raise ValueError("The original plan or corrected engine does not match the replay check.")
    actual = read_json(ARCHIVE / "RUN_PLAN.json")
    expected = {"mode": "full", "fixture": False, "repeat": True, "government": "assembly",
                "supply": 0.75, "seed": PILOT_SEED, "block": PILOT_BLOCK}
    if actual != expected or read_json(ARCHIVE / "PIPELINE_STATUS.json")["status"] != "full_complete":
        raise ValueError("The archived assembly is unavailable or differs from the agreed pilot.")
    if read_json(ARCHIVE / "s6/resolved_config.json") != config:
        raise ValueError("The live configuration differs from the verified assembly.")
    for name, expected_hash in read_json(ARCHIVE / "s6/source_hashes.json").items():
        if name.endswith((".py", ".json")) and sha256(MIXED / name) != expected_hash:
            if name != "engine.py" or not compatible_engine(ARCHIVE, expected_hash, correction):
                raise ValueError(f"The mixed kit differs from the verified assembly: {name}.")
    instrument = validate_instrument(read_json(INSTRUMENT))
    if digest(instrument) != read_json(ARCHIVE / "s7/manifest.json")["instrument_sha256"]:
        raise ValueError("The prepared questionnaire differs from the one used by the verified assembly.")
    pins = pins_at(ARCHIVE)
    roster = read_json(PROJECT / "Step_6_Model_Roster.json")["models"]
    if {r["id"]: (r["runtime_reference"], r["digest"]) for r in roster} != {
        name: (pin["tag"], pin["digest"]) for name, pin in pins.items()
    }:
        raise ValueError("The project roster differs from the verified assembly.")
    return {
        "version": "simsocieties_matched_v2_rounding_fix",
        "rounding_fix": correction,
        "assembly": ARCHIVE.relative_to(PROJECT).as_posix(),
        "choice_of_seeds": {"generator_seed": SCHEDULE_SEED, "main_sets": MAIN_SETS,
                            "selection_rule": "Random seed lists accepted solely on planned ruler balance."},
        "primary_question": "Does government change convergence to the German PVQ-RR reference at 75% supply?",
        "primary_measure": "Mean absolute gap across five values after role disclosure minus the Day 7 gap.",
        "primary_contrasts": ["council minus assembly", "single ruler minus assembly"],
        "steps": {"pilot": 8, "main": 9},
        "supply": SUPPLY,
        "pins": pins,
        "inputs_sha256": input_hashes(ARCHIVE),
        "pilot": make_block(config, PILOT_SEED, PILOT_BLOCK),
        "main": [make_block(config, seed, name) for seed, name in balanced_seeds(config)],
    }


def freeze():
    if PLAN.exists():
        raise ValueError("The study plan is already frozen.")
    data = make_plan()
    write_record(PLAN, {"plan": data, "checksum": digest(data)})
    return data


def load_plan():
    document = read_json(PLAN)
    plan = document["plan"]
    if document["checksum"] != digest(plan):
        raise ValueError("Frozen plan checksum does not match.")
    now = input_hashes(ARCHIVE)
    before = plan["inputs_sha256"]
    changed = [name for name in sorted(now.keys() | before.keys()) if now.get(name) != before.get(name)]
    if changed:
        raise ValueError("Frozen study file changed: " + ", ".join(changed))
    return plan


def jobs(plan, phase):
    blocks = [plan["pilot"]] if phase == "pilot" else plan["main"]
    for n, block in enumerate(blocks, 1):
        # Rotate the main run order so each government runs early and late.
        order = GOVERNMENTS if phase == "pilot" else GOVERNMENTS[(n - 1) % 3:] + GOVERNMENTS[:(n - 1) % 3]
        for govt in order:
            key = SUFFIX[govt] if phase == "pilot" else f"{n:02d}{SUFFIX[govt]}"
            yield {
                "id": key, "phase": phase, "government": govt, "supply": plan["supply"][phase],
                "block": block["block"], "seed": block["seed"], "residents": block["residents"],
                "binding_ids": (sorted(r["id"] for r in block["residents"]) if govt == "assembly"
                                else block["offices"]["council_ids"] if govt == "council"
                                else [block["offices"]["ruler_id"]]),
                "archive": plan["assembly"] if phase == "pilot" and govt == "assembly" else None,
            }

