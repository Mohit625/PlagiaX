import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
STORAGE_DIR = BASE_DIR / "storage"
DATABASE_URL = os.environ.get("PLAGIAX_DATABASE_URL", f"sqlite:///{DATA_DIR / 'plagiax.db'}")

DATA_DIR.mkdir(exist_ok=True)
STORAGE_DIR.mkdir(exist_ok=True)

# Score fusion weights. fuse() renormalizes across whichever components
# actually produced a score, so it's safe for jplag/embedding/llm to be
# missing (tool not installed, model not loaded, judge not implemented).
# Recalibrated from benchmark/evaluate.py — see benchmark/calibration.json
# for the run that produced these (falls back to these manual defaults if
# that file doesn't exist).
FUSION_WEIGHTS = {
    "token": 0.20,
    "jplag": 0.20,
    "ast": 0.25,
    "embedding": 0.20,
    "llm": 0.15,
    "pdg": 0.10,
    "ai_rewrite": 0.15,
}


def _load_calibrated_weights() -> dict:
    import json
    calibration_path = BASE_DIR / "benchmark" / "calibration.json"
    if not calibration_path.exists():
        return FUSION_WEIGHTS
    try:
        data = json.loads(calibration_path.read_text())
        weights = data.get("weights")
        if weights and all(k in weights for k in ("token", "ast", "jplag", "embedding")):
            return {**FUSION_WEIGHTS, **weights}
    except (json.JSONDecodeError, OSError):
        pass
    return FUSION_WEIGHTS


FUSION_WEIGHTS = _load_calibrated_weights()

RISK_THRESHOLDS = {
    "high": 0.80,
    "suspicious": 0.50,
}

REWRITE_MAX_RETRIES = 5
REWRITE_ACCEPT_SCORE = 0.30

VALIDATION_TIMEOUT_SECONDS = 10
VALIDATION_MEMORY_LIMIT_MB = 256

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "qwen/qwen3-32b")
# Free/on-demand Groq tiers cap total tokens-per-minute (often 6000); qwen3's
# hidden reasoning tokens count against this same per-request budget. Keep
# enough headroom below that ceiling for the prompt itself.
GROQ_MAX_COMPLETION_TOKENS = int(os.environ.get("GROQ_MAX_COMPLETION_TOKENS", "4500"))

# Temperature schedule for successive LLM rewrite retries: low first (clean,
# instruction-following), rising afterwards to escape a local minimum if the
# first attempt doesn't get the plagiarism score below REWRITE_ACCEPT_SCORE.
LLM_BASE_TEMPERATURE = 0.3
LLM_TEMPERATURE_STEP = 0.15
LLM_MAX_TEMPERATURE = 0.9

# JPlag (https://github.com/jplag/JPlag) — vendored jar, not pip-installable.
# Override JPLAG_JAR_PATH if it lives somewhere else on your machine.
JPLAG_JAR_PATH = os.environ.get("JPLAG_JAR_PATH", str(BASE_DIR / "vendor" / "jplag" / "jplag.jar"))
JPLAG_TIMEOUT_SECONDS = int(os.environ.get("JPLAG_TIMEOUT_SECONDS", "60"))
JPLAG_LANGUAGE_MAP = {"python": "python3", "cpp": "cpp"}

# Embedding similarity (Engine 7). See embedding_detector.py module
# docstring for why this isn't microsoft/codebert-base despite that being
# the "preferred" choice on paper — raw CodeBERT embeddings turned out to be
# poorly calibrated for similarity (measured: unrelated code scored 0.97).
EMBEDDING_MODEL_NAME = os.environ.get("EMBEDDING_MODEL_NAME", "flax-sentence-embeddings/st-codesearch-distilroberta-base")
EMBEDDING_MAX_TOKENS = 512
EMBEDDING_CACHE_SIZE = 256
