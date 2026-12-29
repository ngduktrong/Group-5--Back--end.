import json
import math
import re
from typing import Any

_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE)


def normalize_confidence(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        confidence = float(value)
    except OverflowError:
        return 1.0 if value > 0 else 0.0
    if not math.isfinite(confidence):
        return None
    return min(1.0, max(0.0, confidence))


def _extract_json_text(text: str) -> str:
    cleaned = _FENCE.sub("", text.strip()).strip()
    if cleaned.startswith("{"):
        return cleaned
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start != -1 and end > start:
        return cleaned[start : end + 1]
    return cleaned


def parse_json_response(text: str) -> dict[str, Any]:
    parsed = json.loads(_extract_json_text(text))
    if not isinstance(parsed, dict):
        raise ValueError("LLM response JSON must be an object")
    if "confidence" in parsed:
        parsed["confidence"] = normalize_confidence(parsed["confidence"])
    return parsed
