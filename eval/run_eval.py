"""Evaluate ScamSpotter on a labeled CSV without training the model."""

import argparse
import csv
import json
import sys
from pathlib import Path

from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score

# Allow the documented ``python eval/run_eval.py`` command to import root modules.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from model import check_message


VALID_LABELS = {"scam", "genuine"}


def read_messages(path: Path) -> list[dict[str, str]]:
    """Read and validate the evaluation CSV."""
    try:
        with path.open(encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            if reader.fieldnames is None or not {"text", "label"}.issubset(reader.fieldnames):
                raise ValueError("CSV must contain 'text' and 'label' columns.")
            rows = list(reader)
    except OSError as exc:
        raise ValueError(f"Could not read CSV file '{path}': {exc}") from exc

    if not rows:
        raise ValueError("CSV must contain at least one message.")
    for row_number, row in enumerate(rows, start=2):
        text = row.get("text")
        label = row.get("label")
        if text is None or not text.strip():
            raise ValueError(f"Row {row_number}: 'text' must not be empty.")
        if label not in VALID_LABELS:
            raise ValueError(
                f"Row {row_number}: label must be 'scam' or 'genuine'; got {label!r}."
            )
    return rows


def evaluate(path: Path) -> dict:
    """Run existing rules and saved classifier against each row."""
    rows = read_messages(path)
    results = []
    for row in rows:
        analysis = check_message(row["text"])
        predicted = "scam" if analysis["risk"] in {"Medium", "High"} else "genuine"
        results.append({
            "text": row["text"],
            "true_label": row["label"],
            "predicted_label": predicted,
            "risk_level": analysis["risk"],
            "red_flags": analysis["red_flags"],
            "misclassified": row["label"] != predicted,
        })

    truth = [row["label"] for row in rows]
    predicted = [result["predicted_label"] for result in results]
    return {
        "message_count": len(rows),
        "label_counts": {label: sum(item == label for item in truth) for label in ("scam", "genuine")},
        "metrics": {
            "precision": precision_score(truth, predicted, pos_label="scam", zero_division=0),
            "recall": recall_score(truth, predicted, pos_label="scam", zero_division=0),
            "f1": f1_score(truth, predicted, pos_label="scam", zero_division=0),
        },
        "confusion_matrix": {
            "labels": ["genuine", "scam"],
            "rows_true_columns_predicted": confusion_matrix(
                truth, predicted, labels=["genuine", "scam"]
            ).tolist(),
        },
        "results": results,
        "misclassified": [result for result in results if result["misclassified"]],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", nargs="?", type=Path, default=Path("eval/messages.csv"))
    parser.add_argument("--output", "-o", type=Path, help="Write the JSON report to this path.")
    args = parser.parse_args(argv)

    try:
        report = evaluate(args.csv_path)
    except ValueError as exc:
        parser.error(str(exc))

    formatted = json.dumps(report, indent=2, ensure_ascii=False)
    print(formatted)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(formatted + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
