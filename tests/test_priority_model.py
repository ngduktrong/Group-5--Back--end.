import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.models.feedback import Feedback


def _make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return Session(), engine


def test_feedback_priority_defaults_to_medium() -> None:
    db, engine = _make_session()
    try:
        feedback = Feedback(content="Góp ý kiểm tra giá trị mặc định của priority.")
        db.add(feedback)
        db.commit()
        db.refresh(feedback)

        assert feedback.priority == "medium"
    finally:
        db.close()
        engine.dispose()


@pytest.mark.parametrize("priority", ["high", "medium", "low"])
def test_feedback_priority_accepts_valid_values(priority: str) -> None:
    db, engine = _make_session()
    try:
        feedback = Feedback(content=f"Góp ý hợp lệ với mức {priority}.", priority=priority)
        db.add(feedback)
        db.commit()
        db.refresh(feedback)

        assert feedback.priority == priority
    finally:
        db.close()
        engine.dispose()


def test_feedback_priority_rejects_invalid_value() -> None:
    db, engine = _make_session()
    try:
        feedback = Feedback(content="Góp ý với mức ưu tiên không hợp lệ.", priority="urgent")
        db.add(feedback)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    finally:
        db.close()
        engine.dispose()
