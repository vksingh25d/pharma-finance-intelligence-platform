"""Generative AI on Azure: explain a predicted risk in plain English.

Uses the Azure OpenAI v1 API (OpenAI client + /openai/v1/ base URL) with Microsoft Entra ID
authentication, so no API key is stored in code. Requires your own Foundry / Azure OpenAI
resource and model deployment; see .env.example.
"""

from __future__ import annotations

import os

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

from pfip.inference.schemas import RiskPrediction

INSTRUCTIONS = (
    "You are a finance analyst assistant for a pharmaceutical R&D organisation. "
    "Explain model outputs in two short sentences for a business audience. "
    "Do not invent numbers that are not in the input."
)


def build_client() -> OpenAI:
    endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
    token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
    return OpenAI(base_url=f"{endpoint}/openai/v1/", api_key=token_provider)


def build_prompt(project_name: str, prediction: RiskPrediction) -> str:
    return (f"Project: {project_name}\n"
            f"Predicted probability of finishing >10% over budget: {prediction.overrun_probability:.0%}\n"
            f"Risk band: {prediction.risk_band}\n"
            "Explain what this means and suggest one next step.")


def explain_risk(client: OpenAI, project_name: str, prediction: RiskPrediction,
                 deployment: str | None = None) -> str:
    response = client.responses.create(
        model=deployment or os.environ["AZURE_OPENAI_DEPLOYMENT"],
        instructions=INSTRUCTIONS,
        input=build_prompt(project_name, prediction),
    )
    return response.output_text
