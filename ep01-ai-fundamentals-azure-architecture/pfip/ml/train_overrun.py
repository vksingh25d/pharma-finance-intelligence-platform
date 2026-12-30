"""Train the budget-overrun risk classifier (supervised learning, binary classification)."""

from __future__ import annotations

import json
from datetime import datetime, timezone

import joblib
import matplotlib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, classification_report, confusion_matrix,
                             f1_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from pfip.config import DATA_DIR, MODEL_DIR, MODEL_METADATA_PATH, OVERRUN_MODEL_PATH, RANDOM_SEED, REPORT_DIR

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CATEGORICAL_FEATURES = ["phase", "therapeutic_area"]
NUMERIC_FEATURES = ["budget_musd", "months_elapsed_pct", "spend_to_date_pct", "burn_rate_ratio",
                    "change_orders", "cro_spend_share", "enrollment_delay_weeks"]
TARGET = "overrun"


def build_pipeline(estimator) -> Pipeline:
    preprocess = ColumnTransformer([
        ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ("numeric", StandardScaler(), NUMERIC_FEATURES),
    ])
    return Pipeline([("preprocess", preprocess), ("model", estimator)])


def split(frame: pd.DataFrame):
    features, labels = frame[CATEGORICAL_FEATURES + NUMERIC_FEATURES], frame[TARGET]
    x_train, x_temp, y_train, y_temp = train_test_split(
        features, labels, test_size=0.30, stratify=labels, random_state=RANDOM_SEED)
    x_val, x_test, y_val, y_test = train_test_split(
        x_temp, y_temp, test_size=0.50, stratify=y_temp, random_state=RANDOM_SEED)
    return x_train, x_val, x_test, y_train, y_val, y_test


def main() -> None:
    history = pd.read_csv(DATA_DIR / "overrun_history.csv")
    x_train, x_val, x_test, y_train, y_val, y_test = split(history)
    print(f"train={len(x_train)}  validation={len(x_val)}  test={len(x_test)}")

    candidates = {
        "logistic_regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "random_forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=5,
                                                class_weight="balanced", random_state=RANDOM_SEED),
    }
    scores = {}
    for name, estimator in candidates.items():
        pipeline = build_pipeline(estimator).fit(x_train, y_train)
        scores[name] = roc_auc_score(y_val, pipeline.predict_proba(x_val)[:, 1])
        print(f"validation ROC-AUC  {name:<20} {scores[name]:.3f}")

    best_name = max(scores, key=scores.get)
    best = build_pipeline(candidates[best_name]).fit(pd.concat([x_train, x_val]), pd.concat([y_train, y_val]))
    test_proba = best.predict_proba(x_test)[:, 1]
    test_pred = (test_proba >= 0.5).astype(int)
    test_auc = roc_auc_score(y_test, test_proba)
    test_f1 = f1_score(y_test, test_pred)
    print(f"\nselected model: {best_name}")
    print(f"test ROC-AUC={test_auc:.3f}  test F1={test_f1:.3f}\n")
    print(classification_report(y_test, test_pred, target_names=["on_budget", "overrun"], digits=3))

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(best, OVERRUN_MODEL_PATH)
    metadata = json.loads(MODEL_METADATA_PATH.read_text()) if MODEL_METADATA_PATH.exists() else {}
    metadata["overrun_risk"] = {
        "version": "1.0.0", "algorithm": best_name,
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "features": CATEGORICAL_FEATURES + NUMERIC_FEATURES,
        "test_roc_auc": round(test_auc, 3), "test_f1": round(test_f1, 3),
    }
    MODEL_METADATA_PATH.write_text(json.dumps(metadata, indent=2))

    display = ConfusionMatrixDisplay(confusion_matrix(y_test, test_pred), display_labels=["on budget", "overrun"])
    display.plot(cmap="Blues", colorbar=False)
    plt.title("Budget overrun classifier - test set")
    plt.tight_layout()
    plt.savefig(REPORT_DIR / "ep01_confusion_matrix.png", dpi=160)
    print(f"saved model -> {OVERRUN_MODEL_PATH.relative_to(MODEL_DIR.parent)}")


if __name__ == "__main__":
    main()
