import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.feedback import Feedback


@pytest.fixture()
def isolated_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield client, TestingSessionLocal
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def _create_feedback(SessionLocal, priority: str = "medium") -> int:
    with SessionLocal() as db:
        fb = Feedback(
            content="Góp ý kiểm tra API cập nhật mức ưu tiên.",
            topic="Dự án",
            topic_source="manual",
            priority=priority,
        )
        db.add(fb)
        db.commit()
        db.refresh(fb)
        return fb.id


@pytest.mark.parametrize("new_priority", ["high", "medium", "low"])
def test_update_feedback_priority_valid(isolated_client, new_priority: str) -> None:
    client, SessionLocal = isolated_client
    feedback_id = _create_feedback(SessionLocal, priority="medium")

    response = client.patch(
        f"/api/v1/feedbacks/{feedback_id}/priority",
        json={"priority": new_priority},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == feedback_id
    assert body["priority"] == new_priority


def test_update_feedback_priority_invalid_returns_422(isolated_client) -> None:
    client, SessionLocal = isolated_client
    feedback_id = _create_feedback(SessionLocal)

    response = client.patch(
        f"/api/v1/feedbacks/{feedback_id}/priority",
        json={"priority": "urgent"},
    )

    assert response.status_code == 422


def test_update_feedback_priority_rejects_extra_field(isolated_client) -> None:
    client, SessionLocal = isolated_client
    feedback_id = _create_feedback(SessionLocal)

    response = client.patch(
        f"/api/v1/feedbacks/{feedback_id}/priority",
        json={"priority": "high", "unexpected": True},
    )

    assert response.status_code == 422


def test_update_feedback_priority_not_found_returns_404(isolated_client) -> None:
    client, _ = isolated_client

    response = client.patch(
        "/api/v1/feedbacks/999999/priority",
        json={"priority": "high"},
    )

    assert response.status_code == 404
