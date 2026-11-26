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
