import argparse
import csv
import hashlib
import json
import sys
import time
from collections.abc import Callable
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from app.services.topic_classifier import KEYWORDS_FILE, classify, topic_names
from app.llm.classification import classify_with_llm
from app.llm.client import LLMClient, LLMError
from app.llm.prompt import PROMPT_VERSION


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


def evaluate_classifier(
    samples: list[dict[str, str]],
    classifier: Callable[[str], str],
) -> tuple[dict[str, dict[str, int]], list[dict[str, object]], int, float]:
    """Chạy classifier trên toàn bộ mẫu và trả confusion, sai lệch, đúng, thời gian."""
    confusion = {
        actual: {predicted: 0 for predicted in [*LABELS, "ERROR"]}
        for actual in LABELS
    }
    mistakes: list[dict[str, object]] = []
    correct = 0
    start = time.perf_counter()

    for row in samples:
        actual = row["expected_topic"]
        try:
            predicted = classifier(row["input"])
        except LLMError as exc:
            confusion[actual]["ERROR"] += 1
            mistakes.append({
                "id": int(row["id"]),
                "input": row["input"],
                "expected_topic": actual,
                "predicted_topic": None,
                "error": str(exc),
            })
            continue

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
    return confusion, mistakes, correct, elapsed


def evaluate_llm(
    samples: list[dict[str, str]],
    client: LLMClient,
) -> tuple[dict[str, dict[str, int]], list[dict[str, object]], int, float]:
    """Chạy LLM trực tiếp; lỗi request/response được ghi riêng, không fallback."""
    confusion = {
        actual: {predicted: 0 for predicted in [*LABELS, "ERROR"]}
        for actual in LABELS
    }
    mistakes: list[dict[str, object]] = []
    correct = 0
    start = time.perf_counter()

    for row in samples:
        actual = row["expected_topic"]
        try:
            result = classify_with_llm(row["input"], LABELS, client=client)
            predicted = result.topic
        except LLMError as exc:
            confusion[actual]["ERROR"] += 1
            mistakes.append({
                "id": int(row["id"]),
                "input": row["input"],
                "expected_topic": actual,
                "predicted_topic": None,
                "error": str(exc),
            })
            continue

        if predicted not in LABELS:
            raise SystemExit(f"LLM trả nhãn không hợp lệ: {predicted!r}")

        confusion[actual][predicted] += 1
        if predicted == actual:
            correct += 1
        else:
            mistakes.append({
                "id": int(row["id"]),
                "input": row["input"],
                "expected_topic": actual,
                "predicted_topic": predicted,
                "confidence": result.confidence,
            })

    elapsed = time.perf_counter() - start
    return confusion, mistakes, correct, elapsed


def main() -> None:
    parser = argparse.ArgumentParser(
        description="So sánh phân loại chủ đề bằng từ khóa và LLM trên 300 câu."
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Đường dẫn lưu báo cáo JSON; mặc định chỉ in ra màn hình.",
    )
    parser.add_argument(
        "--llm-limit",
        type=int,
        default=300,
        help="Số mẫu tối đa cần đánh giá; mặc định 300.",
    )
    args = parser.parse_args()

    if args.llm_limit < 1:
        raise SystemExit("--llm-limit phải lớn hơn hoặc bằng 1.")

    try:
        samples = load_samples(DATA_FILE)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Lỗi dữ liệu: {exc}") from exc

    samples = samples[:args.llm_limit]
    llm_client = LLMClient()
    if not llm_client.is_configured():
        raise SystemExit(
            "LLM chưa cấu hình đủ: cần LLM_API_KEY, LLM_MODEL và LLM_BASE_URL."
        )

    keyword_confusion, keyword_mistakes, keyword_correct, keyword_elapsed = (
        evaluate_classifier(samples, classify)
    )
    llm_confusion, llm_mistakes, llm_correct, llm_elapsed = evaluate_llm(
        samples, llm_client
    )

    keyword_per_topic, keyword_macro_f1 = calculate_metrics(keyword_confusion)
    llm_per_topic, llm_macro_f1 = calculate_metrics(llm_confusion)
    keyword_accuracy = keyword_correct / len(samples)
    llm_accuracy = llm_correct / len(samples)
    llm_error_count = sum(
        confusion["ERROR"] for confusion in llm_confusion.values()
    )

    result = {
        "dataset": str(DATA_FILE.relative_to(PROJECT_ROOT)),
        "sample_count": len(samples),
        "id_range": [1, 300],
        "keyword_file_sha256": hashlib.sha256(
            KEYWORDS_FILE.read_bytes()
        ).hexdigest(),
        "keyword": {
            "accuracy": keyword_accuracy,
            "macro_f1": keyword_macro_f1,
            "elapsed_seconds": keyword_elapsed,
            "average_seconds_per_sample": keyword_elapsed / len(samples),
            "per_topic": keyword_per_topic,
            "confusion_matrix": keyword_confusion,
            "mistakes": keyword_mistakes,
        },
        "llm": {
            "model": llm_client.model,
            "base_url": llm_client.base_url,
            "prompt_version": PROMPT_VERSION,
            "timeout_seconds": llm_client.timeout,
            "max_retries": llm_client.max_retries,
            "accuracy": llm_accuracy,
            "macro_f1": llm_macro_f1,
            "elapsed_seconds": llm_elapsed,
            "average_seconds_per_sample": llm_elapsed / len(samples),
            "error_count": llm_error_count,
            "per_topic": llm_per_topic,
            "confusion_matrix": llm_confusion,
            "mistakes": llm_mistakes,
        },
        "comparison": {
            "accuracy_difference": llm_accuracy - keyword_accuracy,
            "macro_f1_difference": llm_macro_f1 - keyword_macro_f1,
        },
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