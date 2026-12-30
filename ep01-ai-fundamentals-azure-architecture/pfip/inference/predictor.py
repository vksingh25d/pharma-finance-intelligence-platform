"""Inference: load trained models once and serve predictions."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd

from pfip.config import INTENT_MODEL_PATH, MODEL_METADATA_PATH, OVERRUN_MODEL_PATH
from pfip.inference.schemas import IntentPrediction, ProjectSnapshot, RiskPrediction


def risk_band(probability: float) -> str:
    if probability >= 0.6:
        return "HIGH"
    if probability >= 0.3:
        return "MEDIUM"
    return "LOW"


class OverrunRiskPredictor:
    def __init__(self, model_path: Path = OVERRUN_MODEL_PATH, metadata_path: Path = MODEL_METADATA_PATH):
        self._model = joblib.load(model_path)
        self._version = json.loads(metadata_path.read_text())["overrun_risk"]["version"]

    def predict_one(self, snapshot: ProjectSnapshot) -> RiskPrediction:
        frame = pd.DataFrame([snapshot.model_dump()])
        probability = float(self._model.predict_proba(frame)[0, 1])
        return RiskPrediction(overrun_probability=round(probability, 4),
                              risk_band=risk_band(probability), model_version=self._version)

    def predict_batch(self, frame: pd.DataFrame) -> pd.Series:
        return pd.Series(self._model.predict_proba(frame)[:, 1], index=frame.index, name="overrun_probability")


class IntentClassifier:
    def __init__(self, model_path: Path = INTENT_MODEL_PATH):
        self._model = joblib.load(model_path)

    def classify(self, question: str) -> IntentPrediction:
        probabilities = self._model.predict_proba([question])[0]
        best = int(probabilities.argmax())
        return IntentPrediction(intent=str(self._model.classes_[best]), confidence=round(float(probabilities[best]), 4))
