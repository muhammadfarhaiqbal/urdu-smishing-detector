#!/usr/bin/env python3
"""Unit tests for the Urdu Smishing Detector.

Run from the project folder:
    python3 -m unittest discover -s tests -v

The 20 test messages below are FRESH examples — they are NOT in dataset.csv —
so they also check that the model generalises instead of memorising.
"""
import csv
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import detector  # noqa: E402

# If no trained model exists yet, train one first so the ML layer is tested too.
if not os.path.exists(detector.MODEL_PATH):
    import train  # noqa: E402
    train.main()

SMISHING = [
    "Mubarak ho! Aap 100000 rupay ka inaam jeet gaye, claim karne ke liye bit.ly/prize99 par click karein",
    "JazzCash: Apke account mein 25000 receive hue hain, confirm karne ke liye apna MPIN bataein",
    "HBL Alert: Apka account 24 ghante mein block ho jayega, unblock ke liye apna OTP share karein",
    "PTA: Apki SIM block hone wali hai, CNIC verify karne ke liye link par click karein bit.ly/sim12",
    "FBR: Apke naam par 50000 ka tax baaqi hai, foran payment karein warna jurmana hoga",
    "Job Offer: Dubai mein job, visa ke liye 25000 fees jama karwayein, details ke liye WhatsApp karein",
    "Apka OTP 482913 hai, verification ke liye ye code hamare agent ko bataein",
    "BISP: Apko 25000 ki qist mil gayi hai, hasil karne ke liye apna CNIC aur OTP bhejein",
    "Invest 10000 aur 7 din mein double payein, guaranteed profit, join karein tinyurl.com/double7",
    "TCS: Apka parcel ruk gaya hai, delivery ke liye 5000 customs fees pay karein bit.ly/tcs44",
]

LEGIT = [
    "HBL: Rs. 5000 debited from your account ending 4821. Avl Bal Rs. 125,400.",
    "TCS: Your parcel #PK12345678 is out for delivery today.",
    "Salam Ahmed, kal university mein class 9 baje hai, notes le kar aana.",
    "IUB: Mid term exams start from 24-Nov-2026. Date sheet is available on the portal.",
    "Jazz: Your monthly bundle of 10GB has been activated. Valid till 14-Dec-2026.",
    "LESCO: Your electricity bill of Rs. 5000 is due on 18-Nov-2026. Pay via JazzCash or bank.",
    "Your Daraz OTP is 482913. Do not share it with anyone.",
    "Ammi ne kaha hai ghar aate hue sabzi le aana.",
    "Reminder: Your doctor appointment is tomorrow at 11 AM, City Hospital.",
    "Zong: Your weekly bundle expires tomorrow. Dial *6464# to subscribe again.",
]


class TestDetector(unittest.TestCase):
    def test_smishing_flagged(self):
        for msg in SMISHING:
            with self.subTest(msg=msg[:50]):
                self.assertEqual(detector.analyze(msg)["verdict"], "SUSPICIOUS")

    def test_legit_safe(self):
        for msg in LEGIT:
            with self.subTest(msg=msg[:50]):
                self.assertEqual(detector.analyze(msg)["verdict"], "SAFE")

    def test_dataset_size_and_balance(self):
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "dataset.csv")
        with open(path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertGreaterEqual(len(rows), 200)
        labels = [r["label"] for r in rows]
        self.assertGreaterEqual(labels.count("smishing"), 100)
        self.assertGreaterEqual(labels.count("legit"), 100)

    def test_rule_score_explains(self):
        r = detector.analyze(SMISHING[0])
        self.assertGreater(r["rule_score"], 0)
        self.assertTrue(r["reasons"])

    def test_empty_input_is_safe(self):
        self.assertEqual(detector.analyze("")["verdict"], "SAFE")


if __name__ == "__main__":
    unittest.main()
