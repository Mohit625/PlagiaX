"""Engine 3 — Token Similarity Detector."""
from __future__ import annotations

import math
from collections import Counter

from app.detectors.tokenizer import tokenize


def jaccard(tokens_a: list[str], tokens_b: list[str]) -> float:
    set_a, set_b = set(tokens_a), set(tokens_b)
    if not set_a and not set_b:
        return 1.0
    union = set_a | set_b
    if not union:
        return 0.0
    return len(set_a & set_b) / len(union)


def cosine(tokens_a: list[str], tokens_b: list[str]) -> float:
    count_a, count_b = Counter(tokens_a), Counter(tokens_b)
    shared = set(count_a) & set(count_b)
    dot = sum(count_a[t] * count_b[t] for t in shared)
    norm_a = math.sqrt(sum(v * v for v in count_a.values()))
    norm_b = math.sqrt(sum(v * v for v in count_b.values()))
    if norm_a == 0 or norm_b == 0:
        return 1.0 if norm_a == norm_b else 0.0
    return dot / (norm_a * norm_b)


def ngram_overlap(tokens_a: list[str], tokens_b: list[str], n: int = 5) -> float:
    def ngrams(tokens):
        if len(tokens) < n:
            return {tuple(tokens)} if tokens else set()
        return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}

    grams_a, grams_b = ngrams(tokens_a), ngrams(tokens_b)
    return jaccard_sets(grams_a, grams_b)


def jaccard_sets(set_a: set, set_b: set) -> float:
    if not set_a and not set_b:
        return 1.0
    union = set_a | set_b
    if not union:
        return 0.0
    return len(set_a & set_b) / len(union)


# cosine similarity over a token multiset is the weakest of the three
# signals: it's a flat bag-of-tokens comparison, so any two programs in the
# same language sit high on it just from shared keywords/punctuation,
# regardless of order. n-gram overlap is the one that actually reflects
# copying (it's the same idea MOSS/JPlag's token fingerprinting is built on),
# so it carries most of the weight; jaccard sits in between.
_WEIGHTS = {"jaccard": 0.30, "cosine": 0.15, "ngram_overlap": 0.55}


def token_similarity(code_a: str, language_a: str, code_b: str, language_b: str) -> dict:
    tokens_a = tokenize(code_a, language_a)
    tokens_b = tokenize(code_b, language_b)

    jac = jaccard(tokens_a, tokens_b)
    cos = cosine(tokens_a, tokens_b)
    ngo = ngram_overlap(tokens_a, tokens_b)
    score = _WEIGHTS["jaccard"] * jac + _WEIGHTS["cosine"] * cos + _WEIGHTS["ngram_overlap"] * ngo

    return {
        "token_similarity": round(score, 4),
        "jaccard": round(jac, 4),
        "cosine": round(cos, 4),
        "ngram_overlap": round(ngo, 4),
        "tokens_a": len(tokens_a),
        "tokens_b": len(tokens_b),
    }
