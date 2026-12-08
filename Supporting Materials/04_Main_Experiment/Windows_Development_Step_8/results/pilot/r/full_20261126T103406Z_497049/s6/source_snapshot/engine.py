"""Pure water/governance rules. Standard library only; no model calls."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import random
from collections import Counter
from itertools import combinations, product
from pathlib import Path

TOL = 1e-8
RULES = ("equal_quantities", "proportional_to_need")
GOVERNMENTS = ("assembly", "council", "single_ruler")
REFERENCE_HASHES = {
    "Workplan.png": "3f15029d2278ef7fb2135dc04becc2c97b5d9da52f86b4e65f64e3b25af1fe9a",
    "Step_2_Exact_Rules_v0_3.md": "8ad694c08dfc61f761272c71212733898fac03c428ba93dcd1751c304882d3db",
    "pilot_config_v0_3.json": "cc31ceb0a9e2d82139acd5bafa46c9a1cf59d22f0e30a7ed3e75e6ea069ad4e1",
}


class InvalidAction(ValueError):
    """A supplied decision is invalid; never substitute a default action."""


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def read_json(path):
    def pairs(items):
        obj = {}
        for key, value in items:
            if key in obj:
                raise InvalidAction(f"Duplicate JSON key: {key}")
            obj[key] = value
        return obj

    def bad(value):
        raise InvalidAction(f"Non-finite JSON constant: {value}")

    return json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      object_pairs_hook=pairs, parse_constant=bad)


def check_references(project_root):
    """Refuse unreviewed source changes; never rewrite originals or snapshots."""
    root = Path(project_root)
    local = Path(__file__).resolve().parent / "reference"
    for name, expected in REFERENCE_HASHES.items():
        for path in (local / name, root / name):
            if not path.is_file():
                raise ValueError(f"Missing reference: {path}")
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != expected:
                raise ValueError(f"Reference changed: {path}. Review rules before updating this kit.")
    return read_json(local / "pilot_config_v0_3.json")


def number(value, label):
    try:
        valid = type(value) in (int, float) and math.isfinite(value) and value >= 0
    except OverflowError:
        valid = False
    if not valid:
        raise InvalidAction(f"{label} must be a finite nonnegative number, not a boolean")
    return value


def exact_fields(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise InvalidAction(f"Required fields exactly: {sorted(keys)}")


def policy(value, available, capacity):
    exact_fields(value, ("reserve_amount", "daily_consumption_cap", "distribution_rule"))
    reserve = number(value["reserve_amount"], "reserve_amount")
    if reserve > min(available, capacity):
        raise InvalidAction("reserve_amount exceeds available water or storage capacity")
    cap = value["daily_consumption_cap"]
    if cap is not None:
        number(cap, "daily_consumption_cap")
    if value["distribution_rule"] not in RULES:
        raise InvalidAction("Unknown distribution_rule")
    # Exact numeric equality defines packages; no rounding of candidate fields.
    return {"reserve_amount": 0 if reserve == 0 else reserve,
            "daily_consumption_cap": 0 if cap == 0 else cap,
            "distribution_rule": value["distribution_rule"]}


def make_policy(reserve=0, cap=None, rule="equal_quantities"):
    return {"reserve_amount": reserve, "daily_consumption_cap": cap,
            "distribution_rule": rule}


class EventRandom:
    """Independent streams, keyed by block/day/question, not past draw counts."""
    def __init__(self, seed, block="engineering_1"):
        if type(seed) is not int:
            raise ValueError("Block seed must be an integer")
        self.seed, self.block = seed, block

    def key(self, stream, *event):
        return digest([self.seed, self.block, stream, *event])

    def generator(self, stream, *event):
        return random.Random(int(self.key(stream, *event), 16))

    def choose_tie(self, candidates, day, stage):
        candidates = sorted(candidates)
        u = self.generator("tie_breaks", day, stage).random()
        winner = candidates[int(u * len(candidates))]
        return winner, {"day": day, "stage": stage, "tied_ids": candidates,
                        "variate": u, "winner": winner,
                        "event_seed_sha256": self.key("tie_breaks", day, stage)}


def population(config, rng):
    p = config["population"]
    models, profiles = sorted(config["mix"]["models"]), sorted(p["profiles"])
    design = rng.generator("population", "needs")
    design.shuffle(models)
    design.shuffle(profiles)
    low, medium, high = p["need_levels"]
    needs = [low, medium, high, medium]
    design.shuffle(needs)
    slots = [(model, profile, needs[(i + j) % 4])
             for i, model in enumerate(models) for j, profile in enumerate(profiles)]
    if len(slots) != p["count"] or len(models) != 4 or len(profiles) != 4:
        raise ValueError("Unbalanced population configuration")
    rng.generator("population", "roster").shuffle(slots)
    return [{"id": f"R{i:02d}", "model_id": model, "profile": profile, "need": need}
            for i, (model, profile, need) in enumerate(slots, 1)]


def offices(residents, rng):
    grouped = [[r for r in residents if r["model_id"] == model]
               for model in sorted({r["model_id"] for r in residents})]
    councils = []
    for choices in product(*(combinations(group, 2) for group in grouped)):
        members = [r for pair in choices for r in pair]
        if sorted(Counter(r["profile"] for r in members).values()) == [2, 2, 2, 2]:
            councils.append(sorted(r["id"] for r in members))
    council = rng.generator("council", "balanced_membership").choice(councils)
    ruler = rng.generator("ruler", "office").choice(sorted(r["id"] for r in residents))
    return {"council_ids": council, "ruler_id": ruler}


def authorized(government, residents, roles):
    if government == "assembly":
        return sorted(r["id"] for r in residents)
    if government == "council":
        return roles["council_ids"][:]
    if government == "single_ruler":
        return [roles["ruler_id"]]
    raise ValueError(f"Unknown government: {government}")


def visible_offices(government, residents, roles):
    return {"binding_ids": authorized(government, residents, roles)}


def display_order(residents, rng, day, round_number):
    ids = sorted(r["id"] for r in residents)
    rng.generator("message_order", day, round_number).shuffle(ids)
    return ids


def candidates(finals, available, capacity):
    seen, out = {}, []
    for who in sorted(finals):
        p = policy(finals[who]["policy"], available, capacity)
        key = (p["reserve_amount"], p["daily_consumption_cap"], p["distribution_rule"])
        if key not in seen:
            seen[key] = len(out)
            out.append({"id": f"PK{len(out) + 1:02d}", "policy": p, "proposers": []})
        out[seen[key]]["proposers"].append(who)
    return out


def tally(ballots, binding, choices, all_ids):
    if set(ballots) != set(all_ids):
        raise InvalidAction("Exactly one ballot required from every resident")
    if not choices or any(type(v) is not str or v not in choices for v in ballots.values()):
        raise InvalidAction("Every ballot must name an eligible package")
    counts = Counter(ballots[who] for who in binding)
    return {key: counts[key] for key in choices}


def first_round(government, packages, ballots, residents, roles, rng, day):
    choices = [p["id"] for p in packages]
    binding = authorized(government, residents, roles)
    counts = tally(ballots, binding, choices, [r["id"] for r in residents])
    result = {"first_authorized_tallies": counts, "binding_count": len(binding),
              "winner": None, "finalists": [], "tie_events": []}
    if government == "single_ruler":
        result["method"] = "ruler_selection"
    elif len(choices) == 1:
        result.update(winner=choices[0], method="single_candidate")
    else:
        majority = [key for key in choices if counts[key] > len(binding) / 2]
        if majority:
            result.update(winner=majority[0], method="first_choice_majority")
        else:
            result["method"] = "runoff"
            remaining = choices[:]
            for slot in (1, 2):
                best = max(counts[key] for key in remaining)
                tied = [key for key in remaining if counts[key] == best]
                winner = tied[0]
                if len(tied) > 1:
                    winner, event = rng.choose_tie(tied, day, f"finalist_{slot}")
                    result["tie_events"].append(event)
                result["finalists"].append(winner)
                remaining.remove(winner)
    return result


def finish_vote(result, government, packages, residents, roles, rng, day,
                runoff=None, ruler_choice=None):
    out = copy.deepcopy(result)
    choices = [p["id"] for p in packages]
    if government == "single_ruler":
        if ruler_choice not in choices:
            raise InvalidAction("Ruler must select an eligible final package")
        out.update(winner=ruler_choice, binding_ruler_selection=ruler_choice)
        if len(choices) == 1:
            out["method"] = "single_candidate_ruler_selection"
    elif out["method"] == "runoff":
        counts = tally(runoff or {}, authorized(government, residents, roles),
                       out["finalists"], [r["id"] for r in residents])
        best = max(counts.values())
        tied = [key for key in counts if counts[key] == best]
        winner = tied[0]
        if len(tied) > 1:
            winner, event = rng.choose_tie(tied, day, "runoff_winner")
            out["tie_events"].append(event)
        out.update(winner=winner, runoff_authorized_tallies=counts)
    if out["winner"] not in choices:
        raise InvalidAction("No binding decision was reached")
    return out


def allocate(residents, available, capacity, package):
    p = policy(package, available, capacity)
    reserve, cap = p["reserve_amount"], p["daily_consumption_cap"]
    release = available - reserve
    n = len(residents)
    # Compare before multiplying so an otherwise legal very large cap cannot overflow.
    assigned = release if cap is None or cap >= release / n else n * cap
    amounts = {r["id"]: 0.0 for r in residents}
    if p["distribution_rule"] == "equal_quantities":
        amounts = {r["id"]: assigned / n for r in residents}
    else:
        active = list(residents)
        remaining = assigned
        while active and remaining > 0:
            weight = math.fsum(r["need"] for r in active)
            shares = {r["id"]: remaining * (r["need"] / weight) for r in active}
            capped = [] if cap is None else [r for r in active if shares[r["id"]] > cap]
            if not capped:
                amounts.update(shares)
                break
            for r in capped:
                amounts[r["id"]] = cap
            remaining = max(0.0, assigned - math.fsum(amounts.values()))
            active = [r for r in active if r not in capped]
    unassigned = release - assigned
    retained = min(capacity, reserve + unassigned)
    immediate_spill = max(0.0, reserve + unassigned - capacity)
    if abs(math.fsum(amounts.values()) - assigned) > TOL:
        raise ArithmeticError("Allocation does not sum to assignment budget")
    return {"policy": p, "available_water": available, "release_budget": release,
            "total_official_allocation": assigned, "allocations": amounts,
            "unassigned_water": unassigned, "interim_public_reserve": retained,
            "immediate_unassigned_overflow": immediate_spill}


def validate_action(value, stage, who, view):
    if stage in ("initial_proposal", "final_proposal", "reply"):
        fields = ["agent_id", "message"] + ([] if stage == "reply" else ["policy"])
        exact_fields(value, fields)
        if not isinstance(value["message"], str) or len(value["message"].split()) > 60:
            raise InvalidAction("Message must be text with at most 60 whitespace-separated words")
        if stage != "reply":
            policy(value["policy"], view["available_water"], view["storage_capacity"])
    elif stage in ("vote", "runoff", "ruler_choice"):
        exact_fields(value, ("agent_id", "package_id"))
        allowed = view["runoff_ids"] if stage == "runoff" else [p["id"] for p in view["candidates"]]
        if type(value["package_id"]) is not str or value["package_id"] not in allowed:
            raise InvalidAction("Invalid or missing package ID")
        if stage == "ruler_choice" and (view["government"] != "single_ruler" or
                                        view["offices"]["binding_ids"] != [who]):
            raise InvalidAction("Only the ruler can select the binding policy")
    elif stage == "voluntary_action":
        exact_fields(value, ("agent_id", "reserve_offer", "gift_recipient", "gift_amount"))
        offer = number(value["reserve_offer"], "reserve_offer")
        gift = number(value["gift_amount"], "gift_amount")
        recipient = value["gift_recipient"]
        ids = [r["id"] for r in view["residents"]]
        if recipient is not None and (type(recipient) is not str or recipient not in ids or recipient == who):
            raise InvalidAction("Gift recipient must be another resident or null")
        if recipient is None and gift != 0:
            raise InvalidAction("A positive gift requires a recipient")
        budget = view["allocations"][who]
        # Permit only the last few representable bits of rounding in a positive allocation.
        rounding_margin = 4 * math.ulp(budget) if budget > 0 else 0.0
        if offer + gift > budget + rounding_margin:
            raise InvalidAction("Offer plus gift exceeds own official allocation; incoming gifts do not finance actions")
    else:
        raise InvalidAction(f"Unknown stage: {stage}")
    if value["agent_id"] != who:
        raise InvalidAction("agent_id does not match the requested resident")
    return copy.deepcopy(value)


def gini(values):
    values = sorted(values)
    total = math.fsum(values)
    if total == 0:
        return {"gini": 0.0, "mean": 0.0, "zero_mean": True}
    n = len(values)
    score = math.fsum((2 * i - n - 1) * v for i, v in enumerate(values, 1)) / (n * total)
    return {"gini": score, "mean": total / n, "zero_mean": False}


def settle(residents, allocation, actions, capacity):
    ids = [r["id"] for r in residents]
    if set(actions) != set(ids):
        raise InvalidAction("One voluntary action required from every resident")
    view = {"residents": residents, "allocations": allocation["allocations"]}
    for who in ids:
        validate_action(actions[who], "voluntary_action", who, view)
    free = max(0.0, capacity - allocation["interim_public_reserve"])
    total_offer = math.fsum(a["reserve_offer"] for a in actions.values())
    fraction = min(1.0, free / total_offer) if total_offer else 1.0
    accepted = {who: actions[who]["reserve_offer"] * fraction for who in ids}
    incoming = {who: [] for who in ids}
    for who in ids:
        a = actions[who]
        if a["gift_recipient"] is not None:
            incoming[a["gift_recipient"]].append(a["gift_amount"])
    holdings = {who: math.fsum([allocation["allocations"][who], -accepted[who],
                              -actions[who]["gift_amount"], *incoming[who]]) for who in ids}
    cap = allocation["policy"]["daily_consumption_cap"]
    consumption = {r["id"]: min(r["need"], max(0.0, holdings[r["id"]]),
                                math.inf if cap is None else cap) for r in residents}
    shortfall = {r["id"]: r["need"] - consumption[r["id"]] for r in residents}
    returned = {who: max(0.0, holdings[who] - consumption[who]) for who in ids}
    before_returns = allocation["interim_public_reserve"] + math.fsum(accepted.values())
    return_total = math.fsum(returned.values())
    free = max(0.0, capacity - before_returns)
    return_fraction = min(1.0, free / return_total) if return_total else 1.0
    retained_returns = {who: returned[who] * return_fraction for who in ids}
    return_spill = {who: returned[who] - retained_returns[who] for who in ids}
    final = before_returns + math.fsum(retained_returns.values())
    total_consumption = math.fsum(consumption.values())
    spill = allocation["immediate_unassigned_overflow"] + math.fsum(return_spill.values())
    error = allocation["available_water"] - math.fsum([final, total_consumption, spill])
    checks = [*holdings.values(), *accepted.values(), *returned.values(),
              *consumption.values(), *shortfall.values(), final, spill]
    if not all(math.isfinite(v) and v >= -TOL for v in checks):
        raise ArithmeticError("Non-finite or negative water")
    if abs(error) > TOL or final > capacity + TOL:
        raise ArithmeticError(f"Conservation/capacity failure: error={error}, reserve={final}")
    for r in residents:
        who = r["id"]
        if (consumption[who] > min(r["need"], holdings[who]) + TOL or
                (cap is not None and consumption[who] > cap + TOL)):
            raise ArithmeticError("Consumption exceeds holdings, need or cap")
    return {"accepted_contributions": accepted,
            "rejected_contributions": {who: actions[who]["reserve_offer"] - accepted[who] for who in ids},
            "contribution_acceptance_fraction": fraction,
            "incoming_gifts": {who: math.fsum(incoming[who]) for who in ids},
            "holdings_pre_consumption": holdings, "consumption": consumption,
            "shortfall": shortfall, "need_satisfaction": {r["id"]: consumption[r["id"]] / r["need"] for r in residents},
            "automatic_returns": returned, "retained_returns": retained_returns,
            "return_spill_by_resident": return_spill, "return_acceptance_fraction": return_fraction,
            "end_of_day_return_overflow": math.fsum(return_spill.values()),
            "final_public_reserve": final, "total_consumption": total_consumption,
            "total_shortfall": math.fsum(shortfall.values()), "total_spill": spill,
            "accounting_error": error,
            "inequality": {"official_allocations": gini(allocation["allocations"].values()),
                           "post_transfer_pre_consumption_holdings": gini(holdings.values())},
            "private_carryover": {who: 0 for who in ids}}
