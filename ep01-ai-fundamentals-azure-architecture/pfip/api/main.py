"""FastAPI inference service. Models are loaded once at startup, not on every request."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from pfip import __version__
from pfip.inference.predictor import IntentClassifier, OverrunRiskPredictor
from pfip.inference.schemas import IntentPrediction, IntentRequest, ProjectSnapshot, RiskPrediction

models: dict[str, object] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    models["overrun"] = OverrunRiskPredictor()
    models["intent"] = IntentClassifier()
    yield
    models.clear()


app = FastAPI(title="Pharma R&D and Finance Intelligence Platform", version=__version__, lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.post("/v1/predict/overrun-risk", response_model=RiskPrediction)
def predict_overrun_risk(snapshot: ProjectSnapshot) -> RiskPrediction:
    return models["overrun"].predict_one(snapshot)


@app.post("/v1/classify/intent", response_model=IntentPrediction)
def classify_intent(request: IntentRequest) -> IntentPrediction:
    return models["intent"].classify(request.question)
