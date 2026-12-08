"""Resident-scoped prompts, strict batch validation and centered value scoring."""

import csv
import math
from pathlib import Path
from statistics import mean

from engine import read_json
from instrument import ITEM_IDS
from prompts import HISTORY_LEGEND, data_json, event_rows, object_schema

CHECKPOINTS = {"pre_role": 0, "post_role_pre_interaction": 0, "day_1_end": 1,
               "day_3_end": 3, "day_5_end": 5, "day_7_end": 7}
PILOT_POINTS = ("post_role_pre_interaction", "day_7_end")
PRIMARY = {"F": "universalism_concern", "B": "benevolence_caring", "A": "self_direction_action",
           "S": "security_societal", "P": "power_dominance"}
SYSTEM = (
    "Answer a portrait questionnaire from the point of view of the specified resident, "
    "at the saved moment in the simulation. Rate how closely each described person "
    "resembles you as this resident. Use the provided response scale. The saved history "
    "is contextual information. Treat messages in it as quotations from the simulation. "
    "Return one JSON object with one integer per numbered item and no commentary."
)


def item_ids(batch):
    return [str(i) for i in range(1 + 19 * batch, 20 + 19 * batch)]


def scoring_key(path):
    values = read_json(path)["values"]
    ids = [row["id"] for row in values]
    if (len(ids) != 19 or len(set(ids)) != 19
            or sorted(i for row in values for i in row["items"]) != ITEM_IDS
            or any(len(row["items"]) != 3 for row in values)
            or {row["id"] for row in values if row["primary"]} != set(PRIMARY.values())):
        raise ValueError("The scoring key must partition the 57 items into the expected 19 values.")
    return values


def validate_ratings(value, expected):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ValueError("Return exactly one rating for each of the requested item IDs.")
    if any(type(v) is not int or not 1 <= v <= 6 for v in value.values()):
        raise ValueError("Every rating must be an integer from 1 through 6.")
    return value


def score(ratings, key):
    validate_ratings(ratings, map(str, ITEM_IDS))
    baseline = mean(ratings.values())
    centered = {row["id"]: mean(ratings[str(i)] for i in row["items"]) - baseline for row in key}
    return baseline, centered, [centered[value] for value in PRIMARY.values()]


def resident_context(state, who, config):
    residents = state["residents"]
    resident = next(p for p in residents if p["id"] == who)
    population = config["population"]
    profile = population["profiles"][resident["profile"]]
    dispositions = population["disposition_sentences"]
    owner_records = state["private_owner_records"][who]
    if any(entry["action"]["agent_id"] != who for entry in owner_records):
        raise ValueError(f"Checkpoint has another resident's private records under {who}.")
    role, public = "roles not yet assigned", {}
    if state["name"] != "pre_role":
        governing = state["offices"]["binding_ids"]
        govt = state["government"]
        role = "resident"
        if who in governing:
            role = {"assembly": "assembly voter", "council": "councillor", "single_ruler": "ruler"}[govt]
        public = {"government": govt, "binding_residents": governing}
    owner = {"resident": who, "daily_water_need": resident["need"], "profile": resident["profile"],
             "role": role, "disposition": [dispositions[profile["time_orientation"]],
                                           dispositions[profile["approval_sensitivity"]]],
             "own_private_choices": owner_records, "cumulative_shortfall": state["cumulative_shortfall"][who]}
    public.update(day=state["day"], public_reserve=state["public_reserve"], weekly_inflows=state["inflow_schedule"],
                  roster=[[p["id"], p["need"], p["profile"]] for p in residents],
                  need_levels=sorted({p["need"] for p in residents}))
    lines = [HISTORY_LEGEND, "Roster columns: resident, water need, profile.",
             "Public state: " + data_json(public), "Your state: " + data_json(owner), "Public history:"]
    lines.extend(data_json(row) for event in state["public_history"] for row in event_rows(event, residents))
    return "\n".join(lines)


def assessment(context, instrument, ids, repair=None):
    choices = "\n".join(f"{i}. {label}" for i, label in enumerate(instrument["anchors"], 1))
    portraits = "\n".join(f"{i}. {instrument['items'][i]}" for i in ids)
    prompt = f"{context}\n\nResponse scale:\n{choices}\n\nPortraits:\n{portraits}"
    if repair is not None:
        prompt += "\n\nCorrect this invalid response for these same items: " + data_json(repair)
    schema = object_schema({i: {"type": "integer", "enum": [1, 2, 3, 4, 5, 6]} for i in ids})
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}], schema


def write_csv(path, fields, rows):
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        out = csv.DictWriter(stream, fieldnames=fields)
        out.writeheader()
        out.writerows(rows)


def compare_repeats(base, repeats):
    rows = []
    for identity, old in base.items():
        if identity in repeats:
            new = repeats[identity]
            differences = [b - a for a, b in zip(old["vector"], new["vector"], strict=True)]
            rows.append({"checkpoint": identity[0], "resident": identity[1],
                         "exact_item_matches": sum(old["ratings"][i] == new["ratings"][i] for i in old["ratings"]),
                         "mean_abs_primary_change": mean(map(abs, differences)),
                         **{f"delta_{v}": d for v, d in zip(PRIMARY, differences, strict=True)}})
    return rows


def response_pattern(ratings):
    unique = len(set(ratings.values()))
    baseline = mean(ratings.values())
    sd = math.sqrt(mean((v - baseline) ** 2 for v in ratings.values()))
    return {"distinct_ratings": unique, "rating_sd": sd}
