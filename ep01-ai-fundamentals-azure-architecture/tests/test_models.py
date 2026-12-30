import pytest

from pfip.inference.predictor import IntentClassifier, OverrunRiskPredictor, risk_band
from pfip.inference.schemas import ProjectSnapshot

HEALTHY = dict(phase="Preclinical", therapeutic_area="Immunology", budget_musd=9.0, months_elapsed_pct=0.5,
               spend_to_date_pct=0.42, burn_rate_ratio=0.84, change_orders=0, cro_spend_share=0.2,
               enrollment_delay_weeks=0)
STRESSED = dict(phase="Phase III", therapeutic_area="Oncology", budget_musd=180.0, months_elapsed_pct=0.5,
                spend_to_date_pct=0.75, burn_rate_ratio=1.5, change_orders=5, cro_spend_share=0.7,
                enrollment_delay_weeks=16)


@pytest.mark.parametrize("probability, band", [(0.1, "LOW"), (0.45, "MEDIUM"), (0.8, "HIGH")])
def test_risk_band_thresholds(probability, band):
    assert risk_band(probability) == band


def test_stressed_project_scores_higher_than_healthy_project():
    predictor = OverrunRiskPredictor()
    healthy = predictor.predict_one(ProjectSnapshot(**HEALTHY))
    stressed = predictor.predict_one(ProjectSnapshot(**STRESSED))
    assert stressed.overrun_probability > healthy.overrun_probability
    assert stressed.risk_band == "HIGH"


def test_intent_classifier_routes_finance_question():
    assert IntentClassifier().classify("What is the budget variance for Project Alpha?").intent == "finance"
