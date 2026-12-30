from fastapi.testclient import TestClient

from pfip.api.main import app
from tests.test_models import STRESSED


def test_health_and_predictions():
    with TestClient(app) as client:
        assert client.get("/health").json()["status"] == "ok"
        risk = client.post("/v1/predict/overrun-risk", json=STRESSED).json()
        assert 0.0 <= risk["overrun_probability"] <= 1.0
        intent = client.post("/v1/classify/intent", json={"question": "Show vendor invoices for Project Beta"})
        assert intent.json()["intent"] == "finance"


def test_invalid_input_is_rejected_before_the_model_runs():
    with TestClient(app) as client:
        response = client.post("/v1/predict/overrun-risk", json={**STRESSED, "cro_spend_share": 1.7})
        assert response.status_code == 422
