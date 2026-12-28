from sqlalchemy.orm import Session

from app.models.feedback import Feedback
from app.repositories.feedback_repository import FeedbackRepository
from app.repositories.topic_repository import TopicRepository
from app.schemas.feedback import FeedbackCreate
from app.services.topic_classifier import classify

def create_feedback(db: Session, data: FeedbackCreate):
    detected_topic = classify(data.content)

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


def list_feedbacks(db: Session) -> list[Feedback]:
    return FeedbackRepository(db).list()


def list_feedbacks_by_topic(db: Session, topic: str) -> list[Feedback]:
    return FeedbackRepository(db).list(topic=topic)