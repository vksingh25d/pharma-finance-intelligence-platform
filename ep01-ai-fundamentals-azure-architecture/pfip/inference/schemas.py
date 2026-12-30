"""Request and response contracts for inference. Validation happens before the model is called."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Phase = Literal["Discovery", "Preclinical", "Phase I", "Phase II", "Phase III"]
TherapeuticArea = Literal["Oncology", "Immunology", "Neuroscience", "Vaccines", "Respiratory"]


class ProjectSnapshot(BaseModel):
    phase: Phase
    therapeutic_area: TherapeuticArea
    budget_musd: float = Field(gt=0, le=1000, description="Approved budget in millions of USD")
    months_elapsed_pct: float = Field(ge=0, le=1, description="Share of the planned timeline elapsed")
    spend_to_date_pct: float = Field(ge=0, le=3, description="Actual spend divided by approved budget")
    burn_rate_ratio: float = Field(gt=0, le=5, description="Actual burn rate divided by planned burn rate")
    change_orders: int = Field(ge=0, le=100)
    cro_spend_share: float = Field(ge=0, le=1, description="Share of spend with contract research orgs")
    enrollment_delay_weeks: float = Field(ge=0, le=520)


class RiskPrediction(BaseModel):
    overrun_probability: float
    risk_band: Literal["LOW", "MEDIUM", "HIGH"]
    model_version: str


class IntentRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class IntentPrediction(BaseModel):
    intent: str
    confidence: float
