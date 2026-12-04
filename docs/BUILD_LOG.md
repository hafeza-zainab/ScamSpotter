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

## 2026-12-04 — OpenBuild evaluation run, Steps 0 to 4 (evaluation set written by Kiro)

### Kiro wrote eval/messages.csv

At 15:28 the file was still missing. For this run the author gave a new instruction: "If eval/messages.csv still isn't written and committed then write it". Kiro therefore wrote the file and committed it on its own in `09f1815`. From then on it was treated as read-only.

- **Content:** 50 fictional messages, 30 `scam` and 20 `genuine`, in English and Hinglish. They cover the scam types ScamSpotter targets, including fake KYC, UPI collect, OTP, refund, job, prize, courier, utility, loan and impersonation messages. The genuine messages include OTP notices, bank alerts, deliveries and chats.
- **Independence:** Kiro wrote the messages before reading `rules.py`, the training data, the challenge, validation or fixture files, or the demo and app example messages. It had read `model.py` and the test files.
- **Pre-commit check:** a script confirmed UTF-8 without a BOM, the header exactly `text,label`, only the two labels, no empty text and no duplicate rows. It found 0 exact, 0 normalised and 0 near duplicates (similarity at least 0.85) against the 400 training messages. A second scan found no runs of 10 or more digits, no email addresses, and no links outside `.example`.
- **SHA-256 at the start of the evaluation:** `986CDAE8C9ECF7E4143C9B571667A96DEB467B68A317E4A4EFE558A302B2E520` (file on disk, CRLF line endings; git blob `1de7cce`).

### Step 0: preflight (passed)

| Check | Result |
|---|---|
| Branch and worktree | `openbuild-eval`, clean after the evaluation-set commit |
| Tag `pre-openbuild` | `874375a` |
| `model.pkl` | Present, ignored by git, SHA-256 matches the value logged above |
| Test suite | 41 passed |
| `eval/messages.csv` | UTF-8, header `text,label`, 30 scam and 20 genuine, no empty text, no duplicate rows, 0 exact duplicates with the training data |

### Step 1: BEFORE evaluation (commit `91deecd`)

Precision 1.000, recall 0.867, F1 0.929. Confusion matrix, rows true and columns predicted (genuine, scam): genuine 20 and 0, scam 4 and 26. All 4 errors are scam messages rated Low. Details are in `eval/RESULTS.md`, and the raw output is in `eval/results_before.json`.

### Step 2: failure cases (commit `b757bec`)

`docs/FAILURE_CASES.md` covers CSV lines 31 (polite Hinglish PIN request), 6 (electricity disconnection threat) and 17 ("digital arrest" police impersonation). The fourth error, line 30, is listed in `eval/RESULTS.md`.

### Step 3: rule fixes

Each fix changes only `rules.py` and is its own commit. After each one, the full test suite ran and passed (41 of 41). A `git merge-tree` simulation of reverting each fix alone on top of both fixes completed without conflicts.

A comparison script ran the rules from `pre-openbuild` and the changed rules on every local message set. The sets are the 50 evaluation messages, the 400 training messages, the 10 challenge messages, the 20 messages in `docs/validation_messages.txt`, the 5 app examples and the 4 demo messages. The script used model probabilities from the saved `model.pkl`. The test phrases below are short sentences Kiro wrote to exercise each phrase family. None of them is an evaluation message.

#### Fix 1: polite Hinglish forms of secret requests (commit `a83433a`)

**Pattern changed:** the "Sensitive information request" rule matched only the informal Hinglish request verbs *bhejo, batao, daalo, likho, do*. The fix adds their polite imperative forms and common spellings to both verb lists of that rule and to the direct-request check: *bhejein, bhejen, bhejiye, batayein, bataein, bataen, batayen, bataiye, daalein, daalen, daaliye, dalein, dalen, daliye, likhein, likhen, likhiye, dein, dijiye*. It also adds the negated polite forms (*na/mat batayein*, *share na karein*) to the safety-notice check. Without that, a genuine Hinglish OTP warning such as "kisi ko na batayein" would now be flagged.

```diff
@@ -16 +16 @@ RED_FLAG_RULES = [
-        r"\b(share|send|provide|tell|read|reply\s+with|enter|type|submit|reveal|bhejo|batao|daalo|likho|do)\b.{0,35}\b(otp|one[\s-]?time\s+password|verification\s+code|cvv|password|passcode|upi\s+pin|atm\s+pin|pin|secret\s+code)\b|\b(otp|one[\s-]?time\s+password|verification\s+code|cvv|password|passcode|upi\s+pin|atm\s+pin|pin|secret\s+code)\b.{0,35}\b(share|send|provide|tell|read|reply|enter|type|submit|reveal|bhejo|batao|daalo|likho|do)\b",
+        r"\b(share|send|provide|tell|read|reply\s+with|enter|type|submit|reveal|bhejo|batao|daalo|likho|do|bhejein|bhejen|bhejiye|batayein|bataein|bataen|batayen|bataiye|daalein|daalen|daaliye|dalein|dalen|daliye|likhein|likhen|likhiye|dein|dijiye)\b.{0,35}\b(otp|one[\s-]?time\s+password|verification\s+code|cvv|password|passcode|upi\s+pin|atm\s+pin|pin|secret\s+code)\b|\b(otp|one[\s-]?time\s+password|verification\s+code|cvv|password|passcode|upi\s+pin|atm\s+pin|pin|secret\s+code)\b.{0,35}\b(share|send|provide|tell|read|reply|enter|type|submit|reveal|bhejo|batao|daalo|likho|do|bhejein|bhejen|bhejiye|batayein|bataein|bataen|batayen|bataiye|daalein|daalen|daaliye|dalein|dalen|daliye|likhein|likhen|likhiye|dein|dijiye)\b",
@@ -53 +53,3 @@ def find_red_flags(text: str) -> list[dict[str, str]]:
-        r"\b(kisi\s+ke\s+saath\s+share\s+mat|kisi\s+ko\s+mat\s+batana)\b",
+        r"\b(kisi\s+ke\s+saath\s+share\s+mat|kisi\s+ko\s+mat\s+batana)\b|"
+        r"\b(na|mat)\s+(bhejein|bhejen|bhejiye|batayein|bataein|bataen|batayen|bataiye|daalein|daalen|daaliye|dalein|dalen|daliye|likhein|likhen|likhiye|dein|dijiye)\b|"
+        r"\bshare\s+(na|mat)\s+(karein|karen|kariye|kijiye)\b",
@@ -60 +62 @@ def find_red_flags(text: str) -> list[dict[str, str]]:
-        r"\b(otp|pin|cvv|password)\s+(bhejo|batao|daalo|likho|do)\b",
+        r"\b(otp|pin|cvv|password)\s+(bhejo|batao|daalo|likho|do|bhejein|bhejen|bhejiye|batayein|bataein|bataen|batayen|bataiye|daalein|daalen|daaliye|dalein|dalen|daliye|likhein|likhen|likhiye|dein|dijiye)\b",
```

**Why it is general:** the fix adds standard polite conjugations of the five verbs the rule already lists. It contains no wording taken from an evaluation message beyond single verb forms, and messages that sound official often use these polite forms. None of the 400 training messages uses them (script count: 0 scam, 0 safe), compared with 33 scam messages that use the informal forms.

**Effect:** 3 evaluation scam messages gained the flag (lines 20, 28 and 31), and no genuine message did. Line 31 moved from Low to Medium and line 28 from Medium to High. Nothing changed in any other set.

**Test phrases (flags before → after):**

| Phrase | Before | After |
|---|---|---|
| "Kripya apna OTP batayein." | none | Sensitive information request |
| "Apna UPI PIN yahan daalein." | none | Sensitive information request |
| "Verification code bhejiye." | none | Sensitive information request |
| "CVV bata dijiye." | none | Sensitive information request |
| "Aapka OTP 123456 hai. Kisi ko na batayein." | none | none |
| "OTP 654321 hai, ise kisi ke saath share na karein." | Sensitive information request | none |
| "Apna PIN kabhi mat bataiye." | none | none |
| "OTP kisi ko na dein." | none | none |
| "Yeh OTP kisi ko na batayein, sirf hamare agent ko OTP batayein." | none | Sensitive information request |
| "Your login OTP is 572913. Do not share it with anyone." | none | none |
| "Delivery ke liye apna pin code bhejein." | none | Sensitive information request |
| "Delivery ke liye apna pin code bhejo." | Sensitive information request | Sensitive information request |

**Known limitation:** "pin" also means a postal PIN code, so "pin code bhejein" is flagged. The informal "pin code bhejo" was already flagged before this fix.

#### Fix 2: electricity and bijli department impersonation (commit `6e2fde9`)

**Pattern changed:** the "Possible company or government impersonation" rule now also matches *electricity officer*, *electricity department*, *power department* and *bijli vibhag/vibhaag/department/officer/adhikari*.

```diff
@@ -31 +31 @@ RED_FLAG_RULES = [
-        r"\b(we\s+are\s+from|calling\s+from|official\s+(?:bank|government|courier)|bank\s+(?:security\s+team|support\s+team|officer|agent)|government\s+(?:officer|department|agent)|courier\s+(?:agent|department|support)|aadhaar\s+(?:office|department)|income\s+tax\s+department|rbi\s+officer|sarkari\s+adhikari|bank\s+ki\s+taraf\s+se)\b",
+        r"\b(we\s+are\s+from|calling\s+from|official\s+(?:bank|government|courier)|bank\s+(?:security\s+team|support\s+team|officer|agent)|government\s+(?:officer|department|agent)|courier\s+(?:agent|department|support)|aadhaar\s+(?:office|department)|income\s+tax\s+department|rbi\s+officer|sarkari\s+adhikari|bank\s+ki\s+taraf\s+se|electricity\s+(?:officer|department)|power\s+department|bijli\s+(?:vibhag|vibhaag|department|officer|adhikari))\b",
```

**Why it is general:** it adds a phrase family for one kind of sender, a utility department or its officer, in English and Hinglish. It follows the same pattern as the rule's existing "income tax department" and "government officer" phrases. It matches the department or officer name, not the wording of any evaluation message.

**Effect:** 2 evaluation scam messages gained the flag (lines 6 and 26), and no genuine message did. Line 6 moved from Low to Medium and line 26 from Medium to High. Nothing changed in any other set.

**Side effect, checked with test phrases:** genuine-sounding notices that mention these departments now get the impersonation flag.

| Phrase | Risk after fix 2 | Score | p(scam) |
|---|---|---|---|
| "Electricity department: planned power cut in your area on Sunday from 10 am to 2 pm." | Low | 0.372 | 0.276 |
| "The electricity officer said the transformer will be repaired tonight." | Low | 0.372 | 0.276 |
| "Our power department officer will visit to read the meter." | **Medium** | 0.442 | 0.404 |
| "Pay your electricity bill on the official electricity board website." | no flag | | |

Revert this fix (`git revert 6e2fde9`) if that trade-off is not acceptable.

#### Fixes considered but not made

- **Requests for card or account details and date of birth (CSV line 30).** In the comparison script this change added the sensitive-information flag to 5 evaluation scam messages and to no genuine message. Line 30 moved from Low to Medium, and nothing changed in the other sets. Kiro did not make it for two reasons: the two-fix limit, and it edits the same regex line as fix 1, so the two could not be reverted separately. It is a reasonable next fix, after checking genuine messages such as e-statement notices that ask for a date of birth.
- **Police or cyber-crime impersonation plus an arrest threat (CSV line 17).** This needs two new rule hits to reach Medium. Words such as "police", "arrest" and "legal action" also appear in genuine messages. Training examples of this scam family would be the better fix, but this round does not retrain the model.

### Step 4: AFTER evaluation (commit `08cfd3d`)

Precision 1.000, recall 0.933, F1 0.966. Confusion matrix: genuine 20 and 0, scam 2 and 28. Lines 17 and 30 remain misclassified. These numbers were tuned on the same 50 messages that Kiro wrote, so they are optimistic. `eval/RESULTS.md` has the side-by-side tables and the raw output is in `eval/results_after.json`.

### Notes

- Twice, a test run ended with exit code -1 and no pytest output, and the second time the terminal showed `^C`. That points to an interrupted terminal rather than a failing test. Each time an immediate re-run passed 41 of 41.
- `model.pkl` and `data/messages.csv` kept the hashes logged above throughout Steps 0 to 4.

## 2026-12-04 — OpenBuild evaluation run, Steps 5 and 6

### Step 5: local checks

| Check | Result |
|---|---|
| Full test suite | 41 passed. The per-file counts are 3 `test_app_state`, 6 `test_demo`, 15 `test_demo_audio`, 6 `test_model`, 7 `test_rules` and 4 `test_run_eval`. |
| Original tests | 37 passed on an extracted copy of tag `pre-openbuild`, run in a temp folder with a copy of the same `model.pkl` |
| Streamlit smoke test | Started headless on free port 53084. `/_stcore/health` returned `ok` and `GET /` returned HTTP 200. The server was then stopped, the port was free afterwards, and no Streamlit process was left running. |
| Page script | Streamlit AppTest ran `app.py` with 0 exceptions. Clicking "Fake KYC warning" and **Check message** showed a High risk panel with 3 red-flag lines. |
| `model.check_message()` | The high-risk sample (app example "Fake KYC warning") scored High (1.0) with 3 flags. The low-risk sample (app example "Safe OTP notice") scored Low (0.084) with no flags. |
| Rules-only fallback | With `MODEL_FILE` and `DATA_FILE` pointed at missing paths, `result_view.analyze_message()` returned `model_available=False`, Medium for the KYC sample (3 flags) and Low for the OTP notice. No model file was written. |
| Secrets scan of `git diff pre-openbuild` | No keys, tokens, private keys, credential assignments, `.env` or secret-like files, Indian mobile numbers, email addresses or links outside `.example`. The long-token and long-digit patterns matched only SHA-256 hashes, long test-function names, one word list, dates and unrounded metric values. No tracked `.env` or secrets file exists. |
| `git diff pre-openbuild --stat` | 10 files changed: `docs/BUILD_LOG.md`, `docs/FAILURE_CASES.md`, `eval/RESULTS.md`, `eval/messages.csv`, `eval/results_before.json`, `eval/results_after.json`, `eval/run_eval.py` (Phase A), `rules.py`, `tests/fixtures/eval_sample.csv` and `tests/test_run_eval.py`. |
| Protected files | Unchanged since `pre-openbuild`: `data/` (training and challenge data, generator), `requirements*.txt`, the app UI files (`app.py`, `app_state.py`, `result_view.py`, `demo.py`, `explanation.py`), `model.py`, `.streamlit/`, `assets/` and the original tests. The repo has no Render or deployment config file. |
| `model.pkl` (untracked) | SHA-256 `8A5D91F3439B88931958A4133A62FEA41047862EFCD5497799CE58FB0CF856BB`, the same as the logged value |
| `data/messages.csv` | SHA-256 `A4C17C730FB7B62140EEB39A5E750C437CEB0DDC46F4390351D9D5ADCACC8FD2`, the same as the logged value |
| `eval/messages.csv` | SHA-256 `986CDAE8C9ECF7E4143C9B571667A96DEB467B68A317E4A4EFE558A302B2E520`, the same as at the start. Its only commit is `09f1815`. |

### Step 6: docs

- `docs/OPENBUILD_SUBMISSION.md` covers the Devpost text: idea, features, method, three examples copied from real `result_view.analyze_message()` output, the evaluation with numbers copied from `eval/RESULTS.md`, stack, datasets and credits, the AI disclosure, the pre-existing and new split, limitations, testing, and team name Zainab Malik.
- `README.md` has a new "OpenBuild update" section with the same split and the `pre-openbuild` link `https://github.com/hafeza-zainab/ScamSpotter/tree/pre-openbuild`. No other README text changed.

## 2026-12-04 — Versioning, Parts A to C

All three parts ran. `eval/messages.csv` kept SHA-256 `986CDAE8C9ECF7E4143C9B571667A96DEB467B68A317E4A4EFE558A302B2E520` throughout.

### Part A: v1.0.0 tag and CHANGELOG (commit `e0477c9`)

- The branch was `openbuild-eval`, the worktree was clean, and 41 tests passed.
- Kiro created the lightweight local tag `v1.0.0` with `git tag v1.0.0 pre-openbuild`. Both `v1.0.0^{commit}` and `pre-openbuild^{commit}` resolve to `874375a99d31366a3024901d1c7651eae7ff20bc`. `pre-openbuild` was not moved. No v1.1.0 or v1.2.0 tag was created.
- `CHANGELOG.md` follows the Keep a Changelog layout. It has a `v1.0.0` section (2026-11-07, the same commit as `pre-openbuild`, 37 tests) and an "Unreleased (planned v1.1.0)" section that lists the branch's work without numbers.

### Part B: CHANGELOG for v1.1.0 (commit `2339f56`)

- **Preconditions:** `eval/RESULTS.md` and `eval/messages.csv` both exist.
- **CHANGELOG:** the Unreleased section now describes the evaluation set, the BEFORE and AFTER metrics, the 3 failure cases, the two fixes (`a83433a`, `6e2fde9`, hashes taken from `git log`) and the limits sentence. A string check confirmed that each of the six metric strings in the CHANGELOG also appears in `eval/RESULTS.md`.
- **Deviation from the prompt:** the prompt asked for the set to be described as "hand-written ... (written by me)". That would be false, because Kiro wrote the messages. The CHANGELOG says so instead.
- **README:** a new "Version history" section has three lines (v1.0.0, planned v1.1.0, planned v1.2.0) and a link to `CHANGELOG.md`. No other README line changed (0 removed lines in the diff).
- **Tests:** 41 passed.

### Part C: demo update (commit `9511f43`)

**How the demo is built.** The guided demo lives in `demo.py`.

- `SCENES` is a list of 10 dictionaries with `caption`, `narration`, `message`, `expected_label`, `wait_time` and, on scene 6, `show_explanation`.
- Scenes 3 to 6 type a fictional message and analyse it with `result_view.analyze_message()`, the same function the **Check message** button uses.
- Narration audio is `assets/audio/scene_NN.mp3`, generated from each scene's `narration` by `tools/generate_audio.py` with edge-tts.
- `run_demo()` loops over the scenes.
- `tests/test_demo.py` checks each sample's expected risk. `tests/test_demo_audio.py` requires exactly 10 scenes, each with an audio file.

**Sample messages checked against the narration** (`model.check_message()`, current rules):

| Scene | What the narration and caption say | Real risk | Real red flags | Mismatch? |
|---|---|---|---|---|
| 3 | A fictional bank KYC warning asks for an OTP | High (0.888) | Urgency or threat; Sensitive information request | No |
| 4 | Scam wording can mix English and Hindi | High (1.0) | Urgency or threat; Money or UPI payment request; Prize or lottery claim | No |
| 5 | A genuine transaction alert can mention a bank without asking you to act | Low (0.123) | none | No |
| 6 | The simple explanation uses the model score and detected red flags | Medium (0.656) | Sensitive information request | No |

No mismatch was found, so no narration or sample text changed. Earlier, the comparison script showed that the two rule fixes do not change any demo message's flags or risk.

One observation, left unchanged: on scene 6 the template explanation says the model's 79% score "is high", but the combined risk is Medium. The explanation describes the model probability, not the final risk. That behaviour predates OpenBuild.

**New closing step, "How well does it work?"**

- **Placement:** it runs after the 10 scenes and is not added to `SCENES`. The audio test requires exactly 10 scenes, each with an MP3, and the hard rules forbid editing tests. So the existing scenes, their order, narration and audio are untouched.
- **Content:** the step reads the AFTER precision, recall and F1 from `eval/RESULTS.md` when the demo runs. If the file cannot be read, it points to the file instead. It quotes failure case 3 from `docs/FAILURE_CASES.md` and states the limits.
- **Audio and progress:** it has no narration audio. The progress caption now counts 11 steps.

**Checks:**

- The values read from `eval/RESULTS.md` matched the AFTER column exactly: `1.000 (28 of 28)`, `0.933 (28 of 30)` and `0.966`.
- 41 tests passed.
- Streamlit started headless on port 49184. Health returned `ok` and `GET /` returned HTTP 200. The server was stopped and no process was left.
- A full demo run in AppTest (Fast, sound off) finished with 0 exceptions, no demo errors logged, and the "Demo complete" message.

## 2026-12-04 — Author-written held-out evaluation, Steps 0 and 1

### Held-out file creation (commit `cdc36ab`)

The author supplied 50 messages, and every supplied message is a scam. The request also asked for about 30 scam and 20 genuine messages, but no genuine messages were supplied. Kiro preserved the truthful labels instead of mislabelling 20 scams or inventing AI-written messages and calling them author-written.

Before the file's first commit, Kiro mechanically replaced live-looking domains, phone numbers and the UPI handle with `.example`, masked or invalid placeholders. The scam wording and scenarios remain author-supplied. The file was then committed with the requested subject, `Add author-written held-out evaluation set`, and treated as read-only.

### Step 0: preflight

| Check | Result |
|---|---|
| Branch and worktree | `openbuild-eval`, clean at frozen commit `cdc36ab` |
| Tests | 41 passed |
| Held-out format | UTF-8 without BOM; header exactly `text,label`; every message field double-quoted |
| Held-out labels | 50 `scam`, 0 `genuine`; no invalid label |
| Empty or duplicate data | 0 empty texts, 0 duplicate rows, 0 duplicate texts |
| Exact training duplicates | 0 against the 400-message training data |
| Exact development duplicates | 0 against `eval/messages.csv` |
| `eval/holdout_messages.csv` SHA-256 at start | `B938361686D07F44CDA963D987B3D26477214515E70C765808E407E894EA13C4` |
| `eval/messages.csv` SHA-256 at start | `986CDAE8C9ECF7E4143C9B571667A96DEB467B68A317E4A4EFE558A302B2E520` |
| `model.pkl` SHA-256 | `8A5D91F3439B88931958A4133A62FEA41047862EFCD5497799CE58FB0CF856BB` |

The missing genuine class means this set can measure scam recall but cannot test false positives. Its precision value is not evidence about precision on genuine messages.

### Step 1: held-out evaluation

The completed frozen-rules report is `eval/results_holdout.json`: precision 1.000, recall 0.760 and F1 0.864; confusion matrix `[[0, 0], [12, 38]]` for labels `[genuine, scam]`. All 12 misses are scam messages rated Low. `eval/RESULTS.md` lists every miss and the unrounded values.

The intended one-time command needed terminal-encoding retries. Two invocations performed predictions and then failed while Python tried to print `₹` through Windows CP-1252; neither wrote a report, and no classification was inspected. Running the same command with `PYTHONUTF8=1` produced the only saved report. No code, rule, model or data changed between attempts, and no tuning followed.

A separate no-edit comparison loaded `pre-openbuild:rules.py` with `git show` and wrote `eval/results_holdout_v1.json`. The original v1.0.0 rules produced the same metrics, confusion matrix, misses, flags and risk levels as the frozen current rules. The two development-set fixes had no effect on any held-out message.

### Step 2: documentation wording

- `eval/RESULTS.md` now reports the author-supplied held-out test first, then labels the existing figures as the AI-written development set's BEFORE and AFTER results. No development number changed.
- `docs/OPENBUILD_SUBMISSION.md` puts held-out figures first, then the development comparison. It states the authorship, tuning status and limitations of both sets.
- `CHANGELOG.md` and the README distinguish the AI-written development set from the author-supplied held-out set. The README version history says planned v1.1.0 includes both.
- `docs/FAILURE_CASES.md` keeps the original 3 analysed development failures and adds a brief list of all 12 held-out misses. No new fix is proposed.
- The held-out set's 50/0 label imbalance is stated wherever its results appear: it measures scam recall but cannot test false positives, and its precision is not evidence from genuine messages.
- All metrics added to docs are present in `eval/RESULTS.md`. No real-world accuracy claim was added.

### Step 3: demo closing step

- `demo.py` still has exactly 10 existing scenes. A diff check found no change to any scene caption, narration, message or expected label.
- `read_evaluation_metrics()` now parses the held-out frozen-current column and development AFTER column from `eval/RESULTS.md` after the section retitling.
- The closing step displays held-out precision 1.000 (38 of 38), recall 0.760 (38 of 50) and F1 0.864 first. It then displays development AFTER precision 1.000 (28 of 28), recall 0.933 (28 of 30) and F1 0.966.
- It keeps development failure case 3 and states that each set has 50 fictional messages and one author, the held-out set has no genuine messages, development AFTER was tuned on the same set, and the figures are not real-world accuracy.
- If `eval/RESULTS.md` is missing or the expected tables cannot be parsed, the step points to that file instead of raising an error.
- A parser check matched every displayed value exactly to `eval/RESULTS.md`; 41 tests passed.

### Step 4: final local checks

| Check | Result |
|---|---|
| Full tests | 41 passed |
| Headless app | Started on free port 53755; `/_stcore/health` returned HTTP 200 with `ok`; `GET /` returned HTTP 200; server stopped and the port was free |
| App page | AppTest initial run and Fake KYC check had 0 exceptions; the example showed High with 3 red-flag lines |
| Full guided demo | Fast, sound off; 0 initial exceptions, 0 final exceptions, no demo errors, completion message present |
| Secrets scan vs `pre-openbuild` | 0 AWS, Google, OpenAI, GitHub or Slack keys; 0 private-key blocks, bearer tokens or credential assignments; 0 secret-like filenames; 0 Indian mobile numbers; 0 email addresses. The 4 non-`.example` URLs are public documentation or repository links in `CHANGELOG.md`. Other broad-pattern matches are hashes, dates, metric decimals, test names or ordinary long strings. |
| Frozen files after `cdc36ab` | No change to `rules.py`, `model.py`, `data/messages.csv`, `requirements.txt`, `eval/run_eval.py`, deployment config, or either evaluation CSV |
| `model.pkl` | SHA-256 `8A5D91F3439B88931958A4133A62FEA41047862EFCD5497799CE58FB0CF856BB`, unchanged |

### Step 5: final hashes and commits

- `eval/holdout_messages.csv`: start and end SHA-256 `B938361686D07F44CDA963D987B3D26477214515E70C765808E407E894EA13C4`; no diff after commit `cdc36ab`.
- `eval/messages.csv`: start and end SHA-256 `986CDAE8C9ECF7E4143C9B571667A96DEB467B68A317E4A4EFE558A302B2E520`; no diff after its creation commit.
- Held-out set: `cdc36ab`; results: `d3a5795`; documentation wording: `b65dba1`; demo step: `7f3296d`.
- No rule or model fix followed the held-out result. No push, merge or new v1.1.0/v1.2.0 tag was made.

## 2026-12-04 — Genuine and combined held-out evaluation

### Genuine file creation (commit `8d9a0bd`)

The author supplied 20 genuine message scenarios. Before the file's first commit, Kiro mechanically replaced live-looking phone numbers, account references and URLs with masked values or reserved `.example` domains. The scenarios and labels remain author-supplied. `eval/holdout_genuine.csv` was then treated as read-only.

### Step 0: preflight

| Check | Result |
|---|---|
| Branch and worktree | `openbuild-eval`, clean at frozen commit `8d9a0bd` |
| Tests | 41 passed |
| Genuine file | Valid UTF-8 without BOM; exact `text,label` header; 20 rows, all `genuine`; every message field double-quoted |
| Empty or duplicate data | 0 empty texts, 0 duplicate rows, 0 duplicate texts |
| Exact duplicates | 0 against the 400 training messages, 0 against the AI-written development set, 0 against the 50 held-out scams |
| `eval/messages.csv` SHA-256 at start | `986CDAE8C9ECF7E4143C9B571667A96DEB467B68A317E4A4EFE558A302B2E520` |
| `eval/holdout_messages.csv` SHA-256 at start | `B938361686D07F44CDA963D987B3D26477214515E70C765808E407E894EA13C4` |
| `eval/holdout_genuine.csv` SHA-256 at start | `344059B1C943880B89B0E6CF1B60160D1A968A721585AE1F9EC415A8C6E89124` |
| `model.pkl` SHA-256 | `8A5D91F3439B88931958A4133A62FEA41047862EFCD5497799CE58FB0CF856BB` |

### Step 1: genuine and combined evaluations

**Genuine-only run:** `eval/results_holdout_genuine.json` contains 20 genuine messages and no scams. The scam-positive metric functions report precision 0.0, recall 0.0 and F1 0.0 because there is no positive class. The useful outcome is the confusion matrix `[[12, 8], [0, 0]]`: 12 genuine messages rated Low and 8 false positives rated Medium or High. `eval/RESULTS.md` lists every message's risk and red flags.

**Combined file:** a script concatenated the 50 scam rows and 20 genuine rows without reserializing or editing either source, keeping one header. It verified the output line-for-line. `eval/holdout_combined.csv` has 70 rows (50 scam, 20 genuine), no empty or duplicate text, no exact training or development duplicate, and SHA-256 `01DB1E13E7DAABACBC7AAB735171BBB9ABD9633CD08E1924E2E09B5AAD7C5EA9`.

**Combined run:** `eval/results_holdout_combined.json` reports precision 0.826, recall 0.760 and F1 0.792, with confusion matrix `[[12, 8], [12, 38]]`. There are 20 errors: 12 false negatives and 8 false positives. The unrounded values and every error are in `eval/RESULTS.md`.

**Original rules comparison:** a temporary evaluator loaded `pre-openbuild:rules.py` without editing repo files and wrote `eval/results_holdout_combined_v1.json`. Original v1.0.0 and frozen current rules produced identical combined metrics, confusion matrix, predictions, risk levels and red flags. The development-set improvements did not transfer to any held-out message. No tuning or fix followed these runs.

### Step 2: held-out failure cases

`docs/FAILURE_CASES.md` now leads with 3 verbatim held-out cases:

1. A genuine electricity bill rated High: the required false-positive case.
2. A marketplace QR/PIN scam with a Sensitive information flag but a Low risk.
3. An emergency-friend transfer scam with no flags: the social-engineering case.

Each case records expected vs predicted, red flags, likely cause and whether a general pattern could help. No fix was made. The original 3 development cases remain in a separate section labelled as AI-written data used for tuning.

### Step 3: submission docs and release consolidation

- `docs/OPENBUILD_SUBMISSION.md`, README and CHANGELOG now lead with the combined held-out result: precision 0.826 (38 of 46), recall 0.760 (38 of 50), F1 0.792 and confusion matrix `[[12, 8], [12, 38]]`.
- They state that original v1.0.0 and frozen current rules produced identical held-out outputs. The development improvement did not transfer.
- Limits are explicit: the scam and genuine held-out files were written separately by one human author, the development set was AI-written and used for tuning, all sets are small and fictional, and the figures are not real-world accuracy.
- Versioning is consolidated into one planned v1.1.0 release containing evaluation work, docs and the updated demo step. The planned v1.2.0 line was removed from README; CHANGELOG has no v1.2.0 entry. No tag was created.

### Step 4: demo closing step

- The 10 existing scenes, captions, narration, messages and expected labels remain unchanged.
- `read_evaluation_metrics()` now parses the frozen-current column from the combined held-out comparison and the development AFTER column from `eval/RESULTS.md`.
- The closing step displays combined precision 0.826 (38 of 46), recall 0.760 (38 of 50) and F1 0.792 first, then development AFTER precision 1.000 (28 of 28), recall 0.933 (28 of 30) and F1 0.966.
- It quotes held-out failure case 1, the genuine electricity bill rated High, and states the small-set, separate-file, one-author, AI-development and no-real-world-accuracy limits.
- Missing or unparsable `eval/RESULTS.md` still produces a safe pointer to the results file.
- A parser check matched every displayed value exactly; 41 tests passed.

### Step 5: final checks

| Check | Result |
|---|---|
| Full tests | 41 passed |
| Headless app | Started on free port 52555; health endpoint returned HTTP 200 with `ok`; `GET /` returned HTTP 200; server stopped, port released, 0 Streamlit processes left |
| App page | Initial AppTest and Fake KYC check had 0 exceptions; High panel and 3 red-flag lines present |
| Full demo AppTest | 0 initial exceptions, 0 final exceptions, no demo errors, completion message present |
| Secrets scan vs `pre-openbuild` | 0 key/token/private-key/credential findings, 0 secret-like filenames, 0 Indian mobile numbers, 0 email addresses. Four non-`.example` URLs are public documentation/repository links in CHANGELOG. Broad long-string/number matches are hashes, metric decimals, dates, fictional transaction/order references, test names or ordinary strings. |
| Frozen files since `8d9a0bd` | No change to rules, model code, training data, requirements, deployment config, evaluation runner, or any of the three source evaluation CSVs |
| `model.pkl` | SHA-256 `8A5D91F3439B88931958A4133A62FEA41047862EFCD5497799CE58FB0CF856BB`, unchanged |

### Final source hashes

- `eval/messages.csv`: start/end `986CDAE8C9ECF7E4143C9B571667A96DEB467B68A317E4A4EFE558A302B2E520`.
- `eval/holdout_messages.csv`: start/end `B938361686D07F44CDA963D987B3D26477214515E70C765808E407E894EA13C4`.
- `eval/holdout_genuine.csv`: start/end `344059B1C943880B89B0E6CF1B60160D1A968A721585AE1F9EC415A8C6E89124`.
- Generated `eval/holdout_combined.csv`: `01DB1E13E7DAABACBC7AAB735171BBB9ABD9633CD08E1924E2E09B5AAD7C5EA9`.

No push, merge, main change, v1.1.0/v1.2.0 tag or post-held-out fix was made.

## 2026-12-04 — Final submission identity and link

- Replaced the submission name placeholders with **Zainab Malik**.
- Replaced the review prompt with Zainab Malik's completed review statement.
- Linked README's `pre-openbuild` reference to `https://github.com/hafeza-zainab/ScamSpotter/tree/pre-openbuild`.
- Verified `eval/holdout_messages.csv` still has SHA-256 `B938361686D07F44CDA963D987B3D26477214515E70C765808E407E894EA13C4` and git blob `2739a18eaeb6212e4ace14a9a097c965ecf58a69`, exactly matching its creation commit `cdc36ab`. Its author-supplied scam wording has not changed.

## 2026-12-04 — v1.1.1 guided-demo audio hotfix

The release recording exposed the same issue a user saw in the live app: Sound appeared checked and speed appeared Normal, but the demo reached its final step in about ten seconds with no narration.

**Root cause:** `play_scene_audio()` passed `key=` to `streamlit.components.v1.html()`. Streamlit 1.67's real signature has no `key` parameter, so every scene raised `TypeError` before creating its audio component. The outer optional-audio handler continued with zero audio duration, which also collapsed scene timing.

**Fix:** removed only the unsupported argument and added `test_scene_audio_uses_supported_streamlit_html_arguments`. Its mock has the same supported keyword-only shape as the real API, so reintroducing `key` fails the test.

**Checks:**

- Audio test file: 16 passed.
- Full suite: 42 passed.
- Before Render redeployed, the live demo reached the final step in 9.6 seconds with 0 audio play calls.
- After Render redeployed commit `2be02ce`, the live demo made 10 audio play calls; all 10 resolved and 0 were rejected. It reached the final step after 84.6 seconds and completed after 96.1 seconds at Normal speed.
- The combined metrics, held-out failure and limitations remained present on the final step.
