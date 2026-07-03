"""Tests for Phase-3: PDG detector, AI rewrite detector, adaptive threshold.

PDG and AI-rewrite tests run against the benchmark samples (original vs
renamed-copy and original vs itself). Where the full live detectors require
external processes or models, tests are either skipped or use lightweight
fixtures; the real validation happened when running benchmark/evaluate.py.
"""
from pathlib import Path

import pytest

from app.detectors import detect_plagiarism
from app.detectors.pdg_detector import (
    PDGUnavailable,
    build_python_pdg,
    build_cpp_pdg,
    pdg_similarity,
)
from app.detectors.ai_rewrite_detector import (
    ai_rewrite_detect,
    ai_rewrite_probability,
    compute_features,
    should_flag_as_plagiarised,
)

SAMPLES = Path(__file__).resolve().parent / "samples"


def read_sample(name: str) -> str:
    return (SAMPLES / name).read_text()


# ─── PDG Detector ────────────────────────────────────────────────────────────

def test_python_pdg_builds_without_error():
    G = build_python_pdg(read_sample("original.py"))
    assert G.number_of_nodes() > 0
    assert G.number_of_edges() > 0


def test_cpp_pdg_builds_without_error():
    G = build_cpp_pdg(read_sample("original.cpp"))
    assert G.number_of_nodes() > 0


def test_pdg_identical_code_scores_high():
    result = pdg_similarity(read_sample("original.py"), "python", read_sample("original.py"), "python")
    assert result["pdg_similarity"] > 0.90


def test_pdg_renamed_copy_scores_high():
    result = pdg_similarity(
        read_sample("original.py"), "python",
        read_sample("renamed_copy.py"), "python",
    )
    assert result["pdg_similarity"] > 0.60


def test_pdg_returns_expected_keys():
    result = pdg_similarity(read_sample("original.py"), "python", read_sample("original.py"), "python")
    assert "pdg_similarity" in result
    assert "freq_cosine" in result
    assert "wl_cosine" in result
    assert "nodes_a" in result and "nodes_b" in result


def test_pdg_unavailable_on_syntax_error():
    with pytest.raises(PDGUnavailable):
        pdg_similarity("def f(:\n  pass", "python", "print(1)", "python")


# ─── AI Rewrite Detector ─────────────────────────────────────────────────────

_ORIG = read_sample("original.py")
_RENAMED = read_sample("renamed_copy.py")

_ITERATIVE_REWRITE = """
def factorial(n):
    stack = []
    current = n
    result = 1
    while current > 1:
        stack.append(current)
        current -= 1
    while stack:
        result *= stack.pop()
    return result

def accumulate(total, idx):
    return total + factorial(idx)

def compute_sum():
    total = 0
    for i in range(10):
        total = accumulate(total, i)
    print(total)

compute_sum()
"""


def test_compute_features_returns_expected_keys():
    features = compute_features(
        _ORIG, "python", _RENAMED, "python",
        scores={"token": 1.0, "ast": 1.0, "embedding": 1.0},
    )
    for key in ("semantic_structural_gap", "recursion_change", "function_decomposition",
                "code_length_ratio", "low_structural_high_semantic"):
        assert key in features, f"missing feature: {key}"


def test_ai_rewrite_prob_high_for_llm_rewrite():
    scores = {"token": 0.30, "ast": 0.28, "embedding": 0.73}
    features = compute_features(_ORIG, "python", _ITERATIVE_REWRITE, "python", scores=scores)
    prob = ai_rewrite_probability(features)
    assert prob > 0.50, f"expected high ai_rewrite_prob, got {prob}"


def test_ai_rewrite_prob_low_for_direct_copy():
    scores = {"token": 1.0, "ast": 1.0, "embedding": 1.0}
    features = compute_features(_ORIG, "python", _RENAMED, "python", scores=scores)
    prob = ai_rewrite_probability(features)
    assert prob < 0.30, f"expected low ai_rewrite_prob for renamed copy, got {prob}"


def test_adaptive_threshold_fires_at_high_ai_prob():
    assert should_flag_as_plagiarised(ai_prob=0.85, fusion_score=0.42) is True
    assert should_flag_as_plagiarised(ai_prob=0.85, fusion_score=0.30) is False


def test_adaptive_threshold_uses_base_at_low_ai_prob():
    assert should_flag_as_plagiarised(ai_prob=0.40, fusion_score=0.55) is True
    assert should_flag_as_plagiarised(ai_prob=0.40, fusion_score=0.48) is False


def test_ai_rewrite_detect_returns_expected_keys():
    scores = {"token": 0.30, "ast": 0.28, "embedding": 0.73}
    result = ai_rewrite_detect(_ORIG, "python", _ITERATIVE_REWRITE, "python", scores=scores)
    assert "ai_rewrite_probability" in result
    assert "features" in result
    assert 0.0 <= result["ai_rewrite_probability"] <= 1.0


# ─── detect_plagiarism with Phase-3 detectors ────────────────────────────────

def test_detect_plagiarism_with_pdg_enabled():
    result = detect_plagiarism(
        _ORIG, "python", _RENAMED, "python",
        use_pdg=True,
    )
    assert "pdg" in result
    assert "pdg_similarity" in result["pdg"]


def test_detect_plagiarism_with_ai_detector_enabled():
    result = detect_plagiarism(
        _ORIG, "python", _ITERATIVE_REWRITE, "python",
        use_ai_detector=True,
    )
    assert "ai_rewrite" in result
    assert "ai_rewrite_probability" in result["ai_rewrite"]
    assert "ai_rewrite_flagged" in result["fusion"]


def test_detect_plagiarism_phase3_defaults_skip_new_detectors():
    """PDG and AI detector must default to False so the retry loop stays fast."""
    result = detect_plagiarism(_ORIG, "python", _RENAMED, "python")
    assert "pdg" not in result
    assert "ai_rewrite" not in result
