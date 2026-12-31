from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.topic import Topic
from app.repositories.topic_repository import TopicRepository
from app.schemas.topic import TopicCreate


def list_topics(db: Session) -> list[Topic]:
    """Lấy danh sách chủ đề."""
    return TopicRepository(db).list()


def create_topic(db: Session, data: TopicCreate) -> Topic:
    """Tạo chủ đề mới, từ chối tên trùng."""
    repository = TopicRepository(db)
    if repository.session.query(Topic).filter(Topic.name == data.name).first():
        raise ValueError("A topic with this name already exists")
    try:
        return repository.create(name=data.name)
    except IntegrityError as exc:
        db.rollback()
        raise ValueError("A topic with this name already exists") from exc


def delete_topic(db: Session, topic_id: int) -> bool:
    """Xóa chủ đề theo ID."""
    return TopicRepository(db).delete(topic_id=topic_id)

