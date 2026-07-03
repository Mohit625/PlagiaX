"""Tests for Phase 2: JPlag detector, embedding detector, and the extended
fusion path. The live integration tests are skipped automatically on a
machine without Java/the vendored jar or without torch/sentence-transformers
installed, so this file stays robust even if Phase 2 infra isn't present —
but on this machine both are, so they run for real rather than being mocked.
"""
import shutil
from pathlib import Path

import pytest

from app.config import JPLAG_JAR_PATH
from app.detectors import detect_plagiarism
from app.detectors.embedding_detector import EmbeddingUnavailable, embedding_similarity
from app.detectors.jplag_detector import JPlagUnavailable, jplag_similarity
from app.detectors.fusion import fuse

SAMPLES = __file__.rsplit("/", 1)[0] + "/samples"

jplag_ready = Path(JPLAG_JAR_PATH).exists() and shutil.which("java") is not None
try:
    import sentence_transformers  # noqa: F401
    embedding_ready = True
except ImportError:
    embedding_ready = False


def read_sample(name):
    with open(f"{SAMPLES}/{name}") as f:
        return f.read()


# --- JPlag detector -----------------------------------------------------

@pytest.mark.skipif(not jplag_ready, reason="java/jplag jar not available on this machine")
def test_jplag_renamed_copy_scores_high():
    result = jplag_similarity(read_sample("original.py"), "python", read_sample("renamed_copy.py"), "python")
    assert result["jplag_similarity"] > 0.9


@pytest.mark.skipif(not jplag_ready, reason="java/jplag jar not available on this machine")
def test_jplag_unrelated_code_scores_low():
    unrelated = "class Stack:\n    def __init__(self):\n        self.items = []\n"
    result = jplag_similarity(read_sample("original.py"), "python", unrelated, "python")
    assert result["jplag_similarity"] < 0.3


def test_jplag_mismatched_languages_raises():
    with pytest.raises(JPlagUnavailable):
        jplag_similarity("print(1)", "python", "int main(){}", "cpp")


def test_jplag_missing_jar_raises_gracefully(monkeypatch):
    monkeypatch.setattr("app.detectors.jplag_detector.JPLAG_JAR_PATH", "/nonexistent/jplag.jar")
    with pytest.raises(JPlagUnavailable):
        jplag_similarity("print(1)", "python", "print(2)", "python")


# --- Embedding detector ---------------------------------------------------

@pytest.mark.skipif(not embedding_ready, reason="sentence-transformers/torch not installed")
def test_embedding_catches_semantic_equivalent_despite_different_ast():
    recursive = "def fact(n):\n    if n <= 1:\n        return 1\n    return n * fact(n-1)\n"
    iterative = "def factorial(n):\n    result = 1\n    while n > 1:\n        result *= n\n        n -= 1\n    return result\n"
    result = embedding_similarity(recursive, "python", iterative, "python")
    assert result["embedding_similarity"] > 0.6


@pytest.mark.skipif(not embedding_ready, reason="sentence-transformers/torch not installed")
def test_embedding_unrelated_code_scores_low():
    recursive = "def fact(n):\n    if n <= 1:\n        return 1\n    return n * fact(n-1)\n"
    unrelated = "class Stack:\n    def __init__(self):\n        self.items = []\n    def push(self, x):\n        self.items.append(x)\n"
    result = embedding_similarity(recursive, "python", unrelated, "python")
    assert result["embedding_similarity"] < 0.4


def test_embedding_unavailable_raises_gracefully(monkeypatch):
    import builtins
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "sentence_transformers":
            raise ImportError("simulated missing dependency")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    monkeypatch.setattr("app.detectors.embedding_detector._model", None)
    with pytest.raises(EmbeddingUnavailable):
        embedding_similarity("print(1)", "python", "print(2)", "python")


# --- Fusion: renormalization when a detector is unavailable --------------

def test_fusion_renormalizes_when_jplag_and_embedding_missing():
    from app.config import FUSION_WEIGHTS  # may be calibrated, so read dynamically
    result = fuse(token=0.8, ast=0.6, jplag=None, embedding=None)
    assert result["components_used"] == ["token", "ast"]
    present_w = {k: FUSION_WEIGHTS[k] for k in ("token", "ast")}
    weight_sum = sum(present_w.values())
    expected = (present_w["token"] * 0.8 + present_w["ast"] * 0.6) / weight_sum
    assert abs(result["final_score"] - expected) < 1e-3


def test_fusion_uses_all_four_when_present():
    result = fuse(token=0.8, ast=0.6, jplag=0.9, embedding=0.7)
    assert set(result["components_used"]) == {"token", "ast", "jplag", "embedding"}


# --- End-to-end: detect_plagiarism with Phase-2 detectors enabled --------

@pytest.mark.skipif(not (jplag_ready and embedding_ready), reason="full phase-2 stack not available")
def test_detect_plagiarism_with_jplag_and_embedding_enabled():
    result = detect_plagiarism(
        read_sample("original.py"), "python",
        read_sample("renamed_copy.py"), "python",
        use_jplag=True, use_embedding=True,
    )
    assert "jplag" in result and "jplag_similarity" in result["jplag"]
    assert "embedding" in result and "embedding_similarity" in result["embedding"]
    assert set(result["fusion"]["components_used"]) == {"token", "ast", "jplag", "embedding"}
    assert result["fusion"]["risk"] == "high plagiarism"


def test_detect_plagiarism_default_skips_jplag_and_embedding():
    """The retry engine calls detect_plagiarism() many times per rewrite
    attempt; it must stay on the original fast token+ast-only path unless
    explicitly opted in, or every rewrite retry would spawn a JVM."""
    result = detect_plagiarism(read_sample("original.py"), "python", read_sample("renamed_copy.py"), "python")
    assert "jplag" not in result
    assert "embedding" not in result
    assert result["fusion"]["components_used"] == ["token", "ast"]
