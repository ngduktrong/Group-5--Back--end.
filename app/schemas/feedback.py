from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class FeedbackCreate(BaseModel):
    content: str = Field(
        min_length=10,
        max_length=1000,
        description="Feedback text; whitespace-only values are not accepted.",
    )

    model_config = ConfigDict(extra="forbid")

    @field_validator("content", mode="before")
    @classmethod
    def normalize_content(cls, value: object) -> object:
        """Bỏ khoảng trắng đầu/cuối và từ chối nội dung rỗng."""
        if not isinstance(value, str):
            return value

        value = value.strip()

        if not value:
            raise ValueError("content must contain at least one non-whitespace character")

        return value


class InternFeedbackCreate(BaseModel):
    content: str = Field(min_length=10, max_length=1000, description="Intern feedback text.")

    model_config = ConfigDict(extra="forbid")

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, value: str) -> str:
        """Chuẩn hóa nội dung thực tập sinh và từ chối chuỗi rỗng."""
        value = value.strip()
        if not value:
            raise ValueError("content must contain at least one non-whitespace character")
        return value


PriorityLevel = Literal["high", "medium", "low"]


class FeedbackTopicUpdate(BaseModel):
    topic: str = Field(min_length=1, max_length=255, description="Name of an existing topic.")

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class FeedbackPriorityUpdate(BaseModel):
    priority: PriorityLevel = Field(description="Priority level: high, medium, or low.")

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class FeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    topic: str | None = None
    created_at: datetime


class FeedbackRead(FeedbackResponse):
    """Schema response đầy đủ của một góp ý."""
    original_topic: str | None = None
    topic_source: Literal["manual", "classified", "keyword", "llm"] | None = None
    priority: PriorityLevel = "medium"
    updated_at: datetime | None = None


class FeedbackFilterResult(BaseModel):
    """Kết quả lọc góp ý kèm tổng số phần tử."""
    items: list[FeedbackRead]
    count: int

