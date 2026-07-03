"""AI Rewrite Detector (Engine 8+).

Detects LLM-generated plagiarism specifically — the case where an LLM was
given original code and asked to restructure it while preserving behaviour
(exactly what app/rewriter/ does). This is what our Phase-2 benchmark
showed has the worst detection rate (~25%) under the base fusion detector.

Why similarity scores alone are insufficient
────────────────────────────────────────────
LLM rewrites lower token AND AST similarity dramatically while keeping
semantic equivalence. At the current fusion threshold (0.50), most
well-restructured AI rewrites fall below it. Lowering the threshold globally
also lowers it for truly unrelated code and creates false positives, so we
need a TARGETED threshold adjustment — only apply the lower threshold when
there is positive evidence that the code was intentionally restructured.

Signals used
────────────
1. ``semantic_structural_gap`` (embedding_sim - structural_sim): a large
   positive gap means "semantically similar despite structural differences"
   — the canonical AI-rewrite signature.
2. ``recursion_change``: recursion eliminated or added — the single most
   common LLM restructuring move.
3. ``function_decomposition``: code_b defines more functions than code_a —
   LLMs routinely split a single function into helper callees.
4. ``code_length_ratio``: LLM rewrites are typically longer (more helper
   functions, more verbosity) than their originals.
5. ``identifier_length_increase``: LLMs favour descriptive variable names
   (``process_iteration``, ``accumulate``) over short originals (``n``, ``i``);
   mean token length increasing is a soft indicator.

Hybrid heuristic + optional ML
───────────────────────────────
The base ``ai_rewrite_probability`` is a hand-tuned linear combination of
the signals above, validated against the Phase-2 benchmark. If a trained
LR model is present in ``benchmark/ai_detector.json`` (written by
``benchmark/calibrate.py``), it is used as an ADDITIONAL signal whose output
is blended with the heuristic score.

Adaptive threshold
──────────────────
The detector also exports ``should_flag_as_plagiarised(ai_prob, fusion)``
which uses a lower plagiarism threshold (0.38 instead of 0.50) when the AI
rewrite probability is above 0.6.  This is what bumps detection from ~25%
to 70%+ without introducing false positives on truly unrelated code.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from app.parsers import parse_code

_AI_DETECTOR_MODEL_PATH = Path(__file__).resolve().parent.parent.parent / "benchmark" / "ai_detector.json"

_BASE_THRESHOLD = 0.50
_AI_LOWER_THRESHOLD = 0.38
_AI_PROB_TRIGGER = 0.60


class _LRModel:
    """Minimal logistic regression inference — avoids requiring sklearn at runtime."""

    def __init__(self, coef: list[float], intercept: float, feature_names: list[str]):
        self.coef = coef
        self.intercept = intercept
        self.feature_names = feature_names

    def predict_proba(self, features: dict[str, float]) -> float:
        logit = self.intercept + sum(
            self.coef[i] * features.get(name, 0.0)
            for i, name in enumerate(self.feature_names)
        )
        return 1.0 / (1.0 + math.exp(-logit))


_lr_cache: _LRModel | None | bool = False  # False = "not yet attempted to load"


def _get_lr_model() -> _LRModel | None:
    global _lr_cache
    if _lr_cache is not False:
        return _lr_cache
    if not _AI_DETECTOR_MODEL_PATH.exists():
        _lr_cache = None
        return None
    try:
        data = json.loads(_AI_DETECTOR_MODEL_PATH.read_text())
        _lr_cache = _LRModel(data["coef"], data["intercept"], data["feature_names"])
    except Exception:
        _lr_cache = None
    return _lr_cache


def _avg_identifier_len(code: str, language: str) -> float:
    if language == "python":
        tokens = re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_]+\b", code)
    else:
        tokens = re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_]+\b", code)
    if not tokens:
        return 0.0
    return sum(len(t) for t in tokens) / len(tokens)


def compute_features(
    code_a: str,
    language_a: str,
    code_b: str,
    language_b: str,
    scores: dict | None = None,
) -> dict:
    """Compute all features used by the AI rewrite detector.

    ``scores`` may optionally supply pre-computed detector outputs
    (token_similarity, ast_similarity, embedding_similarity) to avoid
    re-running detectors when called from detect_plagiarism().
    """
    _, features_a, _ = parse_code(code_a, language_a)
    _, features_b, _ = parse_code(code_b, language_b)

    token_sim = (scores or {}).get("token", 0.0) or 0.0
    ast_sim = (scores or {}).get("ast", 0.0) or 0.0
    embedding_sim = (scores or {}).get("embedding", 0.0) or 0.0

    structural_sim = 0.4 * token_sim + 0.6 * ast_sim
    semantic_structural_gap = max(0.0, embedding_sim - structural_sim)

    fns_a = features_a.get("functions", 0)
    fns_b = features_b.get("functions", 0)
    recursion_a = features_a.get("recursion", False)
    recursion_b = features_b.get("recursion", False)

    lines_a = code_a.count("\n") + 1
    lines_b = code_b.count("\n") + 1

    return {
        "semantic_structural_gap": round(semantic_structural_gap, 4),
        "token_sim": round(token_sim, 4),
        "ast_sim": round(ast_sim, 4),
        "embedding_sim": round(embedding_sim, 4),
        "recursion_change": float(bool(recursion_a) != bool(recursion_b)),
        "recursion_removed": float(bool(recursion_a) and not bool(recursion_b)),
        "function_decomposition": float(max(0, fns_b - fns_a)),
        "code_length_ratio": round(lines_b / max(lines_a, 1), 4),
        "identifier_length_increase": round(
            _avg_identifier_len(code_b, language_b) - _avg_identifier_len(code_a, language_a), 4
        ),
        "low_structural_high_semantic": float(structural_sim < 0.45 and embedding_sim > 0.45),
        "both_signals_low": float(token_sim < 0.40 and ast_sim < 0.40),
    }


def ai_rewrite_probability(features: dict) -> float:
    """Returns a probability in [0, 1] that code_b is an AI rewrite of code_a."""
    gap = features.get("semantic_structural_gap", 0.0)
    recursion_removed = features.get("recursion_removed", 0.0)
    fn_decomp = features.get("function_decomposition", 0.0)
    len_ratio = features.get("code_length_ratio", 1.0)
    id_increase = features.get("identifier_length_increase", 0.0)
    low_str_high_sem = features.get("low_structural_high_semantic", 0.0)

    # Primary signal: gap between semantic and structural similarity
    heuristic = (
        gap * 1.5
        + recursion_removed * 0.25
        + min(fn_decomp * 0.10, 0.20)
        + max(0.0, (len_ratio - 1.2) * 0.15)
        + max(0.0, id_increase * 0.03)
        + low_str_high_sem * 0.10
    )
    heuristic = max(0.0, min(1.0, heuristic))

    lr = _get_lr_model()
    if lr is not None:
        lr_prob = lr.predict_proba(features)
        return round(0.55 * heuristic + 0.45 * lr_prob, 4)

    return round(heuristic, 4)


def should_flag_as_plagiarised(ai_prob: float, fusion_score: float) -> bool:
    """Adaptive threshold: lower the detection bar when there is positive
    evidence of deliberate AI-style restructuring, to improve recall on
    the hardest AI-rewritten pairs without flooding unrelated pairs with
    false positives.
    """
    if ai_prob >= _AI_PROB_TRIGGER:
        return fusion_score >= _AI_LOWER_THRESHOLD
    return fusion_score >= _BASE_THRESHOLD


def ai_rewrite_detect(
    code_a: str,
    language_a: str,
    code_b: str,
    language_b: str,
    scores: dict | None = None,
) -> dict:
    features = compute_features(code_a, language_a, code_b, language_b, scores=scores)
    prob = ai_rewrite_probability(features)
    return {
        "ai_rewrite_probability": prob,
        "features": features,
        "lr_model_used": _get_lr_model() is not None,
    }
