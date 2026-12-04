# Build log

## 2026-11-26 — OpenBuild evaluation, Phase A

Added a local evaluation runner that calls ScamSpotter's existing predictor, reports scam precision, recall, F1, confusion matrix, and each classification, and accepts a CSV path plus optional JSON output path. Added a six-row fictional fixture and tests for report shape, metric math, file output, and CSV validation. The runner does not retrain the model.

Run the fixture evaluation with:

```powershell
python eval/run_eval.py tests/fixtures/eval_sample.csv --output eval/sample-results.json
```

Run on the evaluation set with:

```powershell
python eval/run_eval.py eval/messages.csv --output eval/results.json
```

## 2026-12-04 — OpenBuild run, Step 0 preflight (stopped)

The run stopped at Step 0 because `eval/messages.csv` does not exist. As instructed, I did not create or fix the file and did not start Steps 1 to 6. This log entry is the only change to a tracked file in the run.

| Check | Result |
|---|---|
| Branch | `openbuild-eval`, HEAD `97c514e` |
| Worktree | Clean before the run |
| Phase A commit | `97c514e` contains `eval/run_eval.py`, `tests/fixtures/eval_sample.csv`, `tests/test_run_eval.py` and `docs/BUILD_LOG.md` |
| Tag `pre-openbuild` | Present at `874375a`, the same commit as `main` and `origin/main` |
| Model file tracked in git | **No.** `model.pkl` is listed in `.gitignore`, and no commit on any branch contains it. |
| Test suite | 41 passed (`python -m pytest -q`, Python 3.14.4) |
| `eval/messages.csv` | **Missing.** Details below. |

### eval/messages.csv

- `eval/` contains only `run_eval.py` and an ignored `__pycache__` folder.
- `git log --all -- eval/messages.csv` returns nothing, so no commit on any branch has contained the file.
- A filename search up to four folders deep under `C:\dev`, Downloads, Documents and OneDrive\Desktop found no other candidate. The search covered .csv, .tsv, .xlsx and .txt files with "message", "eval" or "scam" in the name. It matched only this repo's existing training, challenge, validation and fixture files.
- The UTF-8, header, label, empty-text and duplicate checks could not run. There are no label counts, and there is no SHA-256 for the file at the start or the end of this run.

### model.pkl

`model.pkl` is ignored by design: the README says the app trains and caches it on first use when it is missing. Because git does not track it, `git diff pre-openbuild --stat` cannot show whether it changed. Later runs should compare these hashes instead:

- `model.pkl`: SHA-256 `8A5D91F3439B88931958A4133A62FEA41047862EFCD5497799CE58FB0CF856BB`, last written 2026-11-07 17:06 +05:30. Identical before and after the test run.
- `data/messages.csv` (400 rows: 200 scam, 200 safe): SHA-256 `A4C17C730FB7B62140EEB39A5E750C437CEB0DDC46F4390351D9D5ADCACC8FD2`. Identical before and after the test run.

### To resume

1. Add `eval/messages.csv` with the header `text,label` and the labels `scam` or `genuine`. If it is not committed, it will appear as an untracked file in the clean-worktree check.
2. Decide whether the model-file check should accept "ignored by git, hash unchanged" in place of "tracked in git".
3. Re-run from Step 0.
