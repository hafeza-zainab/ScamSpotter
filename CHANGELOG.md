# Changelog

All notable changes to ScamSpotter are recorded here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [v1.1.4] - 2026-12-04

Explanation text now states the displayed risk level instead of its own low/high wording, and uses the correct article before the score ('an 81%'). Template wording only; no classifier, rules, thresholds, data or evaluation changes.

## [v1.1.3] - 2026-12-04

Demo narration only: scene 1 now explains what the app does before what changed; scene 6 states the explanation is a template, not AI. No classifier, rules, data or evaluation changes.

## [v1.1.2] - 2026-12-04

This release changes UI presentation only: the visible “What’s new” panel and the guided-demo closing-step wording. It does not change the classifier, rules, model artifact, training data, evaluation files or recorded evaluation results.

### Added

- Added an expanded “What’s new in this version?” panel above the guided-demo controls, comparing the current app with the earlier STEM2Connect version.

### Changed

- Changed the guided-demo closing-step wording to identify what is new before showing the existing combined held-out numbers, known failure and limitations.

## [v1.1.1] - 2026-12-04

### Fixed

- Restored guided-demo narration on Streamlit 1.67 by removing the unsupported `key` argument from `streamlit.components.v1.html()`.
- Normal demo timing now waits for each narration clip instead of collapsing to about ten seconds when the audio component fails.
- Added a regression test whose mock accepts only the real `components.html()` parameters.

## [v1.1.0] - 2026-12-04

OpenBuild upgrade, including the evaluation work, documentation and updated demo step.

### Evaluation

- **Combined held-out result (reported first):** 70 author-supplied fictional messages, formed by exact concatenation of 50 scams and 20 genuine messages written separately. Frozen current rules produced precision 0.826 (38 of 46), recall 0.760 (38 of 50) and F1 0.792, with confusion matrix `[[12, 8], [12, 38]]`. The 20 errors comprise 12 false negatives and 8 false positives. No tuning followed.
- **Original-rule comparison:** the original v1.0.0 rules produced the same combined metrics, confusion matrix, predictions, risks and flags. The two development-set fixes made no difference on the held-out scams or genuine messages; the development improvement did not transfer.
- **Development set:** `eval/messages.csv` contains 50 fictional messages (30 scam, 20 genuine) written by Kiro. It was used to find failures and tune the two rule fixes.

  | Development metric | BEFORE | AFTER |
  |---|---|---|
  | Precision | 1.000 (26 of 26) | 1.000 (28 of 28) |
  | Recall | 0.867 (26 of 30) | 0.933 (28 of 30) |
  | F1 | 0.929 | 0.966 |

- **Failure cases:** `docs/FAILURE_CASES.md` leads with 3 held-out cases, including a false positive, then preserves 3 AI-written development cases in a separate section.
- **Rule fixes:** two development-set fixes, `a83433a` (polite Hinglish request forms) and `6e2fde9` (electricity and bijli department impersonation). Each is described under "Changed" below and can be reverted on its own.
- **Limits:** the held-out scam and genuine files were written separately by one author, and the AI-written development set was used for tuning. The sets are small, fictional and not sampled from real traffic. None of these numbers is real-world accuracy.

### Added

- `eval/run_eval.py`: a local evaluation runner. It calls the app's existing `model.check_message()` on a labelled CSV and reports precision, recall, F1, a confusion matrix and every misclassified message, without retraining the model.
- `tests/fixtures/eval_sample.csv` and `tests/test_run_eval.py`: a six-row fictional fixture and tests for the runner's report shape, metric maths, file output and CSV validation.
- `docs/BUILD_LOG.md`: a step-by-step log of the OpenBuild work.
- `eval/messages.csv`: an AI-written 50-message fictional development set (30 scam, 20 genuine; English and Hinglish), used to find failures and tune the two rule fixes.
- `eval/holdout_messages.csv` and `eval/holdout_genuine.csv`: author-supplied held-out files with 50 scam and 20 genuine messages, respectively, not used for tuning.
- `eval/holdout_combined.csv`: an exact concatenation of the two held-out source files.
- `eval/RESULTS.md` and seven JSON reports: development BEFORE/AFTER, scam-only held-out, genuine-only held-out and combined held-out results, including original v1.0.0 comparisons.
- `docs/FAILURE_CASES.md`: analysis of three misclassified evaluation messages.
- `docs/OPENBUILD_SUBMISSION.md` and an "OpenBuild update" section in `README.md`.
- A guided-demo closing step that reads the combined held-out and development AFTER metrics from `eval/RESULTS.md` at run time.

### Changed

- `rules.py`: the "Sensitive information request" rule now recognises polite Hinglish request forms such as *batayein*, *daalein* and *bhejiye*, and ignores their negated forms in safety notices (`a83433a`).
- `rules.py`: the "Possible company or government impersonation" rule now matches electricity, power and bijli department or officer claims (`6e2fde9`).

## [v1.0.0] - 2026-11-07

This is the app as submitted to STEM2Connect on 7 November. It is the same commit as tag `pre-openbuild` (`874375a`).

### Added

- Streamlit app that gives a Low, Medium or High risk level, red flags and practical advice for a pasted message.
- Text classifier: scikit-learn TF-IDF word and character features with logistic regression, trained on a 400-message synthetic dataset (`data/messages.csv`, generated by `data/generate_dataset.py`).
- Editable English and Hinglish red-flag rules in `rules.py`.
- "Explain in simple words": a template-based plain-language explanation built from the model score and the detected flags. It is not AI.
- Rules-only fallback when the model or training data is unavailable.
- In-app guided demo with optional narration audio.
- Separate tricky-message challenge set (`data/challenge_messages.csv`).
- 37 automated tests.
- README with an AI-tools disclosure.

<!-- These links resolve once the tag and branch are pushed to GitHub. -->
[Unreleased]: https://github.com/hafeza-zainab/ScamSpotter/compare/v1.1.4...main
[v1.1.4]: https://github.com/hafeza-zainab/ScamSpotter/compare/v1.1.3...v1.1.4
[v1.1.3]: https://github.com/hafeza-zainab/ScamSpotter/compare/v1.1.2...v1.1.3
[v1.1.2]: https://github.com/hafeza-zainab/ScamSpotter/compare/v1.1.1...v1.1.2
[v1.1.1]: https://github.com/hafeza-zainab/ScamSpotter/compare/v1.1.0...v1.1.1
[v1.1.0]: https://github.com/hafeza-zainab/ScamSpotter/compare/v1.0.0...v1.1.0
[v1.0.0]: https://github.com/hafeza-zainab/ScamSpotter/releases/tag/v1.0.0
