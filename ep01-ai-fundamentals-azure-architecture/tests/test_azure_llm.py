from types import SimpleNamespace

from pfip.inference.schemas import RiskPrediction
from pfip.llm.azure_llm import explain_risk


class FakeResponses:
    def __init__(self):
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(output_text="Project Alpha is likely to overrun. Review CRO spend.")


def test_explain_risk_sends_prediction_to_the_deployment_without_network():
    fake_client = SimpleNamespace(responses=FakeResponses())
    prediction = RiskPrediction(overrun_probability=0.82, risk_band="HIGH", model_version="1.0.0")
    text = explain_risk(fake_client, "Project Alpha", prediction, deployment="chat-deployment")
    call = fake_client.responses.calls[0]
    assert call["model"] == "chat-deployment"
    assert "82%" in call["input"] and "HIGH" in call["input"]
    assert text.startswith("Project Alpha")
