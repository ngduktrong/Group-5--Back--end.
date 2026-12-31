import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

from app.llm.client import LLMClient, LLMError
from app.llm.parser import normalize_confidence, parse_json_response
from app.llm.prompt import build_classification_messages

FALLBACK_TOPIC = "Khác"

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?<!\w)(?:\(?\+\d{1,3}\)?|0)(?:[\s().-]*\d){7,12}(?!\w)")


def redact(text: str) -> str:
    """Che email và số điện thoại trước khi gửi nội dung tới LLM.

    Nội dung gốc không bị thay đổi; hàm chỉ tạo chuỗi đã che dữ liệu
    để dùng trong prompt phân loại.
    """
    return PHONE.sub("[số điện thoại]", EMAIL.sub("[email]", text))


def _key(text: str) -> str:
    """Tạo khóa chuẩn để so khớp chủ đề không phân biệt hoa thường."""
    cleaned = unicodedata.normalize("NFC", text).strip().strip(".,;:!\"'")
    return cleaned.casefold()


@dataclass(frozen=True)
class ClassificationResult:
    """Kết quả phân loại chủ đề được trả về cho service tạo góp ý."""
    topic: str
    source: Literal["llm", "keyword"]
    confidence: float | None

    def __post_init__(self) -> None:
        """Chuẩn hóa confidence ngay khi tạo kết quả."""
        object.__setattr__(self, "confidence", normalize_confidence(self.confidence))


def classify_with_llm(
    content: str, topics: list[str], client: LLMClient | None = None
) -> ClassificationResult:
    """Phân loại nội dung bằng LLM và ánh xạ chủ đề về danh sách hợp lệ.

    Nội dung được che email/số điện thoại, sau đó gửi cùng prompt và danh sách
    chủ đề. Chủ đề LLM trả ngoài danh sách được chuyển thành ``Khác``.
    Lỗi gọi LLM hoặc JSON không hợp lệ được ném dưới dạng ``LLMError`` để
    service phía trên quyết định fallback sang từ khóa.
    """
    canonical = {_key(t): t for t in topics if t.strip()}
    canonical.setdefault(_key(FALLBACK_TOPIC), FALLBACK_TOPIC)
    messages = build_classification_messages(redact(content), list(canonical.values()))

    response = (client or LLMClient()).chat_completion(messages)
    try:
        parsed = parse_json_response(response)
    except (ValueError, TypeError) as exc:
        raise LLMError("LLM response JSON is malformed") from exc

    raw_topic = parsed.get("topic")
    if not isinstance(raw_topic, str):
        raise LLMError("LLM response JSON is malformed")

    return ClassificationResult(
        topic=canonical.get(_key(raw_topic), FALLBACK_TOPIC),
        source="llm",
        confidence=parsed.get("confidence"),
    )
