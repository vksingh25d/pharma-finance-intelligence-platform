# Contoso Pharma R&D and Finance Intelligence Platform

Companion code for the YouTube series **Enterprise GenAI & Agentic AI on Azure**. One synthetic enterprise
application grows episode by episode: classic ML, embeddings, RAG, and multi-agent orchestration on Microsoft Azure.

> All data is synthetic (fictional company "Contoso Pharma"). No real company, patient or financial data.

## Episode 1 - From Business Problem to AI Architecture

| Area | What is in the repo |
| --- | --- |
| Business case | R&D + finance questions, orchestrator with specialised agents (`video/ep01`, diagrams) |
| Synthetic data | `pfip/data/synthetic.py` - 16 projects, 3,000 labelled project snapshots, 975 labelled questions |
| Classification | `pfip/ml/train_overrun.py` (binary, budget-overrun risk), `pfip/ml/train_intent.py` (multi-class routing) |
| Inference | `pfip/inference/predictor.py`, `schemas.py`, `benchmark.py` (online vs batch latency) |
| API | `pfip/api/main.py` - FastAPI service with versioned endpoints |
| Generative AI | `pfip/llm/azure_llm.py` - Azure OpenAI v1 API, Microsoft Entra ID auth, Responses API |
| Tests | `tests/` - 12 tests, no cloud access needed |
| Video | `video/engine` (renderer) + `video/ep01/script.py` (scenes, narration, diagrams, thumbnail) |
| Diagrams | `docs/diagrams/*.drawio` (editable, Azure icons) and `*.png` |

### Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pfip.data.synthetic        # writes data/*.csv
python -m pfip.ml.train_overrun      # trains + evaluates, writes models/ and reports/
python -m pfip.ml.train_intent
python -m pfip.inference.benchmark   # online vs batch latency
pytest
uvicorn pfip.api.main:app --port 8000
curl -s -X POST localhost:8000/v1/predict/overrun-risk -H "Content-Type: application/json" -d @scripts/alpha.json
```

### Results (seed 42)

| Model | Metric | Value |
| --- | --- | --- |
| Overrun risk (logistic regression, selected on validation) | Test ROC-AUC / F1 / overrun recall | 0.784 / 0.620 / 0.737 |
| Intent routing (TF-IDF + logistic regression) | Accuracy, random split vs unseen templates | 1.000 vs 0.480 |
| Online inference (1,000 single-row requests) | p50 / p99 latency | ~2.5 ms / ~3.0 ms |

The intent result is intentional teaching material: a random split leaks sentence templates; holding out whole
templates gives an honest estimate and motivates embeddings (Episode 2).

### Azure OpenAI (optional)

`pfip/llm/azure_llm.py` needs your own Microsoft Foundry / Azure OpenAI resource and a chat model deployment.
Copy `.env.example`, set `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_DEPLOYMENT`, sign in with `az login`, and grant
your identity the *Cognitive Services OpenAI User* role on the resource. No API keys are used.

### Render the video

Requires ffmpeg, Chrome/Chromium for Playwright, and network access for the `edge-tts` neural voice.

```bash
pip install edge-tts playwright pygments pillow
CHROME_PATH=/path/to/chrome python -m video.engine.build ep01 --out build   # MP4, SRT, chapters, thumbnail, diagrams
python -m video.engine.build ep01 --assets-only                              # diagrams (.png + .drawio) and thumbnail only
```

Put the presenter photo (round PNG, any size) at `video/assets/avatar_round.png` first; it is not committed.
Diagrams are generated from one spec into animated HTML (video), PNG, and editable draw.io files with Azure icons.
Azure icons: Microsoft Azure public service icons, used for architecture diagrams per Microsoft's icon terms.
