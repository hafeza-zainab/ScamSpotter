# ScamSpotter: AI OpenBuild submission

## The idea and who it is for

ScamSpotter helps people in India pause before they respond to a suspicious SMS, WhatsApp message or email. It targets fake KYC warnings, UPI collect and refund tricks, and OTP requests, in English and Hinglish. It is for people who get these messages and want a quick second opinion: older relatives, first-time smartphone users, and anyone who is unsure whether a "bank" message is real.

A user pastes a message and gets:

- a **Low, Medium or High** risk level;
- the **red flags** found, each with a short plain-English reason;
- **practical advice**, such as never sharing an OTP or UPI PIN, contacting the bank through its official app, and reporting fraud at cybercrime.gov.in or on 1930.

ScamSpotter is a guidance aid. A Low result does not prove that a message is safe.

## Main features

- Risk levels from a local text classifier combined with editable rules.
- Red flags with readable explanations, for both English and Hinglish wording.
- An optional "Explain in simple words" summary. It is **template-based, not AI**: fixed sentences filled in with the model score and the detected flags.
- A rules-only fallback that still gives guidance if the model or training data is missing.
- A guided demo with optional narration that types fictional messages and analyses them live.
- Clickable fictional examples, including safe notices and Hinglish scams.
- Messages are not stored or logged by the app, and there is no paid or external API.

## The AI method and its role

ScamSpotter has two parts:

1. **A machine-learning classifier.** It is scikit-learn TF-IDF features (word 1–2 grams and character 2–5 grams) followed by logistic regression, trained on 400 synthetic messages. It outputs a scam probability. Character n-grams help with spelling variants and mixed English and Hinglish.
2. **Editable rules.** Seven regular-expression rules in `rules.py` detect urgency or threats, requests for an OTP, PIN or password, money or UPI payment requests, links, impersonation, prize claims and app-install requests.

The two parts are combined in `model.combine_score`: 0.55 × the model probability, plus 0.22 per red flag with the flag part capped at 0.66. A score of 0.70 or more is High and 0.40 or more is Medium. The model handles wording patterns, and the rules give the user a concrete reason for each warning. If the model cannot be loaded or trained, the rules alone decide, and any rule hit gives at least Medium.

### Three examples from real app output

The outputs below were produced with `result_view.analyze_message()`, the function behind the app's **Check message** button. They used the current code on branch `openbuild-eval` and `model.pkl` SHA-256 `8A5D91F3…56BB`. The caption line is the app's own caption.

**1. Fake KYC warning (app example)**

> Urgent: Your MangoLeaf Bank KYC expires today. Share your OTP immediately to avoid account blocked. Update at https://verify.example/kyc

- Risk: **High**
- Caption: "Model scam probability: 94% · Rule signals: 3"
- Red flags: Urgency or threat; Sensitive information request; Link included or shortened link

**2. Hinglish prize claim (app example)**

> Aapka naam lucky draw mein hai! Rs 8,000 jeetne ke liye processing fee bhejo abhi.

- Risk: **High**
- Caption: "Model scam probability: 82% · Rule signals: 3"
- Red flags: Urgency or threat; Money or UPI payment request; Prize or lottery claim

**3. Safe OTP notice (app example)**

> Your login OTP is 572913. Do not share this code with anyone, including support staff.

- Risk: **Low**
- Caption: "Model scam probability: 15% · Rule signals: 0"
- Red flags: none ("No configured red flags matched this message.")

## Evaluation for OpenBuild

Every number in this section is copied from `eval/RESULTS.md`. "Scam" is the positive class, and a Medium or High risk counts as a scam prediction.

### Combined held-out result first: author-supplied, frozen rules, no tuning afterwards

The repository author separately supplied 50 fictional scam messages and 20 fictional genuine messages. `eval/holdout_combined.csv` concatenates the two source files exactly. Kiro only replaced live-looking contact details and URLs with safe placeholders before each source file's first commit. The rules were frozen before either evaluation, and no held-out result was used for tuning.

| Metric | Frozen current rules | Original v1.0.0 rules |
|---|---|---|
| Precision | 0.826 (38 of 46) | 0.826 (38 of 46) |
| Recall | 0.760 (38 of 50) | 0.760 (38 of 50) |
| F1 | 0.792 | 0.792 |

Both versions produced confusion matrix `[[12, 8], [12, 38]]` for labels `[genuine, scam]`: 12 genuine messages rated Low, 8 genuine messages rated Medium or High, 12 scams rated Low and 38 scams rated Medium or High.

The original and current rules also produced identical predictions, risk levels and red flags for every held-out message. **The two development-set rule fixes made no difference on the held-out scams, and the development improvement did not transfer to the combined held-out result.**

The genuine-only check found 8 false positives among the 20 genuine messages. The false positives include routine payment or debit notices, delivery OTP wording and several legitimate-looking links. `docs/FAILURE_CASES.md` leads with a genuine electricity-bill false positive, a flagged scam that still rated Low and a no-flag emergency-friend scam.

### Development set: AI-written and used for tuning

Kiro wrote `eval/messages.csv`: 50 fictional messages, 30 scam and 20 genuine. Kiro used its BEFORE failures to choose two rule fixes, then ran AFTER on the same set.

| Development metric | BEFORE (original rules) | AFTER (two rule fixes) |
|---|---|---|
| Precision | 1.000 (26 of 26) | 1.000 (28 of 28) |
| Recall | 0.867 (26 of 30) | 0.933 (28 of 30) |
| F1 | 0.929 | 0.966 |

Development confusion matrices (rows are the true label):

| True label | BEFORE: predicted genuine | BEFORE: predicted scam | AFTER: predicted genuine | AFTER: predicted scam |
|---|---|---|---|---|
| genuine | 20 | 0 | 20 | 0 |
| scam | 4 | 26 | 2 | 28 |

The development-set rule fixes are:

- `a83433a`: polite Hinglish request forms such as *batayein*, *daalein* and *bhejiye*.
- `6e2fde9`: electricity and bijli department impersonation.

Both are documented in `docs/BUILD_LOG.md`. The AFTER development numbers are optimistic because the fixes were selected on that same AI-written set.

### Evaluation limits

- The combined held-out set has 70 fictional messages, but the scam and genuine files were written separately rather than sampled together.
- One human author wrote both held-out files. One AI assistant wrote the development set and used it for tuning.
- The sets are small and were not sampled from real messages.
- The development AFTER improvement did not transfer to the held-out messages.
- None of these numbers is real-world accuracy.

## Stack, datasets and credits

- **Stack:** Python, Streamlit, scikit-learn and joblib. edge-tts generates the demo narration, as a development tool only. The live demo is hosted on Render's free tier.
- **Training data:** 400 synthetic messages (200 scam, 200 safe) generated from fictional templates by `data/generate_dataset.py`. They are not real messages.
- **Other checks bundled with the app:** a 10-message challenge set (`data/challenge_messages.csv`) and a manual validation list (`docs/validation_messages.txt`), both fictional.
- **OpenBuild development set:** `eval/messages.csv`, 50 fictional messages written by Kiro (30 scam, 20 genuine), used to select the two rule fixes.
- **OpenBuild held-out files:** `eval/holdout_messages.csv` has 50 author-supplied scams; `eval/holdout_genuine.csv` has 20 author-written genuine messages; `eval/holdout_combined.csv` is their exact concatenation. Kiro only sanitized contact details before each source file's first commit. None was used for tuning.
- **Credits:** Streamlit, scikit-learn, joblib and edge-tts (en-IN-NeerjaNeural voice). The 1930 helpline and cybercrime.gov.in are India's official cyber-fraud reporting channels.

## AI-assistance disclosure

- **OpenAI Codex** helped build the original app (scaffolding, synthetic data generator, rules, classifier, Streamlit UI and demo, docs and tests). It also wrote OpenBuild Phase A: `eval/run_eval.py`, its test fixture and its tests.
- **Kiro** did the later OpenBuild steps:
  - wrote the 50-message AI development set;
  - sanitized contact details in both author-supplied held-out files before their first commits;
  - ran the development, scam-only, genuine-only and combined held-out evaluations;
  - wrote the failure analysis;
  - made the two rule fixes;
  - ran the local checks;
  - wrote these docs.
- "Explain in simple words" is template-based and does not use AI.
- I, Zainab Malik, reviewed the AI-generated work, the documented evaluation results and the final submission materials.

## Pre-existing work and new work

- **Pre-existing:** the repository at tag `pre-openbuild` (commit `874375a`). It was built for STEM2Connect and previously submitted there on 7 November. It includes the app, classifier, rules, rules-only fallback, template explanation, guided demo with narration, synthetic training data, challenge set and 37 automated tests.
- **New for OpenBuild,** on branch `openbuild-eval`:
  - the evaluation runner, its fixture and its tests (`eval/run_eval.py`, `tests/fixtures/eval_sample.csv`, `tests/test_run_eval.py`);
  - the AI-written 50-message development set (`eval/messages.csv`);
  - the author-supplied held-out files (`eval/holdout_messages.csv`, `eval/holdout_genuine.csv` and generated `eval/holdout_combined.csv`);
  - the results (`eval/RESULTS.md` and seven JSON reports);
  - the failure analysis (`docs/FAILURE_CASES.md`);
  - the two rule fixes in `rules.py` (`a83433a`, `6e2fde9`);
  - the build log (`docs/BUILD_LOG.md`), this document and the README's OpenBuild update section.

All OpenBuild evaluation work, documentation and the updated guided-demo closing step are consolidated into the single planned v1.1.0 release. No separate follow-up release is planned for this branch.

The model file and the 400-message training data were not changed. `model.pkl` is not tracked by git, so its SHA-256 is recorded in `eval/RESULTS.md` instead.

## Limitations

- The model was trained on only 400 synthetic, template-generated messages. It has not learned scam types those templates leave out, such as "digital arrest" police impersonation.
- The combined held-out set is small. Its 50 scam and 20 genuine messages were written as separate files rather than sampled together.
- One human author wrote both held-out files; one AI assistant wrote the development set and used it for tuning.
- The development AFTER improvement did not transfer to any held-out message. The original and current rules produced identical combined results.
- These small fictional sets do not establish real-world accuracy.
- Rules can miss new wording and can flag genuine messages. For example, fix 2 flags genuine notices that mention an electricity or power department, and "pin" also matches postal PIN codes.
- Hinglish coverage is limited to romanised Hindi. No training message contains Devanagari script.
- A Low result is not proof of safety. Users should always verify through official channels.

## How the main feature was tested

- **Automated tests:** 41 pass. That is the original 37, also confirmed by running the suite on an extracted copy of tag `pre-openbuild`, plus 4 tests for the evaluation runner. The suite was re-run after each rule fix.
- **Evaluation runner:** `python eval/run_eval.py` calls the same `model.check_message()` the app uses. It produced development BEFORE/AFTER, scam-only held-out, genuine-only held-out and combined held-out reports. No held-out result was used for tuning.
- **Original-rule comparison:** a temporary script loaded `pre-openbuild:rules.py` with `git show`, without editing the repo. Original and frozen current rules produced identical combined held-out results.
- **Side-effect check:** a comparison script ran the old and new rules on the training, challenge, validation, app-example and demo messages. Neither fix changed a flag or a risk level there. Short test phrases showed where the fixes do and don't fire.
- **App smoke test:**
  - The Streamlit app started headless on a free local port. The health endpoint answered `ok`, and `GET /` returned HTTP 200. The server was then stopped.
  - Streamlit's AppTest ran `app.py` without exceptions. Clicking the "Fake KYC warning" example and **Check message** showed a High result.
  - `model.check_message()` rated the Fake KYC example High and the safe OTP notice Low.
- **Rules-only fallback:** with the model and training data paths pointed at missing files, the app's analysis returned "model not available", Medium for the KYC scam and Low for the OTP notice.
- **Secrets scan** of the diff against `pre-openbuild`: no keys, tokens, `.env` files, Indian mobile numbers or email addresses. Other broad-pattern matches were harmless: SHA-256 hashes, fictional transaction/order references, dates, metric decimals, test names, documentation links and ordinary long strings.

## Team

Solo project: Zainab Malik.
