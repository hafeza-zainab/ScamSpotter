"""Tests for the small local evaluation runner."""

import csv
import json
from pathlib import Path

import pytest

import eval.run_eval as run_eval


FIXTURE = Path(__file__).parent / "fixtures" / "eval_sample.csv"


def test_evaluation_report_has_expected_structure_and_metric_math(monkeypatch):
    def fake_check_message(text):
        risk = "High" if "fictional bank" in text else "Low"
        return {"risk": risk, "red_flags": [{"name": "sample"}] if risk == "High" else []}

    monkeypatch.setattr(run_eval, "check_message", fake_check_message)
    report = run_eval.evaluate(FIXTURE)

    assert report["message_count"] == 6
    assert report["label_counts"] == {"scam": 3, "genuine": 3}
    assert report["confusion_matrix"] == {
        "labels": ["genuine", "scam"],
        "rows_true_columns_predicted": [[3, 0], [2, 1]],
    }
    assert report["metrics"] == {"precision": 1.0, "recall": pytest.approx(1 / 3), "f1": 0.5}
    assert len(report["misclassified"]) == 2
    assert all("risk_level" in row and "red_flags" in row for row in report["misclassified"])


def test_cli_writes_same_json_report_as_stdout(monkeypatch, tmp_path, capsys):
    output = tmp_path / "nested" / "report.json"
    monkeypatch.setattr(run_eval, "check_message", lambda _text: {"risk": "Low", "red_flags": []})

    assert run_eval.main([str(FIXTURE), "--output", str(output)]) == 0

    printed = json.loads(capsys.readouterr().out)
    assert json.loads(output.read_text(encoding="utf-8")) == printed


@pytest.mark.parametrize(
    ("header", "row", "message"),
    [
        ("text", "sample", "must contain 'text' and 'label' columns"),
        ("text,label", "sample,unknown", "label must be 'scam' or 'genuine'"),
    ],
)
def test_csv_validation_gives_clear_errors(tmp_path, header, row, message):
    path = tmp_path / "bad.csv"
    path.write_text(f"{header}\n{row}\n", encoding="utf-8")

    with pytest.raises(ValueError, match=message):
        run_eval.read_messages(path)
