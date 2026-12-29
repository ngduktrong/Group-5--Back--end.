from sqlalchemy.orm import Session

from app.models.feedback import Feedback
from app.repositories.feedback_repository import FeedbackRepository
from app.repositories.topic_repository import TopicRepository
from app.schemas.feedback import FeedbackCreate
from app.services.classification_service import classify_feedback_topic
from app.services.priority_classifier import assign_priority


def create_feedback(db: Session, data: FeedbackCreate) -> Feedback:
    topic_repository = TopicRepository(db)
    topics = [topic.name for topic in topic_repository.list()]
    result = classify_feedback_topic(data.content, topics)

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