"""Tests for risk-consistent template explanations."""

import pytest

from explanation import explain_in_simple_words
from model import combine_score, risk_from_score


def red_flags(count: int) -> list[dict[str, str]]:
    return [
        {
            "name": f"Flag {number}",
            "explanation": f"Warning sign {number} was detected.",
        }
        for number in range(1, count + 1)
    ]


@pytest.mark.parametrize(
    ("model_score", "flag_count", "expected_risk"),
    [
        pytest.param(0.20, 0, "Low", id="low"),
        pytest.param(0.79, 1, "Medium", id="seventy-nine-percent-medium"),
        pytest.param(0.79, 2, "High", id="high"),
    ],
)
def test_explanation_uses_final_risk_level(model_score, flag_count, expected_risk):
    flags = red_flags(flag_count)
    risk = risk_from_score(combine_score(model_score, flag_count))

    text = explain_in_simple_words(flags, model_score, risk)

    assert risk == expected_risk
    assert f"{round(model_score * 100)}% scam score" in text
    assert f"rated {expected_risk}" in text
    if expected_risk in {"Low", "Medium"}:
        assert "rated High" not in text
        assert "which is high" not in text.lower()


def test_seventy_nine_percent_with_one_flag_is_described_as_medium():
    flags = red_flags(1)
    risk = risk_from_score(combine_score(0.79, len(flags)))

    text = explain_in_simple_words(flags, 0.79, risk)

    assert text.startswith(
        "The local model gives this a 79% scam score; together with 1 red flag, "
        "this is rated Medium."
    )
