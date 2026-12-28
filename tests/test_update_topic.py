from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.seed import SAMPLE_TOPICS
from app.db.session import get_db
from app.main import app
from app.models.topic import Topic
from app.core.config import settings


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setattr(settings, "llm_api_key", "")
    monkeypatch.setattr(settings, "llm_model", "")
    monkeypatch.setattr(settings, "llm_base_url", "")
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    test_session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    with test_session() as session:
        session.add_all(Topic(name=name) for name in SAMPLE_TOPICS)
        session.commit()

    def override_get_db():
        with test_session() as session:
            yield session

    monkeypatch.setitem(app.dependency_overrides, get_db, override_get_db)
    yield TestClient(app)
    engine.dispose()


@pytest.fixture()
def feedback(client: TestClient) -> dict:
    response = client.post("/api/v1/feedbacks", json={"content": "Wifi tầng 4 hay bị rớt mạng."})
    assert response.status_code == 201
    assert response.json()["topic"] == "Cơ sở vật chất"
    return response.json()


def update_topic(client: TestClient, feedback_id: int, body: dict):
    return client.patch(f"/api/v1/feedbacks/{feedback_id}/topic", json=body)


def stored(client: TestClient, feedback_id: int) -> dict:
    return next(f for f in client.get("/api/v1/feedbacks").json() if f["id"] == feedback_id)


def test_new_feedback_has_no_original_topic(feedback: dict) -> None:
    assert feedback["original_topic"] is None


def test_update_topic_changes_topic_and_keeps_original(client: TestClient, feedback: dict) -> None:
    response = update_topic(client, feedback["id"], {"topic": "Mentor"})

    assert response.status_code == 200
    body = response.json()
    assert body["topic"] == "Mentor"
    assert body["original_topic"] == "Cơ sở vật chất"
    assert body["topic_source"] == "classified"
    assert body["content"] == feedback["content"]
    assert stored(client, feedback["id"]) == body


def test_second_update_keeps_first_original_topic(client: TestClient, feedback: dict) -> None:
    update_topic(client, feedback["id"], {"topic": "Mentor"})
    response = update_topic(client, feedback["id"], {"topic": "Dự án"})

    assert response.json()["topic"] == "Dự án"
    assert response.json()["original_topic"] == "Cơ sở vật chất"


def test_same_topic_is_not_recorded_as_correction(client: TestClient, feedback: dict) -> None:
    response = update_topic(client, feedback["id"], {"topic": "Cơ sở vật chất"})

    assert response.status_code == 200
    assert response.json() == feedback


def test_topic_is_trimmed(client: TestClient, feedback: dict) -> None:
    response = update_topic(client, feedback["id"], {"topic": "  Mentor  "})

    assert response.status_code == 200
    assert response.json()["topic"] == "Mentor"


@pytest.mark.parametrize(
    "body",
    [
        {"topic": "Căn tin"},
        {"topic": "mentor"},
        {"topic": "   "},
        {"topic": None},
        {},
        {"topic": "Mentor", "original_topic": "Khác"},
    ],
)
def test_invalid_topic_is_rejected_without_changes(
    client: TestClient, feedback: dict, body: dict
) -> None:
    response = update_topic(client, feedback["id"], body)

    assert response.status_code == 422
    assert stored(client, feedback["id"]) == feedback


def test_missing_feedback_returns_404(client: TestClient) -> None:
    response = update_topic(client, 999, {"topic": "Mentor"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Feedback not found"}


def test_feedback_id_out_of_integer_range_is_rejected(client: TestClient) -> None:
    assert update_topic(client, 99_999_999_999, {"topic": "Mentor"}).status_code == 422


def test_filter_uses_updated_topic(client: TestClient, feedback: dict) -> None:
    update_topic(client, feedback["id"], {"topic": "Mentor"})

    def by_topic(topic: str) -> dict:
        return client.get("/api/v1/feedbacks/by-topic", params={"topic": topic}).json()

    assert [f["id"] for f in by_topic("Mentor")["items"]] == [feedback["id"]]
    assert by_topic("Cơ sở vật chất") == {"items": [], "count": 0}
