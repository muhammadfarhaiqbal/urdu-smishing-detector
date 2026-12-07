# 🛡️ Urdu Smishing Detector

Detects fraud (smishing) SMS messages in **Urdu script and Roman Urdu** — the
kind of fake prize, JazzCash/Easypaisa, bank-block, PTA/FBR, job-offer and
OTP-theft messages common in Pakistan.

Two layers:
1. **Rule-based scoring** — suspicious keywords (Urdu + Roman Urdu), shortened
   URLs (bit.ly, tinyurl…), urgency words, OTP requests.
2. **Machine learning** — TF-IDF + Logistic Regression trained on the included
   dataset. Final score = 0.6 × ML probability + 0.4 × rule score.
   Verdict is **SUSPICIOUS** at 0.50 or above, otherwise **SAFE**.

## Files

| File | What it is |
|---|---|
| `dataset.csv` | 220 labelled SMS (110 smishing / 110 legit), SYNTHETIC examples only |
| `make_dataset.py` | Regenerates `dataset.csv` |
| `detector.py` | The detector (rules + ML), usable from the command line |
| `train.py` | Trains the model, prints accuracy/precision/recall, saves `model.pkl` |
| `app.py` | Flask web demo (localhost only) — paste an SMS, get the verdict |
| `tests/test_detector.py` | Unit tests (10 smishing must flag, 10 legit must pass) |
| `requirements.txt` | Python dependencies |
| `model.pkl` / `metrics.json` | Trained model + test metrics (created by `train.py`) |

## Install & run

```bash
# 1. Create a virtual environment (recommended) and install dependencies
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Train the model (creates model.pkl)
python3 train.py

# 3. Check one SMS from the command line
python3 detector.py "Mubarak ho! Ap 50000 rupay ka inaam jeet gaye hain, claim karne ke liye bit.ly/prize99 par click karein"

# 4. Run the tests
python3 -m unittest discover -s tests -v

# 5. Run the web demo, then open http://127.0.0.1:5000
python3 app.py
```

## Example output

```
Verdict: SUSPICIOUS  (confidence 89%)
Combined score: 0.89  |  Rule score: 75/100  |  ML P(smishing): 0.99
Method: rules + ML
Reasons:
  - Prize/lottery claim (matched: mubarak ho, inaam, jeet gaye)
  - Shortened suspicious link (bit.ly/prize99)
  - Money amount + link in same message
  - ML model P(smishing) = 0.99
```

A plain legit message with no link, prize claim or OTP request scores low
on both layers, for example:

```
Verdict: SAFE  (confidence 97%)
Combined score: 0.03  |  Rule score: 5/100  |  ML P(smishing): 0.02
Method: rules + ML
Reasons:
  - No suspicious keywords, links or OTP request found
  - ML model P(smishing) = 0.02
```

## Reading the verdict

- **SUSPICIOUS (combined score 0.50 or above):** treat the message as a
  likely scam. Do not click its links, and never share an OTP, PIN,
  password or bank details.
- **SAFE (below 0.50):** no suspicious signals were found — but this is
  not a guarantee. See "Honest limits" below. When in doubt, verify
  through the bank or service's official app or helpline, not through
  any number or link in the message.
- The combined score is `0.6 × ML probability + 0.4 × rule score`, so a
  message can be flagged by either layer on its own.

## Honest limits — please read

- **The dataset is synthetic.** All 220 messages were invented as examples;
  **no real SMS, account or phone was used.** Accuracy on real messages is
  **NOT guaranteed**.
- **Roman Urdu spelling varies a lot** ("jeet", "jeeth", "jeet gaye") — the
  model can miss new spellings and new scam wordings. Fraudsters change
  their wording; any detector needs retraining with fresh examples.
- This tool **classifies text only**. It cannot block SMS on a phone, read
  your inbox, or prove a message is safe — a "SAFE" verdict is not a
  guarantee. **Never share your OTP, PIN, password or bank details with
  anyone, even if a message looks real.**

## Adding real messages

If you want to improve the dataset with real messages, only use messages
**you received yourself, or that someone shared with you with their clear
consent**. Remove names, phone numbers and account numbers first, then add
rows to `dataset.csv` (`text,label,category,language,source`) and re-run
`python3 train.py`.
