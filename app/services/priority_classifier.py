"""Standalone rule-based priority assignment for incoming feedback.

This module is intentionally separate from topic classification (`classify`).
"""

from typing import Literal

PriorityLevel = Literal["high", "medium", "low"]

HIGH_PRIORITY_KEYWORDS: tuple[str, ...] = (
    "khẩn",
    "gấp",
    "mất điện",
    "mất mạng",
    "rò nước",
    "nguy hiểm",
    "cháy",
    "sập",
    "lỗi 500",
    "không thể",
    "chặn tiến độ",
    "hỏng hoàn toàn",
)

LOW_PRIORITY_KEYWORDS: tuple[str, ...] = (
    "đề xuất",
    "nên có thêm",
    "giao lưu",
    "rất dễ hiểu",
    "cảm ơn",
    "khen",
    "hữu ích",
    "tốt",
)


def assign_priority(text: str) -> PriorityLevel:
    """Assign a priority level ('high', 'medium', or 'low') from feedback text."""
    normalized = (text or "").strip().lower()
    if not normalized:
        return "medium"

    if any(keyword in normalized for keyword in HIGH_PRIORITY_KEYWORDS):
        return "high"

    if any(keyword in normalized for keyword in LOW_PRIORITY_KEYWORDS):
        return "low"

    return "medium"
