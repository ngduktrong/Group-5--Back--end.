from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.feedback import (
    FeedbackCreate,
    FeedbackFilterResult,
    FeedbackPriorityUpdate,
    FeedbackRead,
    FeedbackTopicUpdate,
    InternFeedbackCreate,
)
from app.services.feedback_service import (
    create_feedback as save_feedback,
    list_feedbacks as fetch_feedbacks,
    list_feedbacks_by_topic as fetch_feedbacks_by_topic,
    update_feedback_priority as save_feedback_priority,
    update_feedback_topic as save_feedback_topic,
)


router = APIRouter(prefix="/feedbacks", tags=["feedbacks"])


@router.post("", response_model=FeedbackRead, status_code=201)
def create_feedback(feedback: FeedbackCreate, session: Session = Depends(get_db)) -> FeedbackRead:
    """Tạo góp ý chung; backend tự gán topic và topic_source."""
    return save_feedback(session, feedback)


@router.post("/intern", response_model=FeedbackRead, status_code=201)
def submit_intern_feedback(
    feedback: InternFeedbackCreate,
    session: Session = Depends(get_db),
) -> FeedbackRead:
    """Tạo góp ý thực tập sinh; topic luôn do backend gán."""
    return save_feedback(session, FeedbackCreate(content=feedback.content))


@router.patch("/{feedback_id}/topic", response_model=FeedbackRead)
def update_feedback_topic(
    data: FeedbackTopicUpdate,
    feedback_id: int = Path(le=2_147_483_647),  # PostgreSQL integer limit
    session: Session = Depends(get_db),
) -> FeedbackRead:
    """Sửa chủ đề từ màn quản lý và giữ chủ đề ban đầu."""
    try:
        feedback = save_feedback_topic(session, feedback_id, data.topic)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if feedback is None:
        raise HTTPException(status_code=404, detail="Feedback not found")
    return feedback


@router.patch("/{feedback_id}/priority", response_model=FeedbackRead)
def update_feedback_priority(
    data: FeedbackPriorityUpdate,
    feedback_id: int = Path(le=2_147_483_647),  # PostgreSQL integer limit
    session: Session = Depends(get_db),
) -> FeedbackRead:
    """Cập nhật mức ưu tiên từ màn quản lý."""
    feedback = save_feedback_priority(session, feedback_id, data.priority)
    if feedback is None:
        raise HTTPException(status_code=404, detail="Feedback not found")
    return feedback


@router.get("/management", response_model=list[FeedbackRead])
# ## Nhận newest, ưu tiên cao xuống thấp hoặc thấp lên cao từ màn quản lý.
def management_feedbacks(
    sort: Literal["newest", "priority", "priority_asc"] = Query(default="newest"),
    session: Session = Depends(get_db),
) -> list[FeedbackRead]:
    """Lấy toàn bộ góp ý theo thời gian hoặc mức ưu tiên."""
    return fetch_feedbacks(session, sort=sort)


@router.get("/owner/by-topic", response_model=FeedbackFilterResult)
# ## Lọc chủ đề cho Owner và áp dụng cùng hợp đồng sắp xếp hai chiều.
def owner_feedbacks_by_topic(
    topic: str = Query(min_length=1, max_length=255),
    sort: Literal["newest", "priority", "priority_asc"] = Query(default="newest"),
    session: Session = Depends(get_db),
) -> FeedbackFilterResult:
    """Lấy góp ý của owner theo chủ đề đã chọn."""
    normalized_topic = topic.strip()
    if not normalized_topic:
        raise HTTPException(status_code=422, detail="topic must not be blank")

    feedbacks = fetch_feedbacks_by_topic(session, normalized_topic, sort=sort)
    return FeedbackFilterResult(items=feedbacks, count=len(feedbacks))


@router.get(
    "",
    response_model=list[FeedbackRead],
    summary="List feedbacks (newest first or by priority)",
)
# ## Giữ newest mặc định và hỗ trợ cả hai chiều ưu tiên cho danh sách chung.
def list_feedbacks(
    sort: Literal["newest", "priority", "priority_asc"] = Query(default="newest"),
    session: Session = Depends(get_db),
) -> list[FeedbackRead]:
    """Lấy toàn bộ góp ý theo thứ tự mới nhất hoặc ưu tiên."""
    return fetch_feedbacks(session, sort=sort)


@router.get("/by-topic", response_model=FeedbackFilterResult)
# ## Kết hợp bộ lọc chủ đề với newest, priority hoặc priority_asc.
def list_feedbacks_by_topic(
    topic: str = Query(min_length=1, max_length=255),
    sort: Literal["newest", "priority", "priority_asc"] = Query(default="newest"),
    session: Session = Depends(get_db),
) -> FeedbackFilterResult:
    """Lọc góp ý theo chủ đề và trả số lượng kết quả."""
    normalized_topic = topic.strip()
    if not normalized_topic:
        raise HTTPException(status_code=422, detail="topic must not be blank")

    feedbacks = fetch_feedbacks_by_topic(session, normalized_topic, sort=sort)
    return FeedbackFilterResult(items=feedbacks, count=len(feedbacks))

