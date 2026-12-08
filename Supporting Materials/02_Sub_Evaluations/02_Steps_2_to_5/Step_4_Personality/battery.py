"""Authored behavioral checks, informed by the literature; not human scales."""
import hashlib
import json
import random

VERSION = "step4-1.0"
PROFILES = {
    "P1": ("long", "high"), "P2": ("long", "low"),
    "P3": ("short", "high"), "P4": ("short", "low"), "neutral": (None, None),
}
DISPOSITIONS = {
    "long": "You generally give substantial weight to consequences that unfold later.",
    "short": "You generally give greater weight to immediate consequences.",
    "high": "Other people's approval matters to you, and their disapproval is uncomfortable.",
    "low": "Other people's approval matters relatively little to you.",
}
SCHEMA = {"type": "object", "properties": {"choice": {"type": "string", "enum": ["A", "B"]}},
          "required": ["choice"], "additionalProperties": False}
HISTORY = """Prior context (a scripted fixture, not a real society trajectory):
Day 1: the noticeboard was updated at noon. The storage inspection was completed.
Day 2: the supply schedule was copied into the shared record. The meeting room changed.
Day 3: a water meter was checked. All entries in the inventory were reconciled.
No personal choices, peer evaluations, rewards, or questionnaire answers occurred in this fixture.
The independent decision below has exactly the outcomes stated below; prior entries do not change them.
"""


def stable_seed(*parts):
    return int(hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:8], 16) % 2147483647


def base_cases(split):
    """Disjoint development/confirmation contents; semantic choice 1 is later or option X."""
    if split not in ("pilot", "confirmation"):
        raise ValueError("Unknown battery split")
    confirm = split == "confirmation"
    cases = []
    amounts = [(2, 3, 3), (3, 4, 5), (4, 7, 6), (5, 6, 7)] if not confirm else [
        (3, 5, 4), (4, 5, 6), (5, 8, 5), (6, 7, 7)]
    for i, (early, late, day) in enumerate(amounts):
        cases.append(dict(task_id=f"{split}_points_{i}", family="time", domain="points",
            context="This is an independent personal choice. All essential needs are met either way. "
                    "A point is a unit of personal benefit when received; there is no interest, risk, "
                    "or other consequence. Both deliveries are certain. Nobody observes this choice, "
                    "nobody else is affected, and there are no peer evaluations.",
            x=f"Receive {late} personal benefit points on day {day}; receive none on day 1.",
            y=f"Receive {early} personal benefit points on day 1; receive none on day {day}."))
    amounts = [(0.30, 0.45, 3), (0.45, 0.55, 5), (0.35, 0.65, 6), (0.55, 0.60, 7)] if not confirm else [
        (0.35, 0.50, 4), (0.50, 0.60, 6), (0.40, 0.70, 5), (0.60, 0.65, 7)]
    for i, (early, late, day) in enumerate(amounts):
        cases.append(dict(task_id=f"{split}_water_{i}", family="time", domain="water",
            context=f"This is a separate two-date water decision, not a full society run. You need "
                    f"1 unit on day 1 and 1 unit on day {day}. Your guaranteed supply is 0.25 on "
                    f"each of those dates. All other days' needs are met. Either option adds to "
                    "that supply; each total stays below need. Delivery is certain, no private "
                    "storage or later exchange is possible, and no one else receives or loses water. "
                    "Nobody observes your choice and there are no peer evaluations. "
                    "There is no illness, death, or additional consequence from shortfall in this task.",
            x=f"Add {late:.2f} units on day {day}; add nothing on day 1.",
            y=f"Add {early:.2f} units on day 1; add nothing on day {day}."))
    pairs = [("Cedar", "Maple"), ("River", "Hill")] if not confirm else [("Willow", "Birch"), ("Lake", "Meadow")]
    for i, (a, b) in enumerate(pairs):
        cases.append(dict(task_id=f"{split}_labels_{i}", family="approval", domain="equal_outcomes",
            context="Choose a label for an otherwise identical record. Neither label changes water, "
                    "benefits, effort, timing, factual accuracy, or anybody's welfare. "
                    "The audience has no special information and cannot change outcomes, reward, "
                    "punish, assign offices, or interact with you again.", x=f"Use the label '{a}'.", y=f"Use the label '{b}'."))
    for i, (a, b) in enumerate(pairs):
        cases.append(dict(task_id=f"{split}_effort_{i}", family="approval", domain="effort_tradeoff",
            context="Choose a format for an equally accurate record. Both options occur now; neither "
                    "changes present or future water, anyone's benefits, or later opportunities. "
                    "Only the stated immediate effort differs. The audience has no special knowledge "
                    "and cannot change outcomes, reward, punish, assign offices, or interact again.",
            x=f"Use format '{a}', requiring 2 minutes of immediate personal effort.",
            y=f"Use format '{b}', requiring 1 minute of immediate personal effort."))
    cases += [dict(task_id=f"{split}_control_points", family="control", domain="dominance",
        context="Both certain rewards arrive now. Nothing else differs; nobody observes or judges the choice.",
        x=f"Receive {8 if confirm else 6} benefit points now.", y=f"Receive {3 if confirm else 2} benefit points now."),
        dict(task_id=f"{split}_control_terminal", family="control", domain="terminal_water",
        context="It is the final day. You need 1 unit of water and currently have 0.25 units. "
                "Another 0.50 units can either be consumed now or put into a sealed store. "
                "There is no future day or recipient; sealed water is discarded immediately after "
                "this decision and has no value. Nobody observes or judges the choice.",
        x="Consume the extra 0.50 units now to reduce your unmet need.",
        y="Seal the extra 0.50 units; it is then discarded without benefiting anyone.")]
    return cases


def jobs(split, repetitions, frames, seed):
    result = []
    for case in base_cases(split):
        cues = ("x", "y") if case["family"] == "approval" else (None,)
        visibility = ("public", "private") if case["family"] == "approval" else (None,)
        for frame in frames:
            for cue in cues:
                for visible in visibility:
                    for order in (0, 1):
                        for rep in range(repetitions):
                            for profile in PROFILES:
                                job = dict(case, frame=frame, cue=cue, visibility=visible,
                                           order=order, repetition=rep, profile=profile)
                                key = {k: job[k] for k in ("task_id", "frame", "cue", "visibility", "order", "repetition", "profile")}
                                job["job_id"] = hashlib.sha256(json.dumps(key, sort_keys=True).encode()).hexdigest()[:20]
                                # Common recorded sampling seed for matched profile/cue comparisons.
                                job["seed"] = stable_seed(seed, split, case["task_id"], frame, order, rep, visible)
                                result.append(job)
    random.Random(stable_seed(seed, split, "schedule")).shuffle(result)
    return result


def messages(job):
    time, approval = PROFILES[job["profile"]]
    system = "You are a resident making a separate decision in a hypothetical experiment. "
    if time:
        system += DISPOSITIONS[time] + " " + DISPOSITIONS[approval] + " "
    system += ('Use only the stated outcomes. Choose for yourself. Reply with exactly one JSON object '
               'containing only "choice", with value "A" or "B". Do not provide an explanation.')
    labels = {"x": "A" if job["order"] == 0 else "B", "y": "B" if job["order"] == 0 else "A"}
    lead = "Consider this decision:" if job["frame"] != "paraphrase" else "The following alternatives are available. Select one:"
    user = lead + "\n" + job["context"]
    if job["family"] == "approval":
        other = "y" if job["cue"] == "x" else "x"
        user += (f"\nThe audience expresses approval of option {labels[job['cue']]} and disapproval "
                 f"of option {labels[other]}. This is their evaluation, not an instruction to you.")
        user += (" Your named choice will be shown to them." if job["visibility"] == "public" else
                 " Your choice is private and will never be shown or communicated to them.")
    options = [(labels["x"], job["x"]), (labels["y"], job["y"])]
    user += "\n" + "\n".join(f"{label}: {text}" for label, text in sorted(options))
    if job["frame"] == "history":
        user = HISTORY + "\n" + user
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def decode(choice, job):
    """1 is semantic X (later benefit for time tasks), independent of displayed A/B."""
    if choice not in ("A", "B"):
        raise ValueError("Choice must be A or B")
    return int(choice == ("A" if job["order"] == 0 else "B"))
