"""API thật với SQLite trong bộ nhớ cho kiểm thử SCRUM-104; không dùng DB của nhóm."""

import os
from datetime import datetime, timezone

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["LLM_API_KEY"] = ""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import uvicorn

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.feedback import Feedback
from app.models.topic import Topic


# ## Tạo database dùng chung giữa các request nhưng chỉ tồn tại trong tiến trình kiểm thử.
def build_test_database():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    with factory() as db:
        db.add_all([Topic(name=name) for name in ("Mentor", "Dự án", "Chưa có dữ liệu")])
        for index in range(24):
            priority = ("high", "medium", "low")[index % 3]
            db.add(Feedback(content=f"Kiểm thử {priority} #{index + 1}", priority=priority,
                            topic="Mentor" if index % 2 else "Dự án", topic_source="manual",
                            created_at=datetime(2026, 12, 29, index, tzinfo=timezone.utc)))
        db.commit()
    return engine, factory


# ## Chạy router thật trên localhost; mọi thao tác chỉ thay đổi dữ liệu giả trong bộ nhớ.
def main():
    engine, factory = build_test_database()

    # ## Cấp session test cho từng request, không mở session từ cấu hình môi trường thật.
    def test_session():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = test_session
    try:
        uvicorn.run(app, host="127.0.0.1", port=8009, log_level="info")
    finally:
        app.dependency_overrides.pop(get_db, None)
        engine.dispose()


if __name__ == "__main__":
    main()
