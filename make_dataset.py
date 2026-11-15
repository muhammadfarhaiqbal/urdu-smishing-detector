#!/usr/bin/env python3
"""Generate dataset.csv — 200+ SYNTHETIC example SMS (100 smishing, 100 legit).

Every message is invented for testing the detector. No real SMS was used.
Mix of Urdu script and Roman Urdu. Run: python3 make_dataset.py
"""
import csv
import random

random.seed(42)

AMOUNTS = ["5000", "25000", "50000", "100000", "250000", "1000000"]
NAMES = ["Ahmed", "Ali", "Bilal", "Hassan", "Usman", "Ayesha", "Fatima", "Sana"]
SHORT_LINKS = ["bit.ly/abc123", "bit.ly/xyz99", "tinyurl.com/prize7",
               "bit.ly/cash21", "tinyurl.com/winpk", "bit.ly/jazzcash9",
               "shorturl.at/kL9pQ", "bit.ly/bisp88", "tinyurl.com/loanpk"]

# ---------------------------------------------------------------- smishing ----
# Each entry: (template, category). {amt}, {link}, {name} are filled in.
SMISH_TEMPLATES = [
    # 1. Fake prize / lottery
    ("Mubarak ho! Ap {amt} rupay ka inaam jeet gaye hain. Inaam hasil karne ke liye is link par click karein: {link}", "prize"),
    ("Congratulations! Aap ne lucky draw mein {amt} jeeta hai. Claim karne ke liye abhi click karein {link}", "prize"),
    ("Mubarak ho {name}, apka number lucky draw mein select hua hai. {amt} ka inaam hasil karne ke liye {link} par jayein", "prize"),
    ("آپ کو مبارک ہو! آپ {amt} روپے کا انعام جیت گئے ہیں۔ انعام حاصل کرنے کے لیے اس لنک پر کلک کریں: {link}", "prize"),
    ("آپ کا موبائل نمبر لکی ڈرا میں منتخب ہوا ہے، {amt} روپے جیتنے کے لیے ابھی رابطہ کریں", "prize"),
    ("Lucky draw winner! Aap ko {amt} ka cash prize mila hai. Details ke liye {link} kholein, jaldi karein warna inaam khatam", "prize"),
    ("Bumper prize {amt} sirf apke liye! Claim karne ke liye apna CNIC number aur bank details bhejein", "prize"),
    ("Jeeto {amt} rupay! Bas is link par click karo aur apni details do {link}", "prize"),
    # 2. Fake JazzCash / Easypaisa
    ("JazzCash: Apke account mein {amt} rupay receive hue hain. Confirm karne ke liye apna MPIN aur OTP share karein", "payment"),
    ("Easypaisa: Apko {amt} bheje gaye hain. Paise hasil karne ke liye is link par click karein {link}", "payment"),
    ("جیز کیش: آپ کے اکاؤنٹ میں {amt} روپے موصول ہوئے ہیں۔ تصدیق کے لیے اپنا ایم پن بتائیں", "payment"),
    ("JazzCash account block hone wala hai! Block se bachne ke liye apna PIN aur OTP abhi bhejein", "payment"),
    ("Apka Easypaisa account verify nahi hai. {link} par apni details dein warna account band ho jayega", "payment"),
    ("JazzCash helpline: Apke account se {amt} katne wale hain. Rokne ke liye foran apna OTP bataein", "payment"),
    # 3. Fake bank account block
    ("HBL Alert: Apka account block kar diya jayega. Unblock karne ke liye {link} par apni details update karein", "bank"),
    ("UBL: Apka debit card block ho gaya hai. Card active karne ke liye apna PIN aur OTP share karein", "bank"),
    ("Meezan Bank: Apke account mein ghalat activity hui hai. Verify karne ke liye {link} par click karein", "bank"),
    ("آپ کا بینک اکاؤنٹ بلاک ہونے والا ہے۔ ان بلاک کرنے کے لیے اپنا پن اور او ٹی پی بھیجیں", "bank"),
    ("Allied Bank: Apka account 24 ghante mein band ho jayega. Bachne ke liye apni details {link} par dein", "bank"),
    ("Bank Alfalah: Apke account se {amt} ki payment hui hai. Agar apne nahi ki to foran {link} par report karein", "bank"),
    # 4. Fake PTA / FBR
    ("PTA: Apki SIM 24 ghante mein block kar di jayegi. SIM active rakhne ke liye {link} par CNIC verify karein", "pta"),
    ("FBR: Apke naam par {amt} ka tax baaqi hai. Jurmana se bachne ke liye foran payment karein {link}", "pta"),
    ("پی ٹی اے: آپ کی سم بلاک ہونے والی ہے۔ تصدیق کے لیے اپنا شناختی کارڈ نمبر بھیجیں", "pta"),
    ("PTA Alert: Apka CNIC 3 SIMs par use ho raha hai. Block karne ke liye apna OTP share karein", "pta"),
    ("FBR Notice: Apka tax return incomplete hai. Penalty se bachne ke liye {link} par details dein", "pta"),
    # 5. Fake job offers
    ("Job Offer: Ghar baithe {amt} mahina kamayein! Registration ke liye {amt} fees jama karwayein, details {link}", "job"),
    ("Congratulations! Apko Dubai mein job mil gayi hai. Visa ke liye {amt} fees jama karwayein {link}", "job"),
    ("Part time job, roz {amt} kamayein, koi experience nahi chahiye. Apply karne ke liye WhatsApp par rabta karein", "job"),
    ("آپ کو نوکری مل گئی ہے! ویزا اور ٹکٹ کے لیے فیس جمع کروائیں، تفصیل کے لیے لنک پر کلک کریں {link}", "job"),
    # 6. OTP theft
    ("Apka OTP 482913 hai. Ye code kisi ko bhi na batayein. Hum apke bank se bol rahe hain, verification ke liye OTP bataein", "otp"),
    ("Verification code: 937104. Apna account verify karne ke liye ye OTP hamare agent ko bataein", "otp"),
    ("آپ کا او ٹی پی 558201 ہے۔ اکاؤنٹ کی تصدیق کے لیے یہ کوڈ ہمیں بھیجیں", "otp"),
    ("Your OTP is 193847. Do NOT share it with anyone. Call us and tell the OTP to unblock your account", "otp"),
    # 7. Fake loan / BISP / Ehsaas
    ("BISP: Apko {amt} ki qist mil gayi hai. Paise hasil karne ke liye {link} par apni details dein", "loan"),
    ("Ehsaas Program: Ap {amt} ke mustahiq hain. Registration ke liye apna CNIC aur OTP bhejein", "loan"),
    ("Foran loan {amt} tak, bina zamanat! Apply karne ke liye {link} par click karein", "loan"),
    ("احساس پروگرام: آپ کو {amt} روپے ملنے والے ہیں۔ حاصل کرنے کے لیے اپنا شناختی کارڈ نمبر بھیجیں", "loan"),
    ("Asaan loan, sirf CNIC par {amt} hasil karein. Fees jama karwayein aur loan payein {link}", "loan"),
    # 8. Fake delivery / customs fee
    ("TCS: Apka parcel ruk gaya hai. Delivery ke liye {amt} customs fees pay karein {link}", "delivery"),
    ("Apka parcel airport par hai. {amt} fees pay karein warna parcel wapis ho jayega {link}", "delivery"),
    ("Daraz: Apka order deliver nahi ho saka. Address confirm karne ke liye {link} par click karein", "delivery"),
    # 9. Crypto / double money
    ("Invest {amt} aur 7 din mein double payein! Guaranteed profit, abhi join karein {link}", "investment"),
    ("Bitcoin mein invest karein, rozana {amt} profit! Details ke liye WhatsApp karein", "investment"),
    ("Double your money in 24 hours! Sirf {amt} invest karein, profit foran milega {link}", "investment"),
]

# ------------------------------------------------------------------- legit ----
LEGIT_TEMPLATES = [
    # 1. Real bank alerts
    ("HBL: Rs. {amt} debited from your account ending 4821 on 15-Nov-2026. Avl Bal Rs. 125,400.", "bank_alert"),
    ("UBL: Your account has been credited with Rs. {amt}. Available balance Rs. 87,250.", "bank_alert"),
    ("Meezan Bank: Transaction of Rs. {amt} at Mart, Lahore. If not done by you, call 111-331-331.", "bank_alert"),
    ("Allied Bank: Rs. {amt} withdrawn via ATM, Bahawalpur. Avl Bal Rs. 45,800.", "bank_alert"),
    ("HBL: Your debit card ending 7391 will expire next month. Visit any branch for renewal.", "bank_alert"),
    ("Bank Alfalah: Your monthly statement is ready. View it on Alfa app or internet banking.", "bank_alert"),
    # 2. Delivery
    ("TCS: Your parcel #PK12345678 is out for delivery today. Rider will call you.", "delivery"),
    ("Leopards Courier: Your shipment has arrived at Bahawalpur office. Collect with CNIC.", "delivery"),
    ("Daraz: Your order #987654321 has been delivered. Rate your experience in the app.", "delivery"),
    ("TCS: Parcel delivered to {name}. Thank you for using TCS.", "delivery"),
    ("Your foodpanda order is on the way. Rider {name} will arrive in 25 minutes.", "delivery"),
    # 3. Friend / family
    ("Salam {name}, kal university mein class 9 baje hai, notes le kar aana.", "personal"),
    ("Ammi ne kaha hai ghar aate hue sabzi le aana.", "personal"),
    ("Assalam o Alaikum, kal match 4 baje hai, ground par milte hain.", "personal"),
    ("Bhai, meri bike ki chabi tumhare paas hai? Subah chahiye hogi.", "personal"),
    ("یار کل لائبریری چلتے ہیں، assignment مکمل کرنی ہے۔", "personal"),
    ("Salam, aaj shaam ko chai pe milte hain, purani jagah par.", "personal"),
    ("Mama ne kaha hai dawaai le aana, pharmacy se.", "personal"),
    ("Kal meri birthday hai, ghar par choti si dawat hai, zaroor aana.", "personal"),
    # 4. University notices
    ("IUB: Mid term exams start from 24-Nov-2026. Date sheet is available on the portal.", "university"),
    ("Islamia University: Your fee challan for this semester is due by 20-Nov-2026.", "university"),
    ("IUB: Classes will remain suspended on 23rd March due to Pakistan Day.", "university"),
    ("University: Your result has been announced. Check the student portal.", "university"),
    ("IUB Library: The book you borrowed is due in 3 days. Please return or renew.", "university"),
    # 5. Mobile package / network
    ("Jazz: Your monthly bundle of 10GB has been activated. Valid till 14-Dec-2026.", "telecom"),
    ("Telenor: Rs. 100 balance recharge successful. Your balance is Rs. 340.", "telecom"),
    ("Zong: Your weekly bundle expires tomorrow. Dial *6464# to subscribe again.", "telecom"),
    ("Jazz: Apka balance Rs. 45 hai. Recharge karne ke liye *123# milayein.", "telecom"),
    # 6. Utility bills
    ("LESCO: Your electricity bill of Rs. {amt} is due on 18-Nov-2026. Pay via JazzCash or bank.", "utility"),
    ("SNGPL: Your gas bill of Rs. {amt} is due on 22-Nov-2026.", "utility"),
    ("WASA: Your water bill of Rs. {amt} is due this month.", "utility"),
    # 7. Reminders / appointments
    ("Reminder: Your doctor appointment is tomorrow at 11 AM, City Hospital.", "reminder"),
    ("Your NADRA appointment is confirmed for 18-Nov-2026 at 10 AM. Bring your CNIC.", "reminder"),
    ("Reminder: Car service is due this week. Book a slot at the workshop.", "reminder"),
    # 8. Legit OTP (from a named service, no request to forward it)
    ("Your Daraz OTP is 482913. Do not share it with anyone.", "otp_legit"),
    ("Your WhatsApp code is 937-104. Never share this code.", "otp_legit"),
    ("Google verification code: 558201. Do not share this code with anyone.", "otp_legit"),
    ("Your JazzCash login OTP is 193847. Valid for 5 minutes. Do not share.", "otp_legit"),
]


def build(templates, label, count):
    rows, seen = [], set()
    i = 0
    while len(rows) < count:
        text, cat = templates[i % len(templates)]
        variant = i // len(templates)
        filled = text.format(amt=random.choice(AMOUNTS),
                             link=random.choice(SHORT_LINKS),
                             name=random.choice(NAMES))
        if variant == 1:
            filled = filled.replace("!", ".")
        elif variant == 2:
            filled = "URGENT: " + filled if label == "smishing" else filled
        elif variant == 3:
            filled = filled + " - Team"
        if filled in seen:
            i += 1
            continue
        seen.add(filled)
        lang = "urdu" if any("\u0600" <= ch <= "\u06ff" for ch in filled) else "roman_urdu"
        rows.append({"text": filled, "label": label, "category": cat,
                     "language": lang, "source": "SYNTHETIC_EXAMPLE"})
        i += 1
    return rows


def main():
    rows = build(SMISH_TEMPLATES, "smishing", 110)
    rows += build(LEGIT_TEMPLATES, "legit", 110)
    random.shuffle(rows)
    with open("dataset.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["text", "label", "category", "language", "source"])
        w.writeheader()
        w.writerows(rows)
    n_s = sum(1 for r in rows if r["label"] == "smishing")
    n_l = sum(1 for r in rows if r["label"] == "legit")
    print(f"Wrote dataset.csv: {len(rows)} rows ({n_s} smishing, {n_l} legit)")


if __name__ == "__main__":
    main()
