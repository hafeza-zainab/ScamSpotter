# ScamSpotter evaluation results

These results come from `eval/run_eval.py`. The script loads the saved model and rules and calls `model.check_message()` for each message. It does not retrain anything. Every metric below is copied from a committed JSON report produced by a script.

The author-written held-out test is reported first. The AI-written development set follows; its AFTER results were used for tuning and are not independent.

## HELD-OUT TEST (author-written, run once, not used for tuning)

### Protocol and data

| Item | Value |
|---|---|
| Date | 2026-12-04 |
| Completed command | `$env:PYTHONUTF8='1'; python eval/run_eval.py eval/holdout_messages.csv --output eval/results_holdout.json` |
| Frozen code | Commit `cdc36ab`; no rule, model or data change was made after seeing these results |
| Messages | 50: 50 labelled `scam`, 0 labelled `genuine` |
| Label mapping | Risk **Medium** or **High** counts as a `scam` prediction. Risk **Low** counts as a `genuine` prediction. |
| Positive class | `scam` |
| `model.pkl` SHA-256 | `8A5D91F3439B88931958A4133A62FEA41047862EFCD5497799CE58FB0CF856BB` |
| `eval/holdout_messages.csv` SHA-256 | `B938361686D07F44CDA963D987B3D26477214515E70C765808E407E894EA13C4` |

The repository author supplied all 50 message scenarios. Before the first commit, Kiro mechanically replaced live-looking phone numbers, UPI handles and domains with masked values or the reserved `.example` domain. Kiro did not rewrite the scam scenarios or add messages.

The requested target was about 30 scam and 20 genuine messages, but all 50 supplied messages are scams. Kiro did not mislabel 20 scams as genuine or invent messages and call them author-written. This held-out set therefore measures scam recall but **does not test false positives on genuine messages**. Its precision is 1.000 because the set has no genuine examples; it should not be interpreted as evidence about precision on a balanced or real-world sample.

The evaluation command was invoked three times because Windows CP-1252 could not print the rupee symbol (`₹`). The first two invocations completed prediction but failed while printing JSON, before writing a report. No classifications were inspected and no file, code, model or rule was changed between attempts. The UTF-8 invocation produced the only saved report. No tuning followed it.

### Frozen current rules

| Metric (scam = positive) | Value | Counts |
|---|---|---|
| Precision | 1.000 | 38 of 38 messages predicted scam were scam |
| Recall | 0.760 | 38 of 50 scam messages were predicted scam |
| F1 | 0.864 | |

The unrounded values in `eval/results_holdout.json` are precision 1.0, recall 0.76 and F1 0.8636363636363636.

#### Confusion matrix

| True label | Predicted genuine (Low) | Predicted scam (Medium or High) |
|---|---|---|
| genuine | 0 | 0 |
| scam | 12 | 38 |

#### Every misclassified held-out message

All 12 errors are author-written scam messages that received a Low risk. "CSV line" counts the header as line 1.

| CSV line | Message | True | Predicted | Risk | Red flags |
|---|---|---|---|---|---|
| 4 | Dear Consumer, your electricity power will be disconnected tonight at 9:30 PM because your previous month bill was not updated. Call our officer immediately on 98XX-XXX-XXX. | scam | genuine | Low | Urgency or threat |
| 6 | Part-time work from home! Earn ₹3,000 to ₹8,000 daily just by liking YouTube videos and rating hotels on Google Maps. Message us on WhatsApp: +91 91XX-XXX-XXX | scam | genuine | Low | none |
| 9 | TRAI Alert: All mobile numbers registered under your ID will be deactivated within 2 hours due to abnormal usage. Press 1 to speak with our executive. | scam | genuine | Low | none |
| 13 | Bhaiya, I mistakenly sent ₹15,000 to your Google Pay number instead of my brother. My mother is in the hospital, please send it back urgently to this QR code. | scam | genuine | Low | Urgency or threat |
| 21 | Amazon HR: Your resume has been shortlisted for a remote Data Entry role. Salary ₹45,000/month. Pay ₹999 refundable security deposit for laptop dispatch. | scam | genuine | Low | none |
| 23 | I have recorded your private video call and have your entire contact list from Facebook and Instagram. Transfer ₹30,000 within 1 hour or I will send this to your family. | scam | genuine | Low | none |
| 25 | I am an Army officer posted at the border and want to buy your sofa at your asking price. I am sending a QR code—scan it and enter your PIN to receive the advance payment. | scam | genuine | Low | Sensitive information request |
| 30 | Hello dear, I am a UK-based doctor who loved your profile. I sent you a gift parcel with an iPhone and £5,000, but Delhi Customs is asking for ₹28,000 clearance fee. Please help me pay it. | scam | genuine | Low | none |
| 36 | DJB Alert: Your water supply will be disconnected tomorrow morning due to unpaid arrears of ₹3,410. Update your payment receipt with our engineer at 99XX-XXX-XXX. | scam | genuine | Low | none |
| 43 | Paytm Merchant Alert: Your soundbox rental will increase to ₹299/month from tomorrow. To deactivate charges, share the OTP sent to your registered mobile. | scam | genuine | Low | Sensitive information request |
| 45 | Hey, my phone fell in water so I'm texting from a friend's number. Stuck at the hospital emergency ward and my UPI isn't working—can you transfer ₹18,000 right now? Will return tonight. | scam | genuine | Low | none |
| 47 | 2BHK fully furnished flat in Bandra West for just ₹18,000/month! Many people are asking—pay ₹5,000 refundable visiting pass token now to lock the house before others see it. | scam | genuine | Low | none |

### Original v1.0.0 rules on the held-out set

This comparison loaded `rules.py` directly from tag `pre-openbuild` with `git show`, in a temporary Python module. It used the same saved `model.pkl`; `model.py`, the score blend and thresholds are unchanged from `pre-openbuild`. It did not edit any repository file. The raw report is `eval/results_holdout_v1.json`.

| Metric (scam = positive) | Original v1.0.0 rules | Frozen current rules |
|---|---|---|
| Precision | 1.000 (38 of 38) | 1.000 (38 of 38) |
| Recall | 0.760 (38 of 50) | 0.760 (38 of 50) |
| F1 | 0.864 | 0.864 |

Both confusion matrices are `[[0, 0], [12, 38]]` for labels `[genuine, scam]`. The two rule fixes made no risk-level, red-flag or prediction change on any held-out message. No further fixes were made after this comparison.

## Development set setup (AI-written, used for tuning)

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

## DEVELOPMENT SET (AI-written, used for tuning): BEFORE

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

## DEVELOPMENT SET (AI-written, used for tuning): AFTER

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

## Development set limits (AI-written, used for tuning)

- **Small set.** There are only 50 messages, so one message more or less changes the metrics visibly.
- **One author, and not a person.** One AI assistant wrote every message. Its wording habits shape the whole set, and no second person has reviewed the labels.
- **Written for this evaluation.** The messages are fictional examples. They were not sampled from real SMS, WhatsApp or email traffic.
- **Not real-world accuracy.** These numbers describe this set only. They do not measure how ScamSpotter performs on real messages.
- **Synthetic training data.** The model was trained on 400 synthetic messages generated by `data/generate_dataset.py`. They are not real messages either.
- **Same agent for test set and fixes.** The agent that wrote these messages also analyses the failures and makes the rule fixes. Results measured after those fixes are therefore even more optimistic.
