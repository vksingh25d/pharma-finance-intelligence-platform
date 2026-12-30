"""Evaluate RAG answers with Azure AI Foundry evaluators (azure-ai-evaluation SDK).

Usage:  python azure/foundry_eval.py --pipeline agentic
Needs:  AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_CHAT_DEPLOYMENT (judge model); optional AZURE_AI_PROJECT to log the run
        to your Azure AI Foundry project so results appear in the Foundry Evaluation tab.
"""
import argparse
import json
import os

from azure.ai.evaluation import (AzureOpenAIModelConfiguration, F1ScoreEvaluator, GroundednessEvaluator,
                                 RelevanceEvaluator, RetrievalEvaluator, evaluate)

from pharmafin_rag.config import get_settings
from pharmafin_rag.data import GOLDEN_SET
from pharmafin_rag.pipelines import build_pipeline
from pharmafin_rag.providers import build_providers

parser = argparse.ArgumentParser()
parser.add_argument("--pipeline", default="advanced")
args = parser.parse_args()

settings = get_settings()
pipeline = build_pipeline(args.pipeline, *build_providers(settings))
with open("eval_data.jsonl", "w") as f:
    for item in GOLDEN_SET:
        res = pipeline.ask(item["question"])
        f.write(json.dumps({"query": item["question"], "response": res.answer, "ground_truth": item["reference"],
                            "context": "\n".join(f"[{c['id']}] {c['text']}" for c in res.contexts)}) + "\n")

judge = AzureOpenAIModelConfiguration(azure_endpoint=settings.azure_openai_endpoint,
                                      azure_deployment=settings.chat_deployment,
                                      api_version=settings.azure_openai_api_version)
kwargs = {"azure_ai_project": os.environ["AZURE_AI_PROJECT"]} if os.getenv("AZURE_AI_PROJECT") else {}
result = evaluate(
    data="eval_data.jsonl",
    evaluators={"groundedness": GroundednessEvaluator(judge), "relevance": RelevanceEvaluator(judge),
                "retrieval": RetrievalEvaluator(judge), "f1": F1ScoreEvaluator()},
    evaluation_name=f"pharmafin-{args.pipeline}-rag",
    output_path=f"foundry_eval_{args.pipeline}.json",
    **kwargs,
)
print(json.dumps(result["metrics"], indent=2))
