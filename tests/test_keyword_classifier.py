import pytest

from app.db.seed import SAMPLE_TOPICS
from app.services.keyword_classifier import classify_by_keyword


@pytest.mark.parametrize(
    ("content", "expected_topic"),
    [
        ("Phòng học nóng, điều hòa hỏng", "Cơ sở vật chất"),
        ("Lịch học thay đổi liên tục", "Lịch học"),
        ("Deadline dự án quá gấp", "Dự án"),
        ("Mentor hướng dẫn chưa rõ", "Mentor"),
        ("Tôi có một góp ý khác", "Khác"),
    ],
)
def test_classify_by_keyword_returns_topic_and_source(
    content: str,
    expected_topic: str,
) -> None:
    result = classify_by_keyword(content, list(SAMPLE_TOPICS))

    assert result.topic == expected_topic
    assert result.source == "keyword"
    assert result.confidence is None


def test_classify_by_keyword_uses_only_database_topics() -> None:
    result = classify_by_keyword(
        "Deadline dự án quá gấp",
        ["Mentor", "Khác"],
    )

    assert result.topic == "Khác"


def test_classify_by_keyword_requires_other_topic_in_database() -> None:
    with pytest.raises(ValueError, match="fallback topic"):
        classify_by_keyword("Góp ý chung", ["Mentor"])
