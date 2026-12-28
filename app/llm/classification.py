import json
from dataclasses import dataclass
from typing import Literal

from app.llm.client import LLMClient, LLMError
# Góp ý phân loại 

FALLBACK_TOPIC = "Khác"


@dataclass(frozen=True)
class ClassificationResult:
    topic: str
    source: Literal["llm", "keyword"]
    confidence: float | None


def classify_with_llm(content: str, topics: list[str]) -> ClassificationResult:
    canonical_topics = {topic.strip(): topic for topic in topics if topic.strip()}
    prompt_topics = ", ".join(canonical_topics.values()) or FALLBACK_TOPIC
    # Hàm nhận nội dung góp ý + danh sách chủ đề 
    messages = [
        {
            "role": "system",
            "content": (
                "Classify the feedback into exactly one provided topic. "
                "Return only valid JSON with keys topic and confidence."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Topics: {prompt_topics}. "
                f"If there is no suitable topic, use {FALLBACK_TOPIC}. "
                f"Feedback: {content}"
            ),
        },
    ]

    response = LLMClient().chat_completion(messages) # Gọi LLM 
    try:
        parsed = json.loads(response)
    except (json.JSONDecodeError, TypeError) as exc:
        raise LLMError("LLM response JSON is malformed") from exc

    if not isinstance(parsed, dict) or "topic" not in parsed:
        raise LLMError("LLM response JSON is malformed")

    raw_topic = parsed["topic"]
    if not isinstance(raw_topic, str):
        raise LLMError("LLM response JSON is malformed")
    returned_topic = raw_topic.strip()
    topic = canonical_topics.get(returned_topic, FALLBACK_TOPIC)

    confidence = parsed.get("confidence")
    if confidence is not None:
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
            raise LLMError("LLM confidence is malformed")
        try:
            confidence = float(confidence)
        except OverflowError as exc:
            raise LLMError("LLM confidence is malformed") from exc
        if not 0.0 <= confidence <= 1.0:
            raise LLMError("LLM confidence is malformed")

    return ClassificationResult(topic=topic, source="llm", confidence=confidence)
