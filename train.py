#!/usr/bin/env python3
"""Train the smishing classifier on dataset.csv and save model.pkl.

Model: TF-IDF (word 1-2 grams) + Logistic Regression.
Prints accuracy / precision / recall / F1 on a held-out 20% test split
(stratified), plus a confusion matrix. Saves model.pkl and metrics.json.

Usage:  python3 train.py
"""
import csv
import json
import os
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score,
                             recall_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data(path):
    texts, labels = [], []
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            texts.append(row["text"])
            labels.append(row["label"])
    return texts, labels


def main():
    texts, labels = load_data(os.path.join(HERE, "dataset.csv"))
    print(f"Loaded {len(texts)} examples "
          f"({labels.count('smishing')} smishing, {labels.count('legit')} legit)")

    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.20, random_state=42, stratify=labels)

    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1,
                                  sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000, C=1.0)),
    ])
    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    acc = accuracy_score(y_test, pred)
    prec = precision_score(y_test, pred, pos_label="smishing", zero_division=0)
    rec = recall_score(y_test, pred, pos_label="smishing", zero_division=0)
    f1 = f1_score(y_test, pred, pos_label="smishing", zero_division=0)
    cm = confusion_matrix(y_test, pred, labels=["legit", "smishing"])

    print(f"\nTest set: {len(y_test)} messages")
    print(f"Accuracy : {acc:.3f}")
    print(f"Precision (smishing): {prec:.3f}")
    print(f"Recall    (smishing): {rec:.3f}")
    print(f"F1 score  (smishing): {f1:.3f}")
    print("Confusion matrix  rows=true [legit, smishing], cols=predicted:")
    print(cm)
    print("\n" + classification_report(y_test, pred, digits=3))

    with open(os.path.join(HERE, "model.pkl"), "wb") as f:
        pickle.dump(model, f)
    metrics = {"accuracy": round(acc, 3), "precision": round(prec, 3),
               "recall": round(rec, 3), "f1": round(f1, 3),
               "test_size": len(y_test),
               "confusion_matrix": cm.tolist()}
    with open(os.path.join(HERE, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print("Saved model.pkl and metrics.json")


if __name__ == "__main__":
    main()
