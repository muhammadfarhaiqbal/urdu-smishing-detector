#!/usr/bin/env python3
"""Web demo for the Urdu Smishing Detector (Flask, localhost only).

Run:   python3 app.py
Open:  http://127.0.0.1:5000
Paste an SMS, get SAFE / SUSPICIOUS + confidence + reasons.
"""
import os

from flask import Flask, request, render_template_string

from detector import analyze

app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Urdu Smishing Detector</title>
<style>
body{font-family:system-ui,Arial,sans-serif;max-width:640px;margin:40px auto;padding:0 16px;background:#f6f6f6;color:#222}
h1{font-size:22px}.card{background:#fff;border-radius:10px;padding:20px;box-shadow:0 2px 8px rgba(0,0,0,.08)}
textarea{width:100%;height:110px;font-size:15px;padding:10px;box-sizing:border-box}
button{background:#0b5cad;color:#fff;border:0;border-radius:6px;padding:10px 18px;font-size:15px;cursor:pointer}
.verdict{font-size:22px;font-weight:700;margin:12px 0}
.safe{color:#137a2e}.bad{color:#b00020}
ul{margin:6px 0}.note{font-size:13px;color:#666;margin-top:16px}
</style></head><body>
<div class="card">
<h1>🛡️ Urdu Smishing Detector</h1>
<p>Paste an SMS (Urdu script or Roman Urdu) to check if it is a fraud / smishing message.</p>
<form method="post">
<textarea name="sms" placeholder="Mubarak ho! Ap 50000 rupay ka inaam jeet gaye hain...">{{ sms }}</textarea><br><br>
<button type="submit">Check SMS</button>
</form>
{% if result %}
<hr>
<div class="verdict {{ 'bad' if result.verdict=='SUSPICIOUS' else 'safe' }}">
{{ '⚠️ SUSPICIOUS — ye fraud ho sakta hai!' if result.verdict=='SUSPICIOUS' else '✅ SAFE — koi shak wali baat nahi mili' }}
</div>
<p>Confidence: <b>{{ (result.confidence*100)|round(1) }}%</b> &nbsp;|&nbsp;
Rule score: {{ result.rule_score }}/100 &nbsp;|&nbsp;
ML P(smishing): {{ result.ml_probability if result.ml_probability is not none else 'n/a' }}</p>
{% if result.reasons %}
<p><b>Reasons:</b></p>
<ul>{% for r in result.reasons %}<li>{{ r }}</li>{% endfor %}</ul>
{% else %}
<p>No suspicious signals found.</p>
{% endif %}
{% endif %}
<p class="note">Demo only — trained on 220 synthetic example messages. Accuracy on real
messages is NOT guaranteed. Never share your OTP, PIN or bank details with anyone.</p>
</div></body></html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    sms, result = "", None
    if request.method == "POST":
        sms = request.form.get("sms", "").strip()
        if sms:
            result = analyze(sms)
    return render_template_string(PAGE, sms=sms, result=result)


if __name__ == "__main__":
    print("Open http://127.0.0.1:5000 in your browser (Ctrl+C to stop).")
    app.run(host="127.0.0.1", port=5000, debug=False)
