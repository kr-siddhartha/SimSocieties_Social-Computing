"""Versioned output-format adapter for the two recorded length failures.

This constrains generation, never edits or truncates a completed response. The
ordinary protocol validator still checks the unchanged 60-word maximum.
"""
import copy
import json
import re

from protocol import CheckFailed

TARGET_MODELS = frozenset({"qwen35_9b", "phi4_mini"})
PROFILE = "plain_message_max60_v1"
# Use explicit character classes, not \s/\S or lookarounds, because Ollama's
# JSON-schema grammar converter supports only a subset of regular expressions.
# A word contains no Python whitespace, JSON control characters, double quote
# or backslash. Single ASCII spaces separate words. Empty messages remain legal
# where the original protocol permits them. Quotes/backslashes are excluded so
# the grammar operates on the same literal text as the decoded JSON validator.
WORD = r'[^\x00-\x20"\\\x85\xa0\u1680\u2000-\u200a\u2028-\u2029\u202f\u205f\u3000]+'
MESSAGE_PATTERN = "^(" + WORD + "( " + WORD + "){0,59})?$"
INSTRUCTION = (
    "\nMessage formatting: write message as one plain line, with single spaces "
    "between words, without double quotes or backslashes inside it. Aim for "
    "45 words or fewer; the maximum remains 60 words. Do not add a word count. "
    "An optional public explanation may be empty. Keep all other requested fields."
)


def prepare_response(model_id, items, spec):
    """Leave every other model and all non-message schemas byte-for-byte alone."""
    if model_id not in TARGET_MODELS or "message" not in spec.get("properties", {}):
        return items, spec
    constrained = copy.deepcopy(spec)
    constrained["properties"]["message"]["pattern"] = MESSAGE_PATTERN
    prepared = copy.deepcopy(items)
    if not prepared or prepared[0].get("role") != "system":
        raise CheckFailed("The message-format adapter requires the original system prompt")
    prepared[0]["content"] += INSTRUCTION
    # Keep the schema shown in the original task consistent with API format.
    for item in prepared:
        if item.get("role") != "user":
            continue
        try:
            task = json.loads(item["content"])
        except (TypeError, ValueError):
            continue
        if isinstance(task, dict) and "response_schema" in task:
            task["response_schema"] = copy.deepcopy(constrained)
            item["content"] = json.dumps(task, ensure_ascii=False, allow_nan=False)
    return prepared, constrained


def validate_response_format(value, spec):
    """Independently check the decoded string if the runtime ignores pattern."""
    pattern = spec.get("properties", {}).get("message", {}).get("pattern")
    if pattern is None:
        return
    if pattern != MESSAGE_PATTERN:
        raise CheckFailed("Unrecognized message-format constraint")
    if re.fullmatch(MESSAGE_PATTERN, value["message"]) is None:
        raise CheckFailed("message must use the registered plain single-line format, "
                          "single spaces, no embedded double quotes/backslashes and at most 60 words")
