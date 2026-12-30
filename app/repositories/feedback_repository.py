from sqlalchemy import case
from sqlalchemy.orm import Session

from app.models.feedback import Feedback


class FeedbackRepository:
    """Truy cập và cập nhật bảng feedbacks bằng SQLAlchemy session."""

    def __init__(self, session: Session) -> None:
        self.session = session

    # ## Sắp xếp ưu tiên hai chiều; cùng mức luôn mới nhất trước, giá trị lạ đứng cuối.
    def list(self, *, topic: str | None = None, sort: str = "newest") -> list[Feedback]:
        """Lấy feedback theo chủ đề và thứ tự thời gian/ưu tiên."""
        query = self.session.query(Feedback)
        if topic is not None:
            query = query.filter(Feedback.topic == topic)
        if sort in ("priority", "priority_asc"):
            levels = ("low", "medium", "high") if sort == "priority_asc" else ("high", "medium", "low")
            priority_rank = case(
                *[(Feedback.priority == level, rank) for rank, level in enumerate(levels, start=1)],
                else_=4,
            )
            return query.order_by(priority_rank.asc(), Feedback.created_at.desc(), Feedback.id.desc()).all()
        return query.order_by(Feedback.created_at.desc(), Feedback.id.desc()).all()

    def get(self, feedback_id: int) -> Feedback | None:
        """Lấy feedback theo ID hoặc trả None nếu không tồn tại."""
        return self.session.get(Feedback, feedback_id)

    def update_topic(self, feedback: Feedback, *, topic: str) -> Feedback:
        """Cập nhật chủ đề và giữ chủ đề ban đầu trước lần sửa đầu tiên."""
        if topic == feedback.topic:
            return feedback

        # Keep the first topic so later corrections do not overwrite it.
        if feedback.original_topic is None:
            feedback.original_topic = feedback.topic
        feedback.topic = topic
        self.session.commit()
        self.session.refresh(feedback)
        return feedback

    def update_priority(self, feedback: Feedback, *, priority: str) -> Feedback:
        """Cập nhật mức ưu tiên và commit thay đổi."""
        if priority == feedback.priority:
            return feedback

        feedback.priority = priority
        self.session.commit()
        self.session.refresh(feedback)
        return feedback

    def create(
        self,
        *,
        topic: str | None,
        content: str,
        topic_source: str | None,
        priority: str = "medium",
    ) -> Feedback:
        """Tạo feedback mới với topic, topic_source và priority."""
        feedback = Feedback(
            topic=topic,
            content=content,
            topic_source=topic_source,
            priority=priority,
        )
        self.session.add(feedback)
        self.session.commit()
        self.session.refresh(feedback)
        return feedback

