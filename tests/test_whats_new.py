"""Tests for visible release-difference messaging in the app and guided demo."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

import demo


def test_whats_new_summary_names_the_real_differences_and_non_changes():
    summary = demo.whats_new_markdown()

    assert "STEM2Connect" in summary
    assert "70-message" in summary
    assert "precision **0.826**" in summary
    assert "genuine electricity bill rated High" in summary
    assert "en-GB-SoniaNeural" in summary
    assert "classifier and its 400-message training data" in summary
    assert "did not transfer to the held-out set" in summary


def test_guided_demo_closing_step_includes_whats_new_before_results():
    metrics = {
        "combined": {"Precision": "0.826", "Recall": "0.760", "F1": "0.792"},
        "development_after": {
            "Precision": "1.000",
            "Recall": "0.933",
            "F1": "0.966",
        },
    }

    closing = demo.evaluation_step_markdown(metrics)

    assert demo.EVALUATION_STEP["caption"].startswith("What's new")
    assert closing.startswith(demo.whats_new_markdown())
    assert "Combined held-out" in closing
    assert "Held-out failure" in closing
    assert "not real-world accuracy" in closing


def test_main_screen_displays_the_whats_new_panel():
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=30).run()

    assert not app.exception
    assert any(panel.label == demo.WHATS_NEW_TITLE for panel in app.expander)
    assert any("Compared with the earlier **STEM2Connect** build" in item.value for item in app.markdown)
