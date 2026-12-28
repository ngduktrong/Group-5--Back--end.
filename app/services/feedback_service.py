from sqlalchemy.orm import Session

from app.models.feedback import Feedback
from app.repositories.feedback_repository import FeedbackRepository
from app.repositories.topic_repository import TopicRepository
from app.schemas.feedback import FeedbackCreate
from app.llm.classification import FALLBACK_TOPIC, classify_with_llm
from app.llm.client import LLMClient, LLMError
from app.repositories.topic_repository import TopicRepository
from app.services.topic_classifier import classify, topic_names

def create_feedback(db: Session, data: FeedbackCreate): ## LLM trả feedback
    topic_repository = TopicRepository(db)
    topics = [topic.name for topic in topic_repository.list()]
    for topic_name in topic_names():
        if topic_name not in topics:
            topic_repository.create(name=topic_name)
            topics.append(topic_name)

    detected_topic = classify(data.content)
    if LLMClient().is_configured():
        try:
            detected_topic = classify_with_llm(data.content, topics).topic
        except LLMError:
            detected_topic = classify(data.content)

    if detected_topic not in topics:
        detected_topic = FALLBACK_TOPIC

    repository = FeedbackRepository(db)
    return repository.create(
        topic=detected_topic,
        content=data.content,
        topic_source="classified",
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


def list_feedbacks(db: Session) -> list[Feedback]:
    return FeedbackRepository(db).list()


def list_feedbacks_by_topic(db: Session, topic: str) -> list[Feedback]:
    return FeedbackRepository(db).list(topic=topic)