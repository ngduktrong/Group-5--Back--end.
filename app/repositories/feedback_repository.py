from sqlalchemy.orm import Session

from app.models.feedback import Feedback


class FeedbackRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self, *, topic: str | None = None) -> list[Feedback]:
        query = self.session.query(Feedback)
        if topic is not None:
            query = query.filter(Feedback.topic == topic)
        return query.order_by(Feedback.created_at.desc(), Feedback.id.desc()).all()

    def get(self, feedback_id: int) -> Feedback | None:
        return self.session.get(Feedback, feedback_id)

    def update_topic(self, feedback: Feedback, *, topic: str) -> Feedback:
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

