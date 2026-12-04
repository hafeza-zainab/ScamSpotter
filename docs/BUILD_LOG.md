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

## 2026-12-04 — OpenBuild run resumed, Step 0 preflight (stopped again)

The resume instruction said `eval/messages.csv` had been added and committed, but the file is not in this repo. The run stopped at Step 0 again. I did not create the file and did not start Steps 1 to 6.

| Check | Result |
|---|---|
| Branch | `openbuild-eval`, HEAD `fde1386` |
| Worktree | Clean before the run |
| Tag `pre-openbuild` | Present at `874375a`, the same commit as `main` and `origin/main` |
| `model.pkl` (revised check) | **Passes.** The file is present, ignored by git (`.gitignore` line 23), and its SHA-256 matches the value in the entry above. |
| Test suite | 41 passed |
| `eval/messages.csv` | **Missing.** Details below. |

### Where I looked for eval/messages.csv

- `eval/` still contains only `run_eval.py` and `__pycache__`. Under `eval/`, the git index has only `eval/run_eval.py`.
- No local branch, tag, reflog entry or dangling object contains `eval/messages.csv`. The repo's only refs are `main`, `openbuild-eval`, `origin/main`, the tag, and a Codex checkpoint ref that points to a tree without the file.
- `git ls-remote origin` lists only `main` at `874375a`, so the file is not on GitHub either.
- The newest commit is `fde1386`, my preflight log entry at 10:29. I searched for git repositories under `C:\dev`, `C:\Users\admin`, `C:\New folder` and `C:\tools`. None of them recorded any other commit after 09:00 today.
- The only CSV files written under those folders after 09:00 today were two pytest temporary files. There is no other clone of ScamSpotter under `C:\dev`, `C:\Users`, `C:\New folder`, `C:\tools` or `C:\recovery_artifacts`.

`eval/messages.csv` SHA-256: none at the start and none at the end, because the file does not exist.

### To resume

1. Check that the file is saved to `C:\dev\Scam Message Checker\eval\messages.csv`. A file that is open in an editor but unsaved, or saved in another folder, will not count.
2. Check that `git log --oneline -- eval/messages.csv` shows your commit on `openbuild-eval`.
3. Re-run from Step 0.
