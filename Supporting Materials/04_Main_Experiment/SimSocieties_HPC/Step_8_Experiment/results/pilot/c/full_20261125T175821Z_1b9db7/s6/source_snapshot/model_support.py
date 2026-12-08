"""Shared local model registry and chat preparation."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def models(root=ROOT):
    return json.loads((root / "config/models.json").read_text(encoding="utf-8"))

def lookup(entries, tag):
    return next((entry for entry in entries if any(
        isinstance(entry.get(key), str) and entry[key].casefold() == tag.casefold()
        for key in ("name", "model"))), None)

def chat_messages(model, items):
    # SmolLM3's publisher documents this switch in the system prompt.
    messages = [dict(item) for item in items]
    if model.get("system_prefix"):
        if messages and messages[0].get("role") == "system":
            messages[0]["content"] = model["system_prefix"] + "\n" + messages[0]["content"]
        else:
            messages.insert(0, {"role": "system", "content": model["system_prefix"]})
    return messages



# These tokens belong to the pinned DeepSeek-R1-0528-Qwen3-8B tokenizer.
_DEEPSEEK_BOS = "<\uff5cbegin\u2581of\u2581sentence\uff5c>"
_DEEPSEEK_EOS = "<\uff5cend\u2581of\u2581sentence\uff5c>"
_DEEPSEEK_USER = "<\uff5cUser\uff5c>"
_DEEPSEEK_ASSISTANT = "<\uff5cAssistant\uff5c>"
_DEEPSEEK_CLOSED_THINK = "<think>\n\n</think>\n\n"


def deepseek_no_think_request(items, payload):
    """Apply the documented closed thinking block before JSON generation."""
    if [item.get("role") for item in items] not in (
        ["user"], ["system", "user"], ["system", "user", "assistant", "user"]
    ):
        raise ValueError("Unsupported roles for the DeepSeek JSON adapter")
    parts = [_DEEPSEEK_BOS]
    for item in items:
        role, content = item["role"], item["content"]
        reserved = ("<\uff5c", "<|", "<think>", "</think>")
        if any(token in content for token in reserved):
            if role != "assistant":
                raise ValueError("Reserved DeepSeek token in task text")
            # The invalid first response is already saved verbatim. Pass it back
            # as quoted data without letting it insert another template boundary.
            content = content.replace("<", "\\u003c")
        if role == "system":
            parts.append(content)
        elif role == "user":
            parts.extend((_DEEPSEEK_USER, content, _DEEPSEEK_ASSISTANT))
        else:
            parts.extend((content, _DEEPSEEK_EOS))
    parts.append(_DEEPSEEK_CLOSED_THINK)
    payload.update(raw=True, prompt="".join(parts))
    payload["options"]["stop"] = [_DEEPSEEK_EOS, _DEEPSEEK_USER, _DEEPSEEK_ASSISTANT]
    return "/api/generate", payload
