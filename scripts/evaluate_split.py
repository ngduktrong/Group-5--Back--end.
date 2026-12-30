"""Đo bộ phân loại từ khoá trên tập dev/test được tách cố định (70/30 theo chủ đề).

Chạy từ gốc repo backend:
    python -m scripts.evaluate_split dev
    python -m scripts.evaluate_split test

Quy tắc: chỉ nhìn danh sách câu sai của tập dev. Tập test chỉ in tổng hợp,
để con số cuối không bị "học thuộc" từ chính tập đo.
"""

import csv
import random
import sys
import unicodedata
from collections import Counter
from pathlib import Path

from app.services.keyword_classifier import classify_keyword


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

DATA = Path("tests/data/eval_200.csv")
REPORT_DIR = Path("reports")
SEED = 20261230
TRAIN_RATIO = 0.7
TOPICS = ["Cơ sở vật chất", "Lịch học", "Dự án", "Mentor", "Khác"]


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text).strip()


def load_rows() -> list[dict[str, str]]:
    with DATA.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        row["expected_topic"] = nfc(row["expected_topic"])
    return rows


def split_rows(rows: list[dict[str, str]]) -> tuple[list[dict], list[dict]]:
    rng = random.Random(SEED)
    by_topic: dict[str, list[dict]] = {}
    for row in rows:
        by_topic.setdefault(row["expected_topic"], []).append(row)
    dev: list[dict] = []
    test: list[dict] = []
    for topic in sorted(by_topic):
        items = sorted(by_topic[topic], key=lambda row: int(row["id"]))
        rng.shuffle(items)
        cut = int(len(items) * TRAIN_RATIO)
        dev += items[:cut]
        test += items[cut:]
    return dev, test


def evaluate(rows: list[dict]) -> tuple[list[str], list[str]]:
    gold = [row["expected_topic"] for row in rows]
    pred = [classify_keyword(row["input"]).topic for row in rows]
    return gold, pred


def f1_per_topic(
    gold: list[str], pred: list[str]
) -> dict[str, tuple[float, float, float]]:
    out = {}
    for topic in TOPICS:
        tp = sum(g == topic and p == topic for g, p in zip(gold, pred))
        fp = sum(g != topic and p == topic for g, p in zip(gold, pred))
        fn = sum(g == topic and p != topic for g, p in zip(gold, pred))
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall
            else 0.0
        )
        out[topic] = (precision, recall, f1)
    return out


def main(part: str) -> None:
    dev, test = split_rows(load_rows())
    rows = dev if part == "dev" else test
    gold, pred = evaluate(rows)
    accuracy = sum(g == p for g, p in zip(gold, pred)) / len(rows)
    per_topic = f1_per_topic(gold, pred)
    macro_f1 = sum(value[2] for value in per_topic.values()) / len(per_topic)

    print(f"Tập {part}: {len(rows)} câu")
    print(f"Accuracy: {accuracy:.3f}   Macro-F1: {macro_f1:.3f}")
    for topic, (precision, recall, f1) in per_topic.items():
        print(
            f"  {topic:<16} precision={precision:.2f} "
            f"recall={recall:.2f} f1={f1:.2f}"
        )
    confusions = Counter((g, p) for g, p in zip(gold, pred) if g != p)
    print("Các cặp nhầm nhiều nhất (nhãn chuẩn -> dự đoán):")
    for (gold_topic, predicted_topic), count in confusions.most_common(8):
        print(f"  {gold_topic} -> {predicted_topic}: {count}")

    if part == "dev":
        REPORT_DIR.mkdir(exist_ok=True)
        path = REPORT_DIR / "keyword-v2-dev-wrong.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "input", "expected_topic", "predicted"])
            for row, predicted in zip(rows, pred):
                if row["expected_topic"] != predicted:
                    writer.writerow([
                        row["id"],
                        row["input"],
                        row["expected_topic"],
                        predicted,
                    ])
        print(f"Đã ghi các câu sai của dev vào {path}")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"dev", "test"}:
        raise SystemExit("Dùng: python -m scripts.evaluate_split dev|test")
    main(sys.argv[1])
