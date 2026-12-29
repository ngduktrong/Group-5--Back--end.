from sqlalchemy.orm import Session

from app.models.feedback import Feedback
from app.repositories.feedback_repository import FeedbackRepository
from app.repositories.topic_repository import TopicRepository
from app.schemas.feedback import FeedbackCreate
from app.services.classification_service import classify_feedback_topic
from app.services.priority_classifier import assign_priority


def create_feedback(db: Session, data: FeedbackCreate) -> Feedback:
    """Tạo góp ý: phân loại chủ đề, tính ưu tiên rồi lưu database."""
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
    """Sửa chủ đề góp ý; trả None nếu feedback không tồn tại."""
    repository = FeedbackRepository(db)
    feedback = repository.get(feedback_id)
    if feedback is None:
        return None
    if not TopicRepository(db).exists(name=topic):
        raise ValueError("Topic does not exist")
    return repository.update_topic(feedback, topic=topic)


def update_feedback_priority(db: Session, feedback_id: int, priority: str) -> Feedback | None:
    """Cập nhật mức ưu tiên; trả None nếu feedback không tồn tại."""
    repository = FeedbackRepository(db)
    feedback = repository.get(feedback_id)
    if feedback is None:
        return None
    return repository.update_priority(feedback, priority=priority)


def list_feedbacks(db: Session, *, sort: str = "newest") -> list[Feedback]:
    """Lấy danh sách góp ý theo thời gian hoặc mức ưu tiên."""
    return FeedbackRepository(db).list(sort=sort)


def list_feedbacks_by_topic(db: Session, topic: str, *, sort: str = "newest") -> list[Feedback]:
    """Lấy góp ý thuộc một chủ đề, có thể sắp xếp theo ưu tiên."""
    return FeedbackRepository(db).list(topic=topic, sort=sort)