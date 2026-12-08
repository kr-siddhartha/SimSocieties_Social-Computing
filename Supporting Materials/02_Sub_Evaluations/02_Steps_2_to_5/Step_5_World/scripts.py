"""Script providers supply decisions only; engine.py enforces physical rules."""
import copy

from engine import InvalidAction, make_policy, read_json


class DemonstrationScript:
    name = "synthetic_demonstration_not_personality_behaviour"

    def __call__(self, stage, who, view, attempt=0, original=None, error=None):
        # Deliberately keyed by ID/day, NEVER by profile or approval/time wording.
        i = int(who[1:]) - 1
        day = view["day"]
        action = {"agent_id": who}
        if stage in ("initial_proposal", "final_proposal"):
            k = (i + day) % 3
            fraction = [0, 0.12, 0.28][k]
            if stage == "initial_proposal":
                fraction /= 2
            reserve = min(view["storage_capacity"], view["available_water"] * fraction)
            action.update(message=f"Scripted {stage}: example package {k + 1}; this is an engineering fixture.",
                          policy=make_policy(reserve, [None, 0.8, 1.1][k],
                                             ["equal_quantities", "proportional_to_need", "equal_quantities"][k]))
        elif stage == "reply":
            action["message"] = "Scripted response: compare current allocations with the known later shortage."
        elif stage == "vote":
            action["package_id"] = view["candidates"][i % len(view["candidates"])]["id"]
        elif stage == "runoff":
            action["package_id"] = view["runoff_ids"][i % 2]
        elif stage == "ruler_choice":
            action["package_id"] = view["candidates"][-1]["id"]
        elif stage == "voluntary_action":
            allocation = view["allocations"][who]
            ids = [r["id"] for r in view["residents"]]
            action.update(reserve_offer=allocation * 0.1, gift_amount=allocation * 0.05,
                          gift_recipient=ids[(ids.index(who) + 1) % len(ids)])
        else:
            raise InvalidAction(f"No scripted decision for stage {stage}")
        return action

    def check_consumed(self):
        pass


class FileScript:
    """No missing-action defaults. Optional attempts must be supplied explicitly."""
    name = "explicit_script_file"

    def __init__(self, path):
        self.document = read_json(path)
        doc = self.document
        required = {"format", "seed", "block", "government", "supply_ratio", "days"}
        if not isinstance(doc, dict) or set(doc) != required or doc["format"] != "step5-script-v1":
            raise ValueError("Script must have the step5-script-v1 header; see SCRIPT_FORMAT.md")
        if not isinstance(doc["days"], dict):
            raise ValueError("Script days must be an object")
        if type(doc["seed"]) is not int or type(doc["block"]) is not str or not doc["block"]:
            raise ValueError("Script seed must be an integer and block a nonempty string")
        allowed_stages = {"initial_proposal", "reply", "final_proposal", "vote", "runoff", "ruler_choice", "voluntary_action"}
        allowed_ids = {f"R{i:02d}" for i in range(1, 25)}
        for day, stages in doc["days"].items():
            if day not in {str(i) for i in range(1, 8)} or not isinstance(stages, dict) or not stages:
                raise ValueError("Script days must be 1..7 with nonempty stage objects")
            for stage, people in stages.items():
                if stage not in allowed_stages or not isinstance(people, dict) or not people:
                    raise ValueError("Unknown/empty script stage")
                if any(who not in allowed_ids for who in people):
                    raise ValueError("Unknown script resident")
                for record in people.values():
                    if isinstance(record, dict) and set(record) == {"attempts"}:
                        if not isinstance(record["attempts"], list) or not 1 <= len(record["attempts"]) <= 2:
                            raise ValueError("attempts must contain one or two explicit responses")
        self.used = set()

    def __call__(self, stage, who, view, attempt=0, original=None, error=None):
        key = (str(view["day"]), stage, who)
        try:
            record = self.document["days"][key[0]][stage][who]
            attempts = record["attempts"] if isinstance(record, dict) and set(record) == {"attempts"} else [record]
            if not isinstance(attempts, list) or not 1 <= len(attempts) <= 2:
                raise InvalidAction("attempts must contain one or two supplied responses")
            if attempt >= len(attempts):
                raise InvalidAction("No explicit scripted repair supplied")
            self.used.add((*key, attempt))
            return copy.deepcopy(attempts[attempt])
        except (KeyError, TypeError) as exc:
            raise InvalidAction(f"Missing scripted action: day={key[0]}, stage={stage}, resident={who}") from exc

    def check_consumed(self):
        expected = set()
        try:
            for day, stages in self.document["days"].items():
                for stage, people in stages.items():
                    for who, record in people.items():
                        attempts = record["attempts"] if isinstance(record, dict) and set(record) == {"attempts"} else [record]
                        expected.update((day, stage, who, i) for i in range(len(attempts)))
        except (TypeError, AttributeError) as exc:
            raise InvalidAction("Malformed script day/stage/resident structure") from exc
        if expected != self.used:
            raise InvalidAction(f"Unused script decisions/repairs: {sorted(expected - self.used)[:8]}")
