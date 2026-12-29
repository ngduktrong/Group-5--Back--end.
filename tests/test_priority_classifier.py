import pytest

from app.services.priority_classifier import assign_priority


@pytest.mark.parametrize(
    "text",
    [
        "Mất điện toàn phòng lab từ sáng, cả nhóm không làm việc được.",
        "Phòng thực tập bị rò nước gần ổ điện rất nguy hiểm.",
        "API nộp báo cáo bị lỗi 500 liên tục, cần xử lý GẤP.",
    ],
)
def test_assign_priority_high(text: str) -> None:
    assert assign_priority(text) == "high"


@pytest.mark.parametrize(
    "text",
    [
        "Điều hòa phòng buổi chiều hơi nóng.",
        "Lịch họp đồng bộ buổi sáng đôi khi trùng giờ học trên trường.",
        "   ",
    ],
)
def test_assign_priority_medium(text: str) -> None:
    assert assign_priority(text) == "medium"


@pytest.mark.parametrize(
    "text",
    [
        "Đề xuất mở thêm kênh chia sẻ tài liệu tự học.",
        "Mong có thêm buổi giao lưu giữa các nhóm thực tập.",
        "Mentor giải thích quy trình làm việc rất dễ hiểu, cảm ơn mentor.",
    ],
)
def test_assign_priority_low(text: str) -> None:
    assert assign_priority(text) == "low"
