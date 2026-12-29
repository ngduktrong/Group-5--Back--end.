import argparse
import csv
import hashlib
import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.topic_classifier import KEYWORDS_FILE, classify, topic_names


DATA_FILE = PROJECT_ROOT / "tests" / "data" / "eval_200.csv"
LABELS = topic_names()
EXPECTED_IDS = set(range(1, 301))


def load_samples(path: Path) -> list[dict[str, str]]:
    required_columns = {"id", "input", "expected_topic"}

    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            raise ValueError(
                f"CSV phải có các cột: {', '.join(sorted(required_columns))}"
            )
        rows = list(reader)

    samples_by_id: dict[int, dict[str, str]] = {}
    for row in rows:
        try:
            sample_id = int(row["id"])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"ID không hợp lệ: {row.get('id')!r}") from exc

        if sample_id in samples_by_id:
            raise ValueError(f"ID bị trùng: {sample_id}")
        if not row["input"].strip():
            raise ValueError(f"ID {sample_id} không có nội dung")
        if row["expected_topic"] not in LABELS:
            raise ValueError(
                f"ID {sample_id} có nhãn không hợp lệ: {row['expected_topic']!r}"
            )

        samples_by_id[sample_id] = row

    actual_ids = set(samples_by_id)
    if actual_ids != EXPECTED_IDS:
        missing = sorted(EXPECTED_IDS - actual_ids)
        extra = sorted(actual_ids - EXPECTED_IDS)
        raise ValueError(f"Sai tập ID. Thiếu: {missing}; ngoài phạm vi: {extra}")

    return [samples_by_id[sample_id] for sample_id in sorted(samples_by_id)]


def calculate_metrics(
    confusion: dict[str, dict[str, int]],
) -> tuple[dict[str, dict[str, float | int]], float]:
    per_topic: dict[str, dict[str, float | int]] = {}
    f1_scores: list[float] = []

    for label in LABELS:
        true_positive = confusion[label][label]
        actual_count = sum(confusion[label].values())
        predicted_count = sum(confusion[actual][label] for actual in LABELS)

        precision = true_positive / predicted_count if predicted_count else 0.0
        recall = true_positive / actual_count if actual_count else 0.0
        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall
            else 0.0
        )

        per_topic[label] = {
            "support": actual_count,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }
        f1_scores.append(f1)

    macro_f1 = sum(f1_scores) / len(f1_scores) if f1_scores else 0.0
    return per_topic, macro_f1


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Đánh giá bộ phân loại chủ đề bằng từ khóa trên 300 câu."
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Đường dẫn lưu báo cáo JSON; mặc định chỉ in ra màn hình.",
    )
    args = parser.parse_args()

    try:
        samples = load_samples(DATA_FILE)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Lỗi dữ liệu: {exc}") from exc

    confusion = {
        actual: {predicted: 0 for predicted in LABELS}
        for actual in LABELS
    }
    mistakes = []
    correct = 0

    start = time.perf_counter()
    for row in samples:
        actual = row["expected_topic"]
        predicted = classify(row["input"])

        if predicted not in LABELS:
            raise SystemExit(f"Classifier trả nhãn không hợp lệ: {predicted!r}")

        confusion[actual][predicted] += 1
        if predicted == actual:
            correct += 1
        else:
            mistakes.append({
                "id": int(row["id"]),
                "input": row["input"],
                "expected_topic": actual,
                "predicted_topic": predicted,
            })
    elapsed = time.perf_counter() - start

    per_topic, macro_f1 = calculate_metrics(confusion)
    result = {
        "dataset": str(DATA_FILE.relative_to(PROJECT_ROOT)),
        "sample_count": len(samples),
        "id_range": [1, 300],
        "keyword_file_sha256": hashlib.sha256(
            KEYWORDS_FILE.read_bytes()
        ).hexdigest(),
        "accuracy": correct / len(samples),
        "macro_f1": macro_f1,
        "elapsed_seconds": elapsed,
        "average_seconds_per_sample": elapsed / len(samples),
        "per_topic": per_topic,
        "confusion_matrix": confusion,
        "mistakes": mistakes,
    }

    report = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report + "\n", encoding="utf-8")
        print(f"Đã lưu báo cáo: {args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()