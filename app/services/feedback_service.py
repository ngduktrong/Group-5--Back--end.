import logging

from sqlalchemy.orm import Session

from app.models.feedback import Feedback
from app.repositories.feedback_repository import FeedbackRepository
from app.repositories.topic_repository import TopicRepository
from app.schemas.feedback import FeedbackCreate
from app.llm.classification import FALLBACK_TOPIC, classify_with_llm
from app.llm.client import LLMClient, LLMError
from app.repositories.topic_repository import TopicRepository
from app.services.keyword_classifier import classify_by_keyword
from app.services.priority_classifier import assign_priority


logger = logging.getLogger(__name__)


def create_feedback(db: Session, data: FeedbackCreate) -> Feedback:
    topic_repository = TopicRepository(db)
    topics = [topic.name for topic in topic_repository.list()]
    if FALLBACK_TOPIC not in topics:
        raise ValueError(f"Required fallback topic {FALLBACK_TOPIC!r} is missing from the database")

    llm_client = LLMClient()
    if llm_client.is_configured():
        try:
            result = classify_with_llm(data.content, topics)
        except LLMError as exc:
            logger.warning("LLM classification failed; using keyword fallback: %s", exc)
            result = classify_by_keyword(data.content, topics)
    else:
        result = classify_by_keyword(data.content, topics)

    repository = FeedbackRepository(db)
    return repository.create(
        topic=result.topic,
        content=data.content,
        topic_source=result.source,
        priority=assign_priority(data.content),
    )


def update_feedback_topic(db: Session, feedback_id: int, topic: str) -> Feedback | None:
    """Change the topic of a feedback; return None when the feedback does not exist."""
    repository = FeedbackRepository(db)
    feedback = repository.get(feedback_id)
    if feedback is None:
        return None
    if not TopicRepository(db).exists(name=topic):
        raise ValueError("Topic does not exist")
    return repository.update_topic(feedback, topic=topic)


def update_feedback_priority(db: Session, feedback_id: int, priority: str) -> Feedback | None:
    """Change the priority of a feedback; return None when the feedback does not exist."""
    repository = FeedbackRepository(db)
    feedback = repository.get(feedback_id)
    if feedback is None:
        return None
    return repository.update_priority(feedback, priority=priority)


def list_feedbacks(db: Session, *, sort: str = "newest") -> list[Feedback]:
    return FeedbackRepository(db).list(sort=sort)


def list_feedbacks_by_topic(db: Session, topic: str, *, sort: str = "newest") -> list[Feedback]:
    return FeedbackRepository(db).list(topic=topic, sort=sort)