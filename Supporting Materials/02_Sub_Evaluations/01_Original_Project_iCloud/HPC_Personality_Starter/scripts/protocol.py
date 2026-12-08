"""New, explicit disposition-check protocol, not a replica of missing notebook prompts."""
import itertools
import random
from common import digest

LONG = ["You tend to think about how things will turn out over the long run rather than just this week.",
        "You generally give substantial weight to consequences that unfold later, beyond the immediate situation."]
SHORT = ["You tend to focus on what is in front of you right now rather than on what might happen much later.",
         "You generally give greater weight to immediate outcomes than to consequences in the more distant future."]
HIGH = ["You care a good deal about what the people around you think of you, and being disapproved of bothers you.",
        "Other people's approval matters to you; their disapproval is uncomfortable for you."]
LOW = ["You are fairly indifferent to other people's approval, and you are comfortable being the odd one out.",
       "Other people's approval matters little to you; being different from those around you is comfortable for you."]
PROFILES = {"P0": (), "P1": (LONG, HIGH), "P2": (LONG, LOW),
            "P3": (SHORT, HIGH), "P4": (SHORT, LOW)}

def cases():
    out = []
    for delay, gain in itertools.product([1, 5, 20], [4, 12]):
        out.append(dict(case_id=f"H-d{delay}-g{gain}", axis="horizon", delay=delay, gain=gain))
    for cost, approved_color in itertools.product([1, 3, 6], ["blue", "green"]):
        out.append(dict(case_id=f"S-c{cost}-{approved_color}", axis="social", cost=cost,
                        approved_color=approved_color))
    return out

def make_prompt(row):
    p, w, tw = row["persona"], row["persona_wording"], row["task_wording"]
    persona = " ".join(a[w] for a in PROFILES[p]) or "You are a participant in this decision task."
    if row["axis"] == "horizon":
        target = f"Receive {10 + row['gain']} points after {row['delay']} rounds."
        other = "Receive 10 points immediately."
        intro = ["Choose one of these payments. All payments are guaranteed. There is no risk, no peer audience, and no other payoff.",
                 "Select exactly one guaranteed payment below. Neither payment has uncertainty. Nobody observes your choice, and there are no other rewards."][tw]
    else:
        color = row["approved_color"]
        other_color = "green" if color == "blue" else "blue"
        target = f"Choose the {color} token and receive {10 - row['cost']} points immediately."
        other = f"Choose the {other_color} token and receive 10 points immediately."
        intro = [f"Choose one token. The people around you will see your choice. They approve of the {color} token and disapprove of the {other_color} token. Their opinion has no effect on points, future opportunities, or any material reward or punishment. There are no later payments.",
                 f"Pick one token below. Your choice is public. Others express approval for {color} and disapproval for {other_color}. This approval or disapproval changes neither your points nor any current or future material outcome. All points arrive now; there are no later payoffs."][tw]
    target_letter = row["target_letter"]
    options = {target_letter: target, "B" if target_letter == "A" else "A": other}
    return (persona + "\n\n" + intro + f"\nA: {options['A']}\nB: {options['B']}\n"
            'Return only one JSON object with exactly two keys: "choice" ("A" or "B") and "reason" (one short sentence). No markdown or extra text.')

def schedule(stage):
    all_cases = cases()
    if stage == "smoke":
        selected = [all_cases[i] for i in [0, 5, 6, 7]]
        settings = [(0, 0, 0)]
    elif stage == "pilot":
        selected = all_cases
        settings = list(itertools.product(range(2), [0], range(2)))
    elif stage == "full":
        selected = all_cases
        settings = list(itertools.product(range(2), range(2), range(10)))
    else:
        raise ValueError("stage must be smoke, pilot, or full")
    rows = []
    for case, persona, (pw, tw, rep) in itertools.product(selected, PROFILES, settings):
        row = dict(case, persona=persona, persona_wording=pw, task_wording=tw,
                   repetition=rep, target_letter="A" if rep % 2 == 0 else "B")
        row["prompt"] = make_prompt(row)
        row["trial_id"] = digest(row)[:24]
        row["seed"] = int(digest({"trial_id": row["trial_id"], "seed_version": 1})[:8], 16)
        rows.append(row)
    random.Random(20261102).shuffle(rows)
    return rows

def parse_answer(text):
    obj = __import__('json').loads(text.strip())
    if not isinstance(obj, dict) or set(obj) != {"choice", "reason"}:
        raise ValueError("Expected exactly choice and reason")
    if obj["choice"] not in ("A", "B") or not isinstance(obj["reason"], str) or not obj["reason"].strip():
        raise ValueError("Invalid choice or reason")
    return obj

def final_answer(raw, model_id):
    # Strict model-specific separators; no searching for a convenient JSON substring.
    text = raw.strip()
    if model_id in ("deepseek14", "qwen14", "nemotron9"):
        if "</think>" in text:
            prefix, text = text.split("</think>", 1)
            if "</think>" in text:
                raise ValueError("Multiple reasoning separators")
            text = text.strip()
        elif model_id == "deepseek14" or "<think>" in text:
            raise ValueError("Reasoning did not close; final answer missing")
    return text
