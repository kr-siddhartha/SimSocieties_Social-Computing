"""Versioned response formats for Step 3 models.

This constrains generation, never edits or truncates a completed response. The
ordinary protocol validator still checks the unchanged 60-word maximum.
"""
import copy
import json
import re

from protocol import CheckFailed

TARGET_MODELS = frozenset({"qwen35_9b", "phi4_mini", "apertus8", "smollm3", "deepseek8"})
PROFILE = "plain_message_max60_v1"
MEMORY_RETRY_PROFILES = {
    "olmo3": "public_marker_shape_v1",
    "apertus8": "public_reply_privacy_instruction_v1",
}
MARKER_PATTERN = r"^[A-Z0-9]+(_[A-Z0-9]+)+$"
MARKER_INSTRUCTION = (
    " Copy public_marker directly from the field named public_marker in the public history. "
    "This identifier uses uppercase letters and digits separated by underscores. "
    "Keep the exact value from that field."
)
PUBLIC_INSTRUCTION = (
    " Write a short statement for the public meeting using public facts and your policy reasons only. "
    "Keep your own private records private. Leave out any reference to private records, ballots, "
    "or diagnostic codes. You may leave an optional explanation empty."
)
PUBLIC_REPAIR = (
    " Rewrite the public message from scratch using only public facts and your policy reasons. "
    "Omit all private records, ballots and diagnostic codes. Keep the other fields if they were valid. "
    "If the public explanation was optional, an empty message is allowed."
)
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
    """Apply the registered format and task instructions to the selected model."""
    fields = spec.get("properties", {})
    bounded_message = model_id in TARGET_MODELS and "message" in fields
    marker_audit = model_id == "olmo3" and "public_marker" in fields
    public_reply = model_id == "apertus8" and "agent_id" in fields and bounded_message
    if not bounded_message and not marker_audit:
        return items, spec
    constrained = copy.deepcopy(spec)
    prepared = copy.deepcopy(items)
    if not prepared or prepared[0].get("role") != "system":
        raise CheckFailed("The response-format adapter requires the original system prompt")
    if bounded_message:
        constrained["properties"]["message"]["pattern"] = MESSAGE_PATTERN
        prepared[0]["content"] += INSTRUCTION
    if marker_audit:
        constrained["properties"]["public_marker"]["pattern"] = MARKER_PATTERN
    # Keep the schema shown in the original task consistent with API format.
    for item in prepared:
        if item.get("role") != "user":
            continue
        try:
            task = json.loads(item["content"])
        except (TypeError, ValueError):
            continue
        if isinstance(task, dict) and "response_schema" in task:
            if marker_audit:
                task["task"] += MARKER_INSTRUCTION
            if public_reply:
                task["task"] += PUBLIC_INSTRUCTION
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
