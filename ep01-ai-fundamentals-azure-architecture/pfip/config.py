"""Central configuration. Paths and settings come from environment variables with safe defaults."""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("PFIP_DATA_DIR", PROJECT_ROOT / "data"))
MODEL_DIR = Path(os.getenv("PFIP_MODEL_DIR", PROJECT_ROOT / "models"))
REPORT_DIR = Path(os.getenv("PFIP_REPORT_DIR", PROJECT_ROOT / "reports"))
RANDOM_SEED = int(os.getenv("PFIP_RANDOM_SEED", "42"))

OVERRUN_MODEL_PATH = MODEL_DIR / "overrun_risk_model.joblib"
INTENT_MODEL_PATH = MODEL_DIR / "intent_model.joblib"
MODEL_METADATA_PATH = MODEL_DIR / "metadata.json"
