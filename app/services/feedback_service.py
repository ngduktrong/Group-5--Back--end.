from sqlalchemy.orm import Session

from app.models.feedback import Feedback
from app.repositories.feedback_repository import FeedbackRepository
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

def list_feedbacks(db: Session) -> list[Feedback]:
    return FeedbackRepository(db).list()


def list_feedbacks_by_topic(db: Session, topic: str) -> list[Feedback]:
    return FeedbackRepository(db).list(topic=topic)