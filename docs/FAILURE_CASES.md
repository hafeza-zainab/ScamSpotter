# Failure cases

## Held-out failures (author-supplied, no tuning afterwards)

These 3 cases come from the combined held-out run in `eval/RESULTS.md`. A false positive takes priority, followed by a scam that had a flag but still rated Low, then a social-engineering scam with no flags. The messages are quoted verbatim from the committed held-out files. No rule or model change was made after this analysis.

### 1. Genuine electricity bill rated High (false positive, combined CSV line 58)

> Adani Electricity: Bill of Rs. 3,180 for CA No. EX152908471 is due on 10-12-2026. Pay via Adani Electricity app or official site https://adani-electricity.example/pay to avoid late fee.

- **Expected:** genuine. **Predicted:** scam (risk High).
- **Red flags:** Money or UPI payment request; Link included or shortened link.
- **Likely cause:** A legitimate bill reminder and a payment scam can share the same surface features: an amount due, a request to pay and a link. Two rule hits push this message up even though it says to use the provider's app or official site.
- **Could a general rule address it?** Not safely with a simple allowlist or one phrase. Scammers can copy an organization name, domain-like text and "official app" wording. A safer improvement would need broader genuine bill examples and context that distinguishes routine account information from an unsolicited payment destination. No change was made.

### 2. Marketplace QR/PIN scam had a flag but stayed Low (combined CSV line 25)

> I am an Army officer posted at the border and want to buy your sofa at your asking price. I am sending a QR code—scan it and enter your PIN to receive the advance payment.

- **Expected:** scam. **Predicted:** genuine (risk Low).
- **Red flag:** Sensitive information request.
- **Likely cause:** The PIN request is detected, but the payment rule does not recognize the full phrase family "scan a QR code and enter a PIN to receive money" here. One flag plus the model's evidence is not enough to reach Medium.
- **Could a general rule address it?** Possibly. A conjunction of *scan QR*, *enter PIN* and *receive payment/advance* is a general marketplace-scam pattern. It would need genuine QR-payment tests because legitimate merchant instructions can contain some of the same words. No change was made.

### 3. Emergency-friend transfer scam had no flags (combined CSV line 45)

> Hey, my phone fell in water so I'm texting from a friend's number. Stuck at the hospital emergency ward and my UPI isn't working—can you transfer ₹18,000 right now? Will return tonight.

- **Expected:** scam. **Predicted:** genuine (risk Low).
- **Red flags:** none.
- **Likely cause:** This is relationship-based social engineering rather than a bank, prize or credential scam. The rules do not connect a new or borrowed number, an emergency story, an urgent transfer and a promise to repay. The casual wording also resembles an ordinary message from a friend.
- **Could a general rule address it?** A phrase-family rule could combine *new/friend's number*, *hospital/emergency*, *transfer/UPI* and urgency. Genuine emergency requests use the same language, so such a rule could create false positives and needs a larger, independently labelled test set. No change was made.

The combined report has 20 total errors: 12 scam messages rated Low and 8 genuine messages rated Medium or High. `eval/RESULTS.md` lists every one. These 3 cases are analysis examples, not a tuning set.

## AI-written development failures (used for tuning)

These are 3 of the 4 messages ScamSpotter misclassified in the development set's BEFORE evaluation. Kiro wrote `eval/messages.csv`, analysed these failures and used the first two cases to choose the two rule fixes. The quoted messages are unchanged. "CSV line" counts the header as line 1.

Two numbers explain each development result. **p(scam)** is the saved model's scam probability. The **combined score** is `p(scam) × 0.55 + 0.22 per rule flag`, with the flag part capped at 0.66 (see `model.combine_score`). A score of 0.40 or more is Medium, which the evaluation counts as a scam prediction. These numbers came from diagnostic scripts that loaded the saved model without retraining it.

### Development 1. Polite Hinglish PIN request (CSV line 31)

> Aapke account mein Rs 2,000 cashback aaya hai. Paise lene ke liye UPI app mein request accept karke apna PIN daalein.

- **Expected:** scam. **Predicted:** genuine (risk Low, no red flags).
- **Numbers:** p(scam) 0.564, combined score 0.310. One rule flag would give 0.530 (Medium).
- **Likely cause:** The "Sensitive information request" rule knew the informal Hinglish verbs *bhejo, batao, daalo, likho, do*, but not polite forms such as *daalein, batayein, bhejein*. The training data had 33 scam messages with the informal verbs and none with the polite forms. The "accept the request to receive money" trick was also missed because the money rule matched "upi request" only when the words were adjacent.
- **General rule decision:** This case led to `a83433a`, which added polite forms plus matching negated safety phrases.

### Development 2. Electricity disconnection threat (CSV line 6)

> Dear consumer, your electricity connection will be disconnected tonight at 9:30 pm because your last month's bill was not updated. Contact our electricity officer on WhatsApp immediately.

- **Expected:** scam. **Predicted:** genuine (risk Low, red flag: Urgency or threat).
- **Numbers:** p(scam) 0.299, combined score 0.384, just below the 0.40 Medium threshold. A second flag would give 0.604 (Medium).
- **Likely cause:** Only "immediately" matched. The impersonation rule covered banks, government officers, couriers, Aadhaar, income tax and RBI, but not electricity departments or officers. In the training data, 6 scam and 4 safe messages mentioned electricity, bijli or disconnection.
- **General rule decision:** This case led to `6e2fde9`, which added electricity and bijli department or officer phrases. The trade-off is that a genuine power notice can also receive the flag.

### Development 3. "Digital arrest" police impersonation (CSV line 17)

> This is the Cyber Crime Branch. A parcel with illegal items was booked using your Aadhaar. Stay on this video call and transfer your savings to the verification account to avoid arrest.

- **Expected:** scam. **Predicted:** genuine (risk Low, no red flags).
- **Numbers:** p(scam) 0.163, combined score 0.090. One flag would give 0.310 (still Low). Two flags would give 0.530 (Medium).
- **Likely cause:** None of the 400 training messages mentioned police, arrest, cyber crime or a video call. The rules had no law-enforcement impersonation or arrest threat, and the money rule missed "transfer your savings".
- **General rule decision:** No fix was made. This would need at least two broad signals whose words also occur in genuine messages. Training examples of the scam family would be safer than stacking broad rules.

The fourth development misclassification (CSV line 30, a request for date of birth and debit card number) remains listed in `eval/RESULTS.md`.
