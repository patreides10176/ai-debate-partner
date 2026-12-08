"""Extract a JSON object from a model response."""

import json
import re

from app.core.errors import LLMOutputError

_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE)


def extract_json_object(text: str) -> dict:
    """Parse a JSON object, tolerating a single markdown fence."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = _FENCE.sub("", cleaned).strip()
    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start == -1 or end <= start:
            raise LLMOutputError("The model did not return a JSON object.") from None
        try:
            payload = json.loads(cleaned[start : end + 1])
        except json.JSONDecodeError as exc:
            raise LLMOutputError("The model returned malformed JSON.") from exc
    if not isinstance(payload, dict):
        raise LLMOutputError("The model returned JSON that is not an object.")
    return payload
