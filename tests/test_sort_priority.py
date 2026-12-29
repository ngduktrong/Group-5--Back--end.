from datetime import datetime, timezone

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


def _seed_priorities(SessionLocal):
    with SessionLocal() as db:
        low_newest = Feedback(
            content="Góp ý thấp nhưng mới nhất.",
            topic="Dự án",
            topic_source="manual",
            priority="low",
            created_at=datetime(2026, 12, 29, 10, 0, tzinfo=timezone.utc),
            updated_at=datetime(2026, 12, 29, 10, 0, tzinfo=timezone.utc),
        )
        medium_mid = Feedback(
            content="Góp ý trung bình ở giữa.",
            topic="Dự án",
            topic_source="manual",
            priority="medium",
            created_at=datetime(2026, 12, 28, 10, 0, tzinfo=timezone.utc),
            updated_at=datetime(2026, 12, 28, 10, 0, tzinfo=timezone.utc),
        )
        high_older = Feedback(
            content="Góp ý khẩn cấp cũ hơn.",
            topic="Dự án",
            topic_source="manual",
            priority="high",
            created_at=datetime(2026, 12, 27, 9, 0, tzinfo=timezone.utc),
            updated_at=datetime(2026, 12, 27, 9, 0, tzinfo=timezone.utc),
        )
        high_newer = Feedback(
            content="Góp ý khẩn cấp mới hơn.",
            topic="Mentor",
            topic_source="manual",
            priority="high",
            created_at=datetime(2026, 12, 28, 8, 0, tzinfo=timezone.utc),
            updated_at=datetime(2026, 12, 28, 8, 0, tzinfo=timezone.utc),
        )
        db.add_all([low_newest, medium_mid, high_older, high_newer])
        db.commit()
        return {
            "low_newest": low_newest.id,
            "medium_mid": medium_mid.id,
            "high_older": high_older.id,
            "high_newer": high_newer.id,
        }


def test_list_feedbacks_sort_by_priority(isolated_client) -> None:
    client, SessionLocal = isolated_client
    ids = _seed_priorities(SessionLocal)

    response = client.get("/api/v1/feedbacks?sort=priority")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [
        ids["high_newer"],
        ids["high_older"],
        ids["medium_mid"],
        ids["low_newest"],
    ]


def test_management_and_by_topic_sort_by_priority(isolated_client) -> None:
    client, SessionLocal = isolated_client
    ids = _seed_priorities(SessionLocal)

    mgmt = client.get("/api/v1/feedbacks/management?sort=priority")
    assert mgmt.status_code == 200
    assert [item["id"] for item in mgmt.json()] == [
        ids["high_newer"],
        ids["high_older"],
        ids["medium_mid"],
        ids["low_newest"],
    ]

    by_topic = client.get("/api/v1/feedbacks/by-topic?topic=D%E1%BB%B1%20%C3%A1n&sort=priority")
    assert by_topic.status_code == 200
    assert [item["id"] for item in by_topic.json()["items"]] == [
        ids["high_older"],
        ids["medium_mid"],
        ids["low_newest"],
    ]


def test_list_feedbacks_invalid_sort_returns_422(isolated_client) -> None:
    client, _ = isolated_client

    response = client.get("/api/v1/feedbacks?sort=invalid")

    assert response.status_code == 422
