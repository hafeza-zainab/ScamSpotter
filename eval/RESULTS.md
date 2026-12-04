# ScamSpotter evaluation results

These results come from `eval/run_eval.py` on the 50 messages in `eval/messages.csv`. The script loads the saved model and the rules and calls `model.check_message()` for each message. It does not retrain anything. Every number below is copied from the script's JSON output, which is committed next to this file.

## Setup

| Item | Value |
|---|---|
| Date | 2026-12-04 |
| Command | `python eval/run_eval.py eval/messages.csv --output eval/results_before.json` |
| Code evaluated | Commit `09f1815`. `rules.py` and `model.py` are unchanged from tag `pre-openbuild`. |
| `model.pkl` SHA-256 | `8A5D91F3439B88931958A4133A62FEA41047862EFCD5497799CE58FB0CF856BB` |
| `eval/messages.csv` SHA-256 | `986CDAE8C9ECF7E4143C9B571667A96DEB467B68A317E4A4EFE558A302B2E520` (file on disk, CRLF line endings; git blob `1de7cce`) |
| Environment | Python 3.14.4, scikit-learn 1.9.1, Streamlit 1.67.0, joblib 1.6.0 |
| Messages | 50: 30 labelled `scam`, 20 labelled `genuine` |
| Label mapping | Risk **Medium** or **High** counts as a `scam` prediction. Risk **Low** counts as a `genuine` prediction. |
| Positive class | `scam` |

### Who wrote the messages

Kiro (an AI assistant) wrote all 50 messages on 2026-12-04, at the repository owner's request. The owner had planned to write the file, but it was missing from the repo on two runs. These are not the owner's messages.

Kiro wrote the messages before reading `rules.py`, the training data, the challenge, validation or fixture files, or the demo and app example messages. It had already read `model.py` and the test files. An automated check found no exact or near duplicates between `eval/messages.csv` and the 400 training messages. All messages are fictional: links use the reserved `.example` domain, and there are no phone numbers or email addresses.

## BEFORE (rules as in tag `pre-openbuild`)

### Metrics

| Metric (scam = positive) | Value | Counts |
|---|---|---|
| Precision | 1.000 | 26 of 26 messages predicted scam were scam |
| Recall | 0.867 | 26 of 30 scam messages were predicted scam |
| F1 | 0.929 | |

Values are rounded to three decimals. The unrounded values in `eval/results_before.json` are precision 1.0, recall 0.8666666666666667 and F1 0.9285714285714286.

### Confusion matrix

| True label | Predicted genuine (Low) | Predicted scam (Medium or High) |
|---|---|---|
| genuine | 20 | 0 |
| scam | 4 | 26 |

### Every misclassified message

All 4 errors are scam messages that received a Low risk. No genuine message was flagged as a scam. "CSV line" counts the header as line 1.

| CSV line | Message | True | Predicted | Risk | Red flags |
|---|---|---|---|---|---|
| 6 | Dear consumer, your electricity connection will be disconnected tonight at 9:30 pm because your last month's bill was not updated. Contact our electricity officer on WhatsApp immediately. | scam | genuine | Low | Urgency or threat |
| 17 | This is the Cyber Crime Branch. A parcel with illegal items was booked using your Aadhaar. Stay on this video call and transfer your savings to the verification account to avoid arrest. | scam | genuine | Low | none |
| 30 | Your account has been restricted due to unusual activity. Reply with your registered mobile number, date of birth and debit card number to restore access. | scam | genuine | Low | none |
| 31 | Aapke account mein Rs 2,000 cashback aaya hai. Paise lene ke liye UPI app mein request accept karke apna PIN daalein. | scam | genuine | Low | none |

## AFTER (two rule fixes)

> **These AFTER numbers are optimistic.** The two rule fixes were chosen after looking at failures in these same 50 messages. Kiro also wrote the messages. The fixes could change results on messages outside this set, for better or worse. Treat BEFORE as the fairer measurement.

| Item | Value |
|---|---|
| Command | `python eval/run_eval.py eval/messages.csv --output eval/results_after.json` |
| Code evaluated | Commit `6e2fde9`: BEFORE plus rule fixes `a83433a` and `6e2fde9` (details in `docs/BUILD_LOG.md`) |
| `model.pkl` SHA-256 | `8A5D91F3439B88931958A4133A62FEA41047862EFCD5497799CE58FB0CF856BB` (same model as BEFORE) |
| `eval/messages.csv` SHA-256 | `986CDAE8C9ECF7E4143C9B571667A96DEB467B68A317E4A4EFE558A302B2E520` (unchanged) |

### Metrics, before and after

| Metric (scam = positive) | BEFORE | AFTER |
|---|---|---|
| Precision | 1.000 (26 of 26) | 1.000 (28 of 28) |
| Recall | 0.867 (26 of 30) | 0.933 (28 of 30) |
| F1 | 0.929 | 0.966 |

The unrounded AFTER values in `eval/results_after.json` are precision 1.0, recall 0.9333333333333333 and F1 0.9655172413793104.

### Confusion matrices, before and after

| True label | BEFORE: predicted genuine | BEFORE: predicted scam | AFTER: predicted genuine | AFTER: predicted scam |
|---|---|---|---|---|
| genuine | 20 | 0 | 20 | 0 |
| scam | 4 | 26 | 2 | 28 |

### Messages still misclassified after the fixes

| CSV line | Message | True | Predicted | Risk | Red flags |
|---|---|---|---|---|---|
| 17 | This is the Cyber Crime Branch. A parcel with illegal items was booked using your Aadhaar. Stay on this video call and transfer your savings to the verification account to avoid arrest. | scam | genuine | Low | none |
| 30 | Your account has been restricted due to unusual activity. Reply with your registered mobile number, date of birth and debit card number to restore access. | scam | genuine | Low | none |

### What changed

Five scam messages changed. No genuine message changed.

| CSV line | Risk BEFORE → AFTER | Flag added | Fix |
|---|---|---|---|
| 6 | Low → Medium | Possible company or government impersonation | `6e2fde9` electricity or bijli department |
| 20 | High → High | Sensitive information request | `a83433a` polite Hinglish request forms |
| 26 | Medium → High | Possible company or government impersonation | `6e2fde9` electricity or bijli department |
| 28 | Medium → High | Sensitive information request | `a83433a` polite Hinglish request forms |
| 31 | Low → Medium | Sensitive information request | `a83433a` polite Hinglish request forms |

### Effect outside this set

A comparison script ran the rules from `pre-openbuild` and the fixed rules on every other local message set. Neither fix changed a flag or a risk level in the 400 training messages, the 10 challenge messages, the 20 manual validation messages, the 5 app examples or the 4 demo messages.

These sets are small and synthetic, so the comparison cannot rule out side effects. Short test phrases that Kiro wrote show one side effect of the electricity fix, `6e2fde9`. Genuine-sounding notices that mention an electricity or power department now get the impersonation flag. "Our power department officer will visit to read the meter." now scores Medium. `docs/BUILD_LOG.md` lists the test phrases and their results.

## Limits

- **Small set.** There are only 50 messages, so one message more or less changes the metrics visibly.
- **One author, and not a person.** One AI assistant wrote every message. Its wording habits shape the whole set, and no second person has reviewed the labels.
- **Written for this evaluation.** The messages are fictional examples. They were not sampled from real SMS, WhatsApp or email traffic.
- **Not real-world accuracy.** These numbers describe this set only. They do not measure how ScamSpotter performs on real messages.
- **Synthetic training data.** The model was trained on 400 synthetic messages generated by `data/generate_dataset.py`. They are not real messages either.
- **Same agent for test set and fixes.** The agent that wrote these messages also analyses the failures and makes the rule fixes. Results measured after those fixes are therefore even more optimistic.
