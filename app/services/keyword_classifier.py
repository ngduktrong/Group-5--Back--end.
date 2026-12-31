
import json
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.llm.classification import ClassificationResult

KEYWORDS_PATH = Path(__file__).resolve().parents[1] / "core" / "topic_keywords_v2.json"
FALLBACK_TOPIC = "Khác"

STRONG_WEIGHT = 3.0
WEAK_WEIGHT = 1.0
HEAD_MULTIPLIER = 2.0   # điểm mệnh đề đầu được cộng thêm (nhân 2 tổng cộng)
MIN_SCORE = 2.0         # dưới ngưỡng này coi là không đủ căn cứ -> Khác
TIE_ORDER = ["Cơ sở vật chất", "Mentor", "Lịch học", "Dự án"]

# Dùng trên văn bản đã bỏ dấu, nên viết không dấu.
HEAD_SPLIT = re.compile(
    r"[,;.!?]|\bkhien\b|\blam cho\b|\bdan den\b|\banh huong\b|\bnhung\b|\bvi vay\b|\bdo do\b"
)


@dataclass(frozen=True)
class KeywordResult:
    topic: str
    score: float
    margin: float  # chênh lệch với chủ đề đứng thứ hai; càng lớn càng chắc


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text).casefold().replace("đ", "d")
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", text).strip()


def _clean(text: str) -> str:
    """Bỏ dấu câu, bao hai đầu bằng khoảng trắng để khớp theo ranh giới từ."""
    return " " + re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", text)).strip() + " "


@lru_cache
def _load_keywords() -> dict[str, dict[str, list[str]]]:
    raw = json.loads(KEYWORDS_PATH.read_text(encoding="utf-8"))
    return {
        unicodedata.normalize("NFC", topic): {
            level: [_clean(_normalize(p)) for p in cfg.get(level, [])]
            for level in ("strong", "weak")
        }
        for topic, cfg in raw.items()
    }


def _score_clause(clause: str, cfg: dict[str, list[str]]) -> float:
    strong = sum(STRONG_WEIGHT for p in cfg["strong"] if p in clause)
    weak = sum(WEAK_WEIGHT for p in cfg["weak"] if p in clause)
    return strong + weak


def classify_keyword(text: str) -> KeywordResult:
    normalized = _normalize(text)
    parts = HEAD_SPLIT.split(normalized, maxsplit=1)
    head = _clean(parts[0]) if len(parts) > 1 and len(parts[0].split()) >= 2 else None
    whole = _clean(normalized)

    scores: dict[str, float] = {}
    for topic, cfg in _load_keywords().items():
        score = _score_clause(whole, cfg)
        if head:
            score += (HEAD_MULTIPLIER - 1) * _score_clause(head, cfg)
        scores[topic] = score

    def rank(topic: str) -> tuple[float, int]:
        order = TIE_ORDER.index(topic) if topic in TIE_ORDER else len(TIE_ORDER)
        return (-scores[topic], order)

    ranked = sorted(scores, key=rank)
    best = ranked[0]
    second_score = scores[ranked[1]] if len(ranked) > 1 else 0.0
    if scores[best] < MIN_SCORE:
        return KeywordResult(FALLBACK_TOPIC, scores[best], 0.0)
    return KeywordResult(best, scores[best], scores[best] - second_score)


def classify_by_keyword(content: str, topics: list[str]) -> ClassificationResult:
    """Phân loại bằng keyword v2 và trả source ``keyword``."""
    available_topics = {topic.strip() for topic in topics if topic.strip()}
    if FALLBACK_TOPIC not in available_topics:
        raise ValueError(
            f"Required fallback topic {FALLBACK_TOPIC!r} is missing from the database"
        )

    detected_topic = classify_keyword(content).topic
    if detected_topic not in available_topics:
        detected_topic = FALLBACK_TOPIC

    return ClassificationResult(
        topic=detected_topic,
        source="keyword",
        confidence=None,
    )