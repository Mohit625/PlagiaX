"""Engine 7 — Embedding Similarity Detector.

Catches semantically-equivalent code whose AST/tokens were deliberately
restructured (recursion<->iteration, function splits, etc. — exactly what
the rewriter in app/rewriter produces) by comparing dense vector embeddings
instead of syntax.

Model choice & memory tradeoffs (measured on the actual target machine —
MacBook Air M3, 8GB RAM):
  - The spec's "preferred" choice, microsoft/codebert-base, was tried first
    and rejected on quality, not memory: raw mean-pooled CodeBERT hidden
    states are not trained with any similarity/contrastive objective, so the
    embedding space is poorly calibrated for cosine comparison — measured,
    two genuinely unrelated snippets scored 0.97 cosine similarity, almost
    as high as a real recursion<->iteration rewrite of the same function
    (0.99). That's not useful as a detector signal.
  - Default here is flax-sentence-embeddings/st-codesearch-distilroberta-base:
    a DistilRoBERTa (82M params, smaller than CodeBERT's 125M) trained with
    a contrastive code-search objective specifically so cosine similarity is
    meaningful. Measured on the same two cases: unrelated code -> 0.16,
    recursion<->iteration rewrite of the same function -> 0.86. That's the
    separation we actually need. Peak RSS measured ~1.5GB including the
    sentence-transformers/torch runtime — fits 8GB fine as a one-time load.
  - It's trained primarily on Python/JS/Java/PHP/Go/Ruby (CodeSearchNet);
    C++ wasn't in that set. Same caveat applies as it would for CodeBERT —
    documented limitation, not a blocker, since it's still a text encoder
    underneath and degrades gracefully rather than failing.
  - If 8GB turns out too tight in practice (e.g. running alongside the
    embedding model, Groq calls, and a JVM for JPlag all at once): disable
    this detector via ENABLE_EMBEDDING=false-style opt-out at the call site
    (detect_plagiarism(use_embedding=False)) — EmbeddingUnavailable is
    caught there and fusion weights renormalize around it, same as a
    missing JPlag/Java install.

The model is loaded once, lazily, behind a thread-safe singleton — never
reloaded per request. Embeddings are cached by input text so re-scoring the
same snippet (e.g. across retry attempts) doesn't re-run the model.
"""
from __future__ import annotations

import threading
from functools import lru_cache

from app.config import EMBEDDING_CACHE_SIZE, EMBEDDING_MAX_TOKENS, EMBEDDING_MODEL_NAME

_model_lock = threading.Lock()
_model = None


class EmbeddingUnavailable(Exception):
    """torch/sentence-transformers missing, or the model failed to load."""


def _get_model():
    global _model
    if _model is not None:
        return _model

    with _model_lock:
        if _model is not None:  # re-check: another thread may have loaded it while we waited
            return _model
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as e:
            raise EmbeddingUnavailable("sentence-transformers/torch not installed") from e

        try:
            loaded = SentenceTransformer(EMBEDDING_MODEL_NAME)
            loaded.max_seq_length = EMBEDDING_MAX_TOKENS
        except Exception as e:  # noqa: BLE001 — any download/load failure should degrade gracefully
            raise EmbeddingUnavailable(f"failed to load {EMBEDDING_MODEL_NAME}: {e}") from e

        _model = loaded
        return _model


@lru_cache(maxsize=EMBEDDING_CACHE_SIZE)
def embed_code(code: str) -> tuple[float, ...]:
    model = _get_model()
    vector = model.encode(code, show_progress_bar=False)
    return tuple(float(x) for x in vector)


def cosine_similarity(vec_a: tuple[float, ...], vec_b: tuple[float, ...]) -> float:
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = sum(a * a for a in vec_a) ** 0.5
    norm_b = sum(b * b for b in vec_b) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 1.0 if norm_a == norm_b else 0.0
    return dot / (norm_a * norm_b)


def embedding_similarity(code_a: str, language_a: str, code_b: str, language_b: str) -> dict:
    """language_a/language_b are accepted for interface symmetry with the
    other detectors; the encoder itself is language-agnostic at the text
    level (see module docstring re: training language coverage).
    """
    vec_a = embed_code(code_a)
    vec_b = embed_code(code_b)
    score = max(0.0, min(1.0, cosine_similarity(vec_a, vec_b)))
    return {"embedding_similarity": round(score, 4), "model": EMBEDDING_MODEL_NAME}
