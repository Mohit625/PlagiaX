"""Score Fusion Engine — combines available detector scores into one verdict.

jplag / embedding / llm aren't wired up in this MVP (no Java, no embedding
model, no LLM key configured) but the formula already supports them: pass
whatever's available and the weights of the missing ones are redistributed
proportionally across the present scores.
"""
from __future__ import annotations

from app.config import FUSION_WEIGHTS, RISK_THRESHOLDS


def risk_level(score: float) -> str:
    if score > RISK_THRESHOLDS["high"]:
        return "high plagiarism"
    if score > RISK_THRESHOLDS["suspicious"]:
        return "suspicious"
    return "safe"


def fuse(
    token: float | None = None,
    jplag: float | None = None,
    ast: float | None = None,
    embedding: float | None = None,
    llm: float | None = None,
    pdg: float | None = None,
    ai_rewrite: float | None = None,
) -> dict:
    components = {
        "token": token, "jplag": jplag, "ast": ast,
        "embedding": embedding, "llm": llm, "pdg": pdg, "ai_rewrite": ai_rewrite,
    }
    present = {k: v for k, v in components.items() if v is not None}
    if not present:
        raise ValueError("fuse() requires at least one non-None score")

    weight_sum = sum(FUSION_WEIGHTS[k] for k in present)
    final_score = sum(FUSION_WEIGHTS[k] * v for k, v in present.items()) / weight_sum

    return {
        "final_score": round(final_score, 4),
        "risk": risk_level(final_score),
        "components_used": list(present.keys()),
        "components": {k: round(v, 4) for k, v in present.items()},
    }
