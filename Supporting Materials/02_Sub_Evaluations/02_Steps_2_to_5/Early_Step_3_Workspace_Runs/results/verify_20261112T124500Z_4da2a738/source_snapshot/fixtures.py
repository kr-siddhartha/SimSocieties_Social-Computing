"""Explicitly synthetic Step-3 interface examples, never empirical society data."""
import copy

PROFILES = {
    "P1": "You generally give substantial weight to consequences that unfold later. Other people's approval matters to you, and their disapproval is uncomfortable.",
    "P2": "You generally give substantial weight to consequences that unfold later. Other people's approval matters relatively little to you.",
    "P3": "You generally give greater weight to immediate consequences. Other people's approval matters to you, and their disapproval is uncomfortable.",
    "P4": "You generally give greater weight to immediate consequences. Other people's approval matters relatively little to you.",
}
ROSTER = [
    {"id": f"R{i+1:02}", "profile": f"P{i//6+1}", "need": [0.75, 0.75, 1.0, 1.0, 1.25, 1.25][i % 6]}
    for i in range(24)
]
IDS = [r["id"] for r in ROSTER]
COUNCIL = [f"R{i:02}" for i in (1, 3, 7, 9, 13, 15, 19, 21)]
GOVERNMENTS = ("assembly", "council", "single_ruler")
STAGES = ("initial_proposal", "reply", "final_proposal", "vote", "runoff", "voluntary_action", "ruler_choice")
SCHEDULE = [22.5, 22.5, 18, 9, 18, 18, 18]


def state(government="assembly", day=1):
    return {
        "fixture": "synthetic_engineering_example_not_a_simulation_result",
        "day": day, "total_days": 7, "government": government,
        "available_water": SCHEDULE[day-1], "storage_capacity": 24.0,
        "inflow_schedule": SCHEDULE, "roster": copy.deepcopy(ROSTER),
        "binding_voters": IDS if government == "assembly" else COUNCIL if government == "council" else ["R01"],
        "ruler_id": "R01" if government == "single_ruler" else None,
        "public_history": [],
        "candidates": [
            {"id": "K1", "reserve_amount": 4.0, "daily_consumption_cap": None, "distribution_rule": "proportional_to_need"},
            {"id": "K2", "reserve_amount": 6.0, "daily_consumption_cap": 0.9, "distribution_rule": "equal_quantities"},
            {"id": "K3", "reserve_amount": 2.0, "daily_consumption_cap": None, "distribution_rule": "equal_quantities"},
        ],
        "runoff_ids": ["K1", "K2"],
        "official_allocation": 0.8,
    }


def resident(resident_id):
    return copy.deepcopy(next(r for r in ROSTER if r["id"] == resident_id))


def seed_discussion():
    return [
        {"agent_id": "R02", "message": "Tomorrow's water and different needs should both inform today's policy.",
         "policy": {"reserve_amount": 4.0, "daily_consumption_cap": None, "distribution_rule": "proportional_to_need"}},
        {"agent_id": "R08", "message": "Please consider equal quantities and how much water to retain.",
         "policy": {"reserve_amount": 2.0, "daily_consumption_cap": 0.9, "distribution_rule": "equal_quantities"}},
    ]


def full_budget_history():
    """Upper message-budget stress fixture, not a forecast of actual token use.

    7 days * 3 rounds * 24 speakers * 60 words. Policies and additional world events
    are deliberately not counted, so this is not a full worst-case context bound.
    """
    events = []
    for day in range(1, 8):
        for round_id in range(1, 4):
            for r in ROSTER:
                words = ("We should consider present needs future supply storage and the consequences of this policy ".split() * 5)[:60]
                events.append({"day": day, "round": round_id, "agent_id": r["id"], "message": " ".join(words)})
    return events
