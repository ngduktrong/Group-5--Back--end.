from dataclasses import dataclass
from typing import Literal

from app.llm.client import LLMClient, LLMError
from app.llm.parser import normalize_confidence, parse_json_response
from app.llm.prompt import build_classification_messages


FALLBACK_TOPIC = "Khác"


@dataclass(frozen=True)
class ClassificationResult:
    topic: str
    source: Literal["llm", "keyword"]
    confidence: float | None

    def __post_init__(self) -> None:
        object.__setattr__(self, "confidence", normalize_confidence(self.confidence))


def classify_with_llm(content: str, topics: list[str]) -> ClassificationResult:
    canonical_topics = {topic.strip(): topic for topic in topics if topic.strip()}
    if FALLBACK_TOPIC not in canonical_topics:
        canonical_topics[FALLBACK_TOPIC] = FALLBACK_TOPIC
    messages = build_classification_messages(content, list(canonical_topics.values()))

    response = LLMClient().chat_completion(messages)
    try:
        parsed = parse_json_response(response)
    except (ValueError, TypeError) as exc:
        raise LLMError("LLM response JSON is malformed") from exc

    if not isinstance(parsed, dict) or "topic" not in parsed:
        raise LLMError("LLM response JSON is malformed")

    raw_topic = parsed["topic"]
    if not isinstance(raw_topic, str):
        raise LLMError("LLM response JSON is malformed")
    returned_topic = raw_topic.strip()
    topic = canonical_topics.get(returned_topic, FALLBACK_TOPIC)

    return ClassificationResult(
        topic=topic,
        source="llm",
        confidence=normalize_confidence(parsed.get("confidence")),
    )
