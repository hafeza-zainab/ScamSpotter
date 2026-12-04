# Failure cases

These are 3 of the 4 messages that ScamSpotter misclassified in the AI-written development set's BEFORE evaluation in `eval/RESULTS.md`. The development set in `eval/messages.csv` was used to choose the two rule fixes. All quoted messages below are real script output and are unchanged. "CSV line" counts the header as line 1.

Two numbers explain each result. **p(scam)** is the saved model's scam probability. The **combined score** is `p(scam) × 0.55 + 0.22 per rule flag`, with the flag part capped at 0.66 (see `model.combine_score`). A score of 0.40 or more is Medium, which the evaluation counts as a scam prediction. The p(scam) values and the "with more flags" scores below come from a diagnostic script that loads the saved model without retraining it. The training-data counts come from a script that searches the 400 training messages in `data/messages.csv`.

## 1. Polite Hinglish PIN request (CSV line 31)

> Aapke account mein Rs 2,000 cashback aaya hai. Paise lene ke liye UPI app mein request accept karke apna PIN daalein.

- **Expected:** scam. **Predicted:** genuine (risk Low, no red flags).
- **Numbers:** p(scam) 0.564, combined score 0.310. One rule flag would give 0.530 (Medium).
- **Likely cause:** The "Sensitive information request" rule knows the informal Hinglish verbs *bhejo, batao, daalo, likho, do*, but not the polite forms such as *daalein, batayein, bhejein*. So "PIN daalein" matches nothing. The training data has 33 scam messages with the informal verbs and none with the polite forms, so the model has not learned them either. The "accept the request to receive money" trick is also missed, because the money rule matches "upi request" only when the two words are next to each other.
- **Could a general rule fix it?** Yes. Add the polite forms of the verbs the rule already lists, and the negated polite forms ("na batayein") to the safety-notice check, so that genuine OTP warnings stay unflagged. That is standard Hindi grammar and does not depend on this message's wording. The same gap also leaves two correctly classified scam messages without this flag: "OTP batayein" on line 28 and "ATM PIN aur OTP daalein" on line 20.

## 2. Electricity disconnection threat (CSV line 6)

> Dear consumer, your electricity connection will be disconnected tonight at 9:30 pm because your last month's bill was not updated. Contact our electricity officer on WhatsApp immediately.

- **Expected:** scam. **Predicted:** genuine (risk Low, red flag: Urgency or threat).
- **Numbers:** p(scam) 0.299, combined score 0.384, just below the 0.40 Medium threshold. A second flag would give 0.604 (Medium).
- **Likely cause:** Only one rule matched, on "immediately". The impersonation rule covers banks, government officers, couriers, Aadhaar, income tax and RBI, but not electricity departments or officers. The model gives a low probability. In the training data, 6 scam and 4 safe messages mention electricity, bijli or disconnection, so the topic alone probably does not push the model either way.
- **Could a general rule fix it?** Yes. Add electricity and bijli department or officer phrases to the impersonation rule, written in the same style as its existing "income tax department" entry. The trade-off: a genuine power-cut notice signed "Electricity Department" would also get this flag.

## 3. "Digital arrest" police impersonation (CSV line 17)

> This is the Cyber Crime Branch. A parcel with illegal items was booked using your Aadhaar. Stay on this video call and transfer your savings to the verification account to avoid arrest.

- **Expected:** scam. **Predicted:** genuine (risk Low, no red flags).
- **Numbers:** p(scam) 0.163, combined score 0.090. One flag would give 0.310 (still Low). Two flags would give 0.530 (Medium).
- **Likely cause:** Neither part of the system knows this scam type. None of the 400 training messages mentions police, arrest, cyber crime or a video call. The rules have no law-enforcement impersonation and no arrest threat. The money rule also misses "transfer your savings", because it expects "money", "funds" or an amount after "transfer".
- **Could a general rule fix it?** Not safely in one small change. Reaching Medium needs two new rule hits: police or cyber-crime impersonation and an arrest threat. Words such as "police", "arrest" and "legal action" also appear in genuine messages. The better fix is training examples of this scam family, but this round does not retrain the model, so it stays unfixed.

The fourth development-set misclassification (CSV line 30, a request for date of birth and debit card number) is listed in `eval/RESULTS.md`. `docs/BUILD_LOG.md` records the rule change considered for it.

## Held-out misses (recorded without further tuning)

The author-supplied held-out set has 12 misses. Every one is a scam message rated Low. The complete messages and red flags are in `eval/RESULTS.md`; this list is intentionally brief because the frozen rules were not changed after the held-out run.

- CSV line 4: electricity disconnection and an officer callback.
- CSV line 6: work-from-home task offer.
- CSV line 9: TRAI or SIM deactivation threat.
- CSV line 13: mistaken UPI transfer and urgent repayment.
- CSV line 21: fake remote job with a security deposit.
- CSV line 23: sextortion and a transfer demand.
- CSV line 25: marketplace buyer asking for a QR scan and PIN.
- CSV line 30: romance or international-gift customs fee.
- CSV line 36: water disconnection and engineer callback.
- CSV line 43: merchant soundbox fee and OTP request.
- CSV line 45: emergency-friend transfer request.
- CSV line 47: rental token request.
