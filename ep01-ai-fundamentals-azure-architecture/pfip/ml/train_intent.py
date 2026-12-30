"""Train the question-intent classifier (text classification) that routes user requests."""

from __future__ import annotations

import json

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import Pipeline

from pfip.config import DATA_DIR, INTENT_MODEL_PATH, MODEL_DIR, MODEL_METADATA_PATH, RANDOM_SEED

SAMPLE_QUESTIONS = [
    "What is the budget variance for Project Alpha?",
    "Summarize the research findings of Project Alpha",
    "How many patients are enrolled in the Phase II oncology study?",
    "Which regulatory guidelines apply to vaccine trials?",
    "Generate a monthly financial report for March",
]


def build_pipeline() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2)),
        ("model", LogisticRegression(max_iter=2000, alpha=0.2)),
    ])


def main() -> None:
    questions = pd.read_csv(DATA_DIR / "intent_questions.csv")
    # 1) Random split: test questions share sentence templates with training questions.
    train, test = train_test_split(questions, test_size=0.25, stratify=questions["intent"],
                                   random_state=RANDOM_SEED)
    random_accuracy = accuracy_score(test["intent"], build_pipeline().fit(train["question"], train["intent"])
                                     .predict(test["question"]))
    # 2) Group split: test questions use templates the model has never seen (an honest estimate).
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=RANDOM_SEED)
    train_idx, test_idx = next(splitter.split(questions, groups=questions["template_id"]))
    train, test = questions.iloc[train_idx], questions.iloc[test_idx]
    predicted = build_pipeline().fit(train["question"], train["intent"]).predict(test["question"])
    accuracy = accuracy_score(test["intent"], predicted)
    macro_f1 = f1_score(test["intent"], predicted, average="macro")
    print(f"random split      accuracy={random_accuracy:.3f}  (patterns already seen)")
    print(f"unseen templates  accuracy={accuracy:.3f}  macro F1={macro_f1:.3f}\n")

    final = build_pipeline().fit(questions["question"], questions["intent"])
    for question, probabilities in zip(SAMPLE_QUESTIONS, final.predict_proba(SAMPLE_QUESTIONS)):
        best = probabilities.argmax()
        print(f"{final.classes_[best]:<12} {probabilities[best]:.2f}  {question}")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(final, INTENT_MODEL_PATH)
    metadata = json.loads(MODEL_METADATA_PATH.read_text()) if MODEL_METADATA_PATH.exists() else {}
    metadata["intent"] = {"version": "1.0.0", "algorithm": "tfidf_logistic_regression",
                          "labels": list(final.classes_), "random_split_accuracy": round(random_accuracy, 3),
                          "unseen_template_accuracy": round(accuracy, 3),
                          "unseen_template_macro_f1": round(macro_f1, 3)}
    MODEL_METADATA_PATH.write_text(json.dumps(metadata, indent=2))
    print(f"\nsaved model -> {INTENT_MODEL_PATH.relative_to(MODEL_DIR.parent)}")


if __name__ == "__main__":
    main()
