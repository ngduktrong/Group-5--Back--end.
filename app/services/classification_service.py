import logging

from app.llm.classification import (
    FALLBACK_TOPIC,
    ClassificationResult,
    classify_with_llm,
)
from app.llm.client import LLMClient, LLMError
from app.services.keyword_classifier import classify_by_keyword


logger = logging.getLogger(__name__)


def classify_feedback_topic(content: str, topics: list[str]) -> ClassificationResult:
    """Chọn bộ phân loại chủ đề và trả topic cùng source.

    Khi LLM đủ cấu hình, dùng LLM trước; nếu LLM lỗi thì fallback sang
    keyword. Khi LLM chưa cấu hình, dùng keyword ngay. Chủ đề ``Khác`` phải
    tồn tại để làm phương án dự phòng.
    """
    if FALLBACK_TOPIC not in topics:
        raise ValueError(
            f"Required fallback topic {FALLBACK_TOPIC!r} is missing from the database"
        )

    client = LLMClient()
    if not client.is_configured():
        return classify_by_keyword(content, topics)

    try:
        return classify_with_llm(content, topics, client=client)
    except LLMError as exc:
        logger.warning("LLM classification failed; using keyword fallback: %s", exc)
        return classify_by_keyword(content, topics)