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


# ## Kiểm tra sắp xếp ổn định theo ID khi hai góp ý có cùng mức và thời gian gửi.
@pytest.mark.parametrize("path", ["", "/management", "/by-topic", "/owner/by-topic"])
@pytest.mark.parametrize("sort", ["priority", "priority_asc"])
def test_priority_ties_and_topic_filter(isolated_client, path: str, sort: str) -> None:
    client, SessionLocal = isolated_client
    timestamp = datetime(2026, 12, 30, 8, 0, tzinfo=timezone.utc)
    with SessionLocal() as db:
        rows = [Feedback(content=f"Góp ý kiểm thử {index}", topic=topic, topic_source="manual",
                         priority=priority, created_at=timestamp, updated_at=timestamp)
                for index, (priority, topic) in enumerate([
                    ("low", "Dự án"), ("high", "Dự án"), ("medium", "Dự án"),
                    ("high", "Dự án"), ("high", "Mentor"), ("low", "Dự án")])]
        db.add_all(rows)
        db.commit()
        ids = [row.id for row in rows]
    params = {"sort": sort}
    filtered = path.endswith("by-topic")
    if filtered:
        params["topic"] = "Dự án"
    response = client.get(f"/api/v1/feedbacks{path}", params=params)
    assert response.status_code == 200
    payload = response.json()
    items = payload["items"] if filtered else payload
    expected = [ids[4], ids[3], ids[1], ids[2], ids[5], ids[0]] if sort == "priority" else [
        ids[5], ids[0], ids[2], ids[4], ids[3], ids[1]]
    if filtered:
        expected.remove(ids[4])
    assert [item["id"] for item in items] == expected
    if filtered:
        assert payload["count"] == 5
        assert all(item["topic"] == "Dự án" for item in items)


# ## Đổi ưu tiên phải được lưu thật và xuất hiện đúng vị trí khi tải lại danh sách.
def test_update_priority_persists_and_reorders(isolated_client) -> None:
    client, SessionLocal = isolated_client
    ids = _seed_priorities(SessionLocal)
    response = client.patch(f"/api/v1/feedbacks/{ids['low_newest']}/priority", json={"priority": "high"})
    assert response.status_code == 200
    with SessionLocal() as db:
        saved = db.get(Feedback, ids["low_newest"])
        assert saved.priority == "high"
        assert saved.topic == "Dự án"
        assert saved.content == "Góp ý thấp nhưng mới nhất."
    result = client.get("/api/v1/feedbacks", params={"sort": "priority"})
    assert result.status_code == 200
    assert result.json()[0]["id"] == ids["low_newest"]


# ## Tham số sai không được âm thầm trả về một thứ tự khác với yêu cầu.
@pytest.mark.parametrize("path", ["", "/management", "/by-topic", "/owner/by-topic"])
@pytest.mark.parametrize("sort", ["invalid", "oldest"])
def test_invalid_sort_on_all_list_routes(isolated_client, path: str, sort: str) -> None:
    client, _ = isolated_client
    response = client.get(f"/api/v1/feedbacks{path}", params={"topic": "Mentor", "sort": sort})
    assert response.status_code == 422


# ## Chủ đề không có dữ liệu vẫn trả kết quả rỗng hợp lệ khi bật sắp xếp ưu tiên.
@pytest.mark.parametrize("path", ["/by-topic", "/owner/by-topic"])
@pytest.mark.parametrize("sort", ["priority", "priority_asc"])
def test_priority_sort_empty_topic(isolated_client, path: str, sort: str) -> None:
    client, SessionLocal = isolated_client
    _seed_priorities(SessionLocal)
    response = client.get(f"/api/v1/feedbacks{path}", params={"topic": "Chưa có", "sort": sort})
    assert response.status_code == 200
    assert response.json() == {"items": [], "count": 0}


# ## Chọn lại mới nhất phải khôi phục thứ tự thời gian, không giữ thứ tự ưu tiên.
@pytest.mark.parametrize("sort,first_key", [("priority", "high_newer"), ("priority_asc", "low_newest")])
def test_switch_back_to_newest(isolated_client, sort: str, first_key: str) -> None:
    client, SessionLocal = isolated_client
    ids = _seed_priorities(SessionLocal)
    assert client.get("/api/v1/feedbacks", params={"sort": sort}).json()[0]["id"] == ids[first_key]
    for params in [{}, {"sort": "newest"}]:
        response = client.get("/api/v1/feedbacks", params=params)
        assert response.status_code == 200
        assert [item["id"] for item in response.json()] == [
            ids["low_newest"], ids["medium_mid"], ids["high_newer"], ids["high_older"]]


# ## Thấp lên cao chỉ đảo mức ưu tiên, không đảo thứ tự thời gian giữa hai góp ý high.
def test_priority_ascending_keeps_newest_first_within_level(isolated_client) -> None:
    client, SessionLocal = isolated_client
    ids = _seed_priorities(SessionLocal)
    response = client.get("/api/v1/feedbacks", params={"sort": "priority_asc"})
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [
        ids["low_newest"], ids["medium_mid"], ids["high_newer"], ids["high_older"]]
