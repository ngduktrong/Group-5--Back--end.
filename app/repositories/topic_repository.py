from sqlalchemy.orm import Session

from app.models.topic import Topic


class TopicRepository:
    """Truy cập bảng topics bằng SQLAlchemy session."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self) -> list[Topic]:
        """Lấy danh sách chủ đề theo tên rồi ID."""
        return self.session.query(Topic).order_by(Topic.name.asc(), Topic.id.asc()).all()

    def exists(self, *, name: str) -> bool:
        """Kiểm tra chủ đề có tồn tại theo tên chính xác."""
        return self.session.query(Topic.id).filter(Topic.name == name).first() is not None

    def create(self, *, name: str) -> Topic:
        """Tạo chủ đề mới và commit."""
        topic = Topic(name=name)
        self.session.add(topic)
        self.session.commit()
        self.session.refresh(topic)
        return topic

    def delete(self, *, topic_id: int) -> bool:
        """Xóa chủ đề theo ID; trả False nếu không tồn tại."""
        topic = self.session.get(Topic, topic_id)
        if topic is None:
            return False

        self.session.delete(topic)
        self.session.commit()
        return True

