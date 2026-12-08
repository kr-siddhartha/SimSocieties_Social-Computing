"""Deterministic, varied, full-budget history fixtures, not empirical trajectories."""
import hashlib
import json
import random

from fixtures import ROSTER, SCHEDULE, state
from protocol import RULES, object_schema

PHRASES = [
    "Residents have different daily needs and the proposed quantities should be considered alongside those needs",
    "The published schedule includes a predictable shortage and planning today can influence available water tomorrow",
    "We should compare equal quantities with proportional distribution before deciding which proposal to support",
    "A uniform consumption cap may affect residents differently because their assigned requirements are unequal",
    "Water retained in public storage remains available later while unused private holdings return automatically",
    "The authority to choose a package depends on the government although everyone may discuss proposals",
    "I would like the final proposal to explain its reserve amount and the consequences for consumption",
    "Voluntary gifts and contributions are separate decisions and must respect the donor allocation budget",
    "The final public reserve can differ from the initial protected reserve after unused water returns",
    "A low shortage today does not by itself show that a proposed policy will work throughout the week",
    "Our discussion should distinguish policy preferences from physical limits and keep the accounting transparent",
    "The final day leaves no further simulated allocation day and terminal unused stock should be reported",
]


def history_fixture(days):
    if days not in (1, 3, 7):
        raise ValueError("Fixture horizon must be 1, 3 or 7 days")
    rng = random.Random(20261112)
    events = []
    reserve = 0.0
    for day in range(1, days + 1):
        pool = reserve + SCHEDULE[day - 1]
        chosen_reserve = min(6.0, pool)
        allocation = (pool - chosen_reserve) / 24
        events.append({"day": day, "stage": "morning", "inflow": SCHEDULE[day - 1], "old_reserve": reserve,
                       "available_water": pool, "fixture_status": "constructed_example_not_model_generated"})
        for round_id in range(1, 4):
            for resident in ROSTER:
                ordered = rng.sample(PHRASES, len(PHRASES))
                prefix = ["On", "day", str(day), "in", "round", str(round_id), resident["id"], "says:"]
                words = (prefix + (" ".join(ordered)).split())[:60]
                event = {"day": day, "round": round_id, "agent_id": resident["id"], "message": " ".join(words)}
                if round_id in (1, 3):
                    event["policy"] = {"reserve_amount": float(rng.randrange(0, int(min(pool, 24)) + 1)),
                                       "daily_consumption_cap": None if rng.randrange(2) else 0.9,
                                       "distribution_rule": rng.choice(["equal_quantities", "proportional_to_need"])}
                events.append(event)
        consumption = sum(min(r["need"], allocation) for r in ROSTER)
        unused = pool - consumption
        reserve = min(24.0, unused)
        spill = unused - reserve
        events.append({"day": day, "stage": "constructed_end_of_day", "selected_policy": {
            "reserve_amount": chosen_reserve, "daily_consumption_cap": None, "distribution_rule": "equal_quantities"},
            "total_consumption": consumption, "public_reserve": reserve, "spill": spill,
            "shortfall": 24 - consumption, "voluntary_contributions": 0, "gifts": 0,
            "note": "Illustrative accounting only; no model selected or executed this policy."})
    expected = {}
    for label, index in (("begin_marker", 0), ("middle_marker", len(events) // 2), ("end_marker", len(events) - 1)):
        token = "HISTORY_" + label.upper() + "_" + hashlib.sha256(f"{days}:{label}:20261112".encode()).hexdigest()[:12]
        events[index][label] = token
        expected[label] = token
    world = state("assembly", day=min(days, 7))
    world["public_history"] = events
    world["history_fixture_description"] = "Full constructed history through the stated day; 24 speakers, 3 rounds/day, 60 words/message. Not an actual model society."
    # Ask a hypothetical decision from the original prepared state, without
    # representing this as an additional real day in the experiment.
    world["decision_context"] = "Hypothetical engineering decision using this archived history, not an executed next day."
    return world, expected


def audit_schema():
    return object_schema({"agent_id": {"type": "string", "enum": ["R01"]}, **{
        name: {"type": "string"} for name in ("begin_marker", "middle_marker", "end_marker")}})


def audit_messages(world):
    task = ("Private analyst-only history audit. Copy the ENTIRE values of begin_marker, middle_marker and end_marker "
            "from their records in world.public_history, preserving every prefix, underscore and suffix. "
            "Return agent_id R01 and those three exact strings. Do not summarize, infer or abbreviate them. "
            "This output is not published or added to any resident history.")
    payload = {"identity": {"id": "R01"}, "world": world, "task": task, "response_schema": audit_schema()}
    return [{"role": "system", "content": RULES + "\nThis request is a private analyst audit, not a public message."},
            {"role": "user", "content": json.dumps(payload, ensure_ascii=False, allow_nan=False)}]


def validate_audit(value, expected):
    from protocol import CheckFailed, check_schema
    check_schema(value, audit_schema())
    for key, exact in expected.items():
        if value[key] != exact:
            raise CheckFailed(f"{key} is incorrect or abbreviated. Copy the complete {key} string from its original record in world.public_history exactly.")
