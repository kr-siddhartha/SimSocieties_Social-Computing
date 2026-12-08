"""Offline transport fixture and scripted world contexts for the real-model smoke test."""

import copy

from engine import canonical
from provider import ModelProvider
from scripts import DemonstrationScript
from simulator import Simulator


class FixtureClient:
    def __init__(self, pin, context):
        self.pin, self.context = pin, context
        self.reply = None

    def call(self, endpoint, payload=None):
        if endpoint == "/api/chat":
            return {"done": True, "done_reason": "stop", "message": {"content": self.reply},
                    "prompt_eval_count": 100, "eval_count": 25}
        if endpoint == "/api/ps":
            return {"models": [{"digest": self.pin["digest"], "context_length": self.context,
                                "size": 1048576, "size_vram": 0}]}
        raise AssertionError(f"Unexpected fixture endpoint: {endpoint}")


class FixtureProvider(ModelProvider):
    name = "scripted_transport_fixture"

    def __call__(self, stage, who, view, attempt=0, original=None, error=None):
        action = DemonstrationScript()(stage, who, view)
        broken = view["day"] == 1 and stage == "vote" and who == "R01" and attempt == 0
        self.client.reply = "{invalid JSON" if broken else canonical(action)
        return super().__call__(stage, who, view, attempt, original, error)


class CaptureScript(DemonstrationScript):
    def __init__(self, keys):
        self.keys = keys
        self.captures = []

    def __call__(self, stage, who, view, attempt=0, original=None, error=None):
        if (view["day"], stage, who) in self.keys or (stage == "ruler_choice" and view["day"] == 1):
            self.captures.append((stage, who, copy.deepcopy(view)))
        return super().__call__(stage, who, view, attempt, original, error)


def smoke_contexts(config, root, seed, block):
    keys = {(1, stage, "R01") for stage in (
        "initial_proposal", "reply", "final_proposal", "vote", "runoff", "voluntary_action")}
    keys.update({(2, "initial_proposal", "R01"), (2, "initial_proposal", "R02")})
    captures = []
    for government, selected in (("assembly", keys), ("single_ruler", set())):
        provider = CaptureScript(selected)
        result = Simulator(config, government, 0.75, seed, provider, root / government, block,
                           day_limit=2 if selected else 1).run()
        if result["failure"]:
            raise RuntimeError(f"Could not construct smoke-test context: {result['failure']}")
        captures.extend(provider.captures)
    expected_stages = {stage for _, stage, _ in keys} | {"ruler_choice"}
    if len(captures) != 9 or {stage for stage, _, _ in captures} != expected_stages:
        raise RuntimeError("Smoke fixture did not produce every requested stage")
    return captures
