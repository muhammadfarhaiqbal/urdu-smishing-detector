#!/usr/bin/env python3
"""Urdu Smishing Detector — two-layer detector.

Layer A (rules): suspicious keywords (Urdu script + Roman Urdu), shortened
URLs, urgency words, OTP requests, unknown-sender patterns.
Layer B (ML): TF-IDF + Logistic Regression trained on dataset.csv (see train.py).

Final verdict combines both:  score = 0.6 * ML_prob + 0.4 * (rule_score/100)
Verdict SUSPICIOUS when score >= 0.50, else SAFE.

Usage:
    python3 detector.py "paste the SMS text here"
    python3 detector.py --file message.txt
    python3 detector.py --interactive
"""
import argparse
import os
import pickle
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(HERE, "model.pkl")

# ------------------------------------------------------------------ rules ----
# (keywords, points, human-readable reason)
KEYWORD_RULES = [
    # prize / lottery
    (["jeet gaye", "jeet gaye hain", "jeet", "inaam", "انعام", "جیت گئے", "لکی ڈرا",
      "lucky draw", "bumper prize", "cash prize", "winner", "mubarak ho", "مبارک ہو"],
     25, "Prize/lottery claim"),
    # payment wallets
    (["jazzcash", "easypaisa", "جیز کیش", "mpin", "ایم پن", "account block",
      "account band", "اکاؤنٹ بلاک", "account verify"],
     20, "Wallet/account verification request"),
    # bank block / card
    (["account block", "block kar diya", "block ho gaya", "unblock", "ان بلاک",
      "debit card block", "card active", "اکاؤنٹ بلاک"],
     20, "Bank account/card block threat"),
    # PTA / FBR / government
    (["pta", "پی ٹی اے", "fbr", "sim block", "سم بلاک", "tax baaqi", "tax return",
      "cnic verify", "شناختی کارڈ"],
     20, "Fake government (PTA/FBR/SIM) message"),
    # OTP theft
    (["otp bataein", "otp share", "otp bhejein", "او ٹی پی", "otp", "verification code",
      "اپنا otp", "tell the otp"],
     25, "OTP request / OTP theft attempt"),
    # job / loan / welfare scams
    (["job offer", "ghar baithe", "visa", "registration fees", "fees jama",
      "bisp", "ehsaas", "احساس", "asaan loan", "loan", "mustahiq"],
     15, "Fake job/loan/welfare offer"),
    # investment / double money
    (["double", "invest", "guaranteed profit", "bitcoin", "profit"],
     15, "Get-rich-quick / investment promise"),
    # urgency pressure
    (["foran", "abhi", "jaldi karein", "24 ghante", "24 hours", "urgent", "fori tor",
      "warna", "khatam", "last chance"],
     10, "Urgency pressure words"),
    # suspicious actions
    (["click karein", "link par click", "details dein", "details do", "pin bataein",
      "pin share", "bank details", "لنک پر کلک کریں"],
     15, "Asks you to click a link / share details"),
]

SHORTENERS = ["bit.ly", "tinyurl", "shorturl.at", "goo.gl", "t.co", "is.gd",
              "cutt.ly", "rb.gy", "shorte.st"]
URL_RE = re.compile(r"https?://\S+|www\.\S+|bit\.ly/\S+|tinyurl\.com/\S+|shorturl\.at/\S+", re.I)
MONEY_RE = re.compile(r"(\d[\d,]*)\s*(rupay|rupees|rs\.?|روپے)", re.I)
OTP_CODE_RE = re.compile(r"\b\d{4,6}\b")


def rule_score(text):
    """Return (score 0-100, [reasons]). Case-insensitive substring matching."""
    low = text.lower()
    score, reasons = 0, []
    for keywords, points, reason in KEYWORD_RULES:
        hit = [k for k in keywords if k.lower() in low]
        if hit:
            score += points
            reasons.append(f"{reason} (matched: {', '.join(hit[:3])})")
    # shortened / suspicious link
    urls = URL_RE.findall(text)
    if any(s in u.lower() for u in urls for s in SHORTENERS):
        score += 25
        reasons.append(f"Shortened suspicious link ({urls[0]})")
    elif urls:
        score += 5
        reasons.append(f"Contains a link ({urls[0]})")
    # big money amount + link together is a classic prize scam
    if MONEY_RE.search(text) and urls:
        score += 10
        reasons.append("Money amount + link in same message")
    # OTP code present AND asks to share it
    if OTP_CODE_RE.search(text) and ("otp" in low or "او ٹی پی" in low):
        if any(w in low for w in ["bataein", "share", "bhejein", "tell", "send"]):
            score += 10
            reasons.append("OTP code + request to share it")
    return min(score, 100), reasons


# --------------------------------------------------------------------- ML ----
def load_model():
    if not os.path.exists(MODEL_PATH):
        return None
    with open(MODEL_PATH, "rb") as f:
        return pickle.load(f)


def ml_probability(text, model):
    """P(smishing) from the trained pipeline, or None if no model."""
    if model is None:
        return None
    try:
        proba = model.predict_proba([text])[0]
        classes = list(model.classes_)
        return float(proba[classes.index("smishing")])
    except Exception:
        return None


# ----------------------------------------------------------------- analyse ---
def analyze(text, model=None, model_loaded=None):
    """Analyse one SMS. Returns a dict with verdict, scores and reasons."""
    if model_loaded is None:
        model_loaded = load_model() if model is None else model
    r_score, reasons = rule_score(text)
    ml_p = ml_probability(text, model_loaded)
    if ml_p is None:
        combined = r_score / 100.0
        method = "rules-only (no model.pkl — run train.py first)"
    else:
        combined = 0.6 * ml_p + 0.4 * (r_score / 100.0)
        method = "rules + ML"
    verdict = "SUSPICIOUS" if combined >= 0.50 else "SAFE"
    confidence = round(combined if verdict == "SUSPICIOUS" else 1 - combined, 3)
    if ml_p is not None:
        reasons = reasons + [f"ML model P(smishing) = {ml_p:.2f}"]
    return {
        "text": text,
        "verdict": verdict,
        "confidence": confidence,
        "combined_score": round(combined, 3),
        "rule_score": r_score,
        "ml_probability": (round(ml_p, 3) if ml_p is not None else None),
        "method": method,
        "reasons": reasons,
    }


def format_result(r):
    lines = [
        f"Verdict: {r['verdict']}  (confidence {r['confidence']:.0%})",
        f"Combined score: {r['combined_score']}  |  Rule score: {r['rule_score']}/100  |  "
        f"ML P(smishing): {r['ml_probability'] if r['ml_probability'] is not None else 'n/a'}",
        f"Method: {r['method']}",
    ]
    if r["reasons"]:
        lines.append("Reasons:")
        lines += [f"  - {x}" for x in r["reasons"]]
    else:
        lines.append("Reasons: none — no suspicious signals found.")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Urdu Smishing Detector")
    ap.add_argument("text", nargs="?", help="SMS text to check")
    ap.add_argument("--file", help="Read SMS text from a file")
    ap.add_argument("--interactive", action="store_true", help="Ask for SMS text")
    args = ap.parse_args()
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            text = f.read().strip()
    elif args.text:
        text = args.text
    elif args.interactive:
        text = input("Paste the SMS: ").strip()
    else:
        ap.print_help()
        sys.exit(1)
    print(format_result(analyze(text)))


if __name__ == "__main__":
    main()
