from app.llm.classification import FALLBACK_TOPIC, ClassificationResult
from app.services.topic_classifier import classify


def classify_by_keyword(content: str, topics: list[str]) -> ClassificationResult:
    """Phân loại chủ đề bằng từ khóa và trả source là ``keyword``."""
    available_topics = {topic.strip() for topic in topics if topic.strip()}
    if FALLBACK_TOPIC not in available_topics:
        raise ValueError(f"Required fallback topic {FALLBACK_TOPIC!r} is missing from the database")

    detected_topic = classify(content)
    if detected_topic not in available_topics:
        detected_topic = FALLBACK_TOPIC

    return ClassificationResult(
        topic=detected_topic,
        source="keyword",
        confidence=None,
    )
