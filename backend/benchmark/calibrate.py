"""Fusion Weight Calibration + AI Detector Training.

1. Fusion weights — fits logistic regression on all available detector
   scores → derives normalised weights → writes benchmark/calibration.json
   (auto-loaded by app/config._load_calibrated_weights() at startup).

2. AI detector LR — trains a small logistic regression specifically for the
   ``ai_rewrite_probability`` computation in ai_rewrite_detector.py, using
   features computed from code properties (recursion change, function
   decomposition, etc.).  Writes benchmark/ai_detector.json (auto-loaded by
   ai_rewrite_detector._get_lr_model() at runtime).

Usage:
  python -m benchmark.calibrate          # full calibration run
  python -m benchmark.calibrate --show   # print current weights only
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegressionCV
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.detectors.ai_rewrite_detector import compute_features

_HERE = Path(__file__).resolve().parent
REPORT_PATH = _HERE / "benchmark_report.json"
CALIBRATION_PATH = _HERE / "calibration.json"
AI_DETECTOR_PATH = _HERE / "ai_detector.json"

_FUSION_KEYS = ["token", "ast", "jplag", "embedding", "pdg", "ai_rewrite"]
_AI_FEATURE_KEYS = [
    "semantic_structural_gap",
    "token_sim",
    "ast_sim",
    "embedding_sim",
    "recursion_change",
    "recursion_removed",
    "function_decomposition",
    "code_length_ratio",
    "identifier_length_increase",
    "low_structural_high_semantic",
    "both_signals_low",
]


# ─── helpers ──────────────────────────────────────────────────────────────────

def _impute_median(X_raw: list[list[float | None]]) -> np.ndarray:
    X = np.array([[v if v is not None else np.nan for v in row] for row in X_raw], dtype=float)
    col_medians = np.nanmedian(X, axis=0)
    inds = np.where(np.isnan(X))
    X[inds] = np.take(col_medians, inds[1])
    return X


def _fit_lr(X: np.ndarray, y: np.ndarray, key_names: list[str]) -> dict:
    scaler = StandardScaler()
    X_s = scaler.fit_transform(X)
    model = LogisticRegressionCV(
        cv=min(5, int(np.bincount(y).min())),
        max_iter=500,
        class_weight="balanced",
        scoring="f1",
        random_state=42,
    )
    model.fit(X_s, y)
    raw_coef = model.coef_[0]
    clamped = np.maximum(raw_coef, 0)
    total = clamped.sum()
    weights = (clamped / total if total > 0 else np.ones_like(clamped) / len(clamped)).tolist()
    return {
        "coef": raw_coef.tolist(),
        "intercept": float(model.intercept_[0]),
        "feature_names": key_names,
        "normalised_weights": dict(zip(key_names, weights)),
        "cv_f1": float(model.scores_[1].mean()),
    }


def _eval_weights(pairs: list[dict], weights: dict, threshold: float = 0.50) -> dict:
    total_w = sum(weights.values()) or 1.0
    y_true, y_pred = [], []
    for p in pairs:
        score = sum(weights.get(k, 0) * (p.get(k) or 0) for k in weights) / total_w
        y_true.append(int(p["label_plagiarized"]))
        y_pred.append(int(score > threshold))
    tp = sum(a and b for a, b in zip(y_true, y_pred))
    fp = sum(not a and b for a, b in zip(y_true, y_pred))
    fn = sum(a and not b for a, b in zip(y_true, y_pred))
    tn = sum(not a and not b for a, b in zip(y_true, y_pred))
    n = len(y_true)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return {"accuracy": round((tp + tn) / n, 4), "precision": round(p, 4),
            "recall": round(r, 4), "f1": round(f1, 4)}


# ─── Train fusion weights ─────────────────────────────────────────────────────

def calibrate_fusion(pairs: list[dict]) -> dict:
    X_raw = [[p.get(k) for k in _FUSION_KEYS] for p in pairs]
    X = _impute_median(X_raw)
    y = np.array([int(p["label_plagiarized"]) for p in pairs])
    lr_result = _fit_lr(X, y, _FUSION_KEYS)

    weights_manual = {"token": 0.20, "ast": 0.25, "jplag": 0.20, "embedding": 0.20, "pdg": 0.10, "ai_rewrite": 0.15}
    weights_cal = {k: lr_result["normalised_weights"][k] for k in _FUSION_KEYS}

    perf_manual = _eval_weights(pairs, weights_manual)
    perf_cal = _eval_weights(pairs, weights_cal)

    print("\nFusion weight calibration:")
    print("  Manual:     ", {k: round(v, 3) for k, v in weights_manual.items()})
    print("  Calibrated: ", {k: round(v, 3) for k, v in weights_cal.items()})
    print(f"  Manual perf:     {perf_manual}")
    print(f"  Calibrated perf: {perf_cal}")
    return {"weights": weights_cal, "lr_result": lr_result,
            "perf_manual": perf_manual, "perf_calibrated": perf_cal}


# ─── Train AI rewrite detector ────────────────────────────────────────────────

def calibrate_ai_detector(pairs: list[dict]) -> dict:
    """Train a small LR to predict 'ai_rewritten' category from code features."""
    dataset_dir = _HERE / "dataset"
    phase3_dir = _HERE / "phase3_dataset"

    X_rows, y_labels = [], []
    for p in pairs:
        is_ai = "ai_rewritten" in p.get("category", "")
        # Negative class = all non-AI categories: unrelated, copied, human-rewritten,
        # original-vs-original. This teaches the LR that high-token/high-ast (copies)
        # and different algorithms (unrelated) are NOT AI rewrites.
        is_neg = not is_ai

        fa = _resolve_file(p, dataset_dir, phase3_dir, "file_a")
        fb = _resolve_file(p, dataset_dir, phase3_dir, "file_b")
        if fa is None or fb is None:
            continue

        try:
            scores = {"token": p.get("token"), "ast": p.get("ast"), "embedding": p.get("embedding")}
            feats = compute_features(fa.read_text(), p["language"], fb.read_text(), p["language"], scores=scores)
            X_rows.append([feats.get(k, 0.0) for k in _AI_FEATURE_KEYS])
            y_labels.append(int(is_ai))
        except Exception:
            continue

    if len(X_rows) < 10:
        print(f"  Skipping AI detector training — only {len(X_rows)} samples (need 10+)")
        return {}

    X = np.array(X_rows, dtype=float)
    y = np.array(y_labels)
    min_cls = int(np.bincount(y).min())
    if min_cls < 2:
        print("  Skipping AI detector training — too few samples in one class")
        return {}

    lr_result = _fit_lr(X, y, _AI_FEATURE_KEYS)
    print(f"\nAI detector training: {sum(y==1)} AI, {sum(y==0)} unrelated  cv_f1={lr_result['cv_f1']:.4f}")
    print("  Top features:", sorted(zip(_AI_FEATURE_KEYS, lr_result["coef"]), key=lambda x: -x[1])[:5])
    return lr_result


def _resolve_file(pair: dict, dataset_dir: Path, phase3_dir: Path, key: str) -> Path | None:
    rel = pair.get(key, "")
    for base in [phase3_dir, dataset_dir, dataset_dir.parent]:
        p = (base / rel).resolve()
        if p.exists():
            return p
    return None


# ─── main ─────────────────────────────────────────────────────────────────────

def calibrate(show: bool = False):
    if not REPORT_PATH.exists():
        print(f"ERROR: {REPORT_PATH} not found — run evaluate.py first.")
        sys.exit(1)

    report = json.loads(REPORT_PATH.read_text())
    pairs = report["pair_scores"]

    if show:
        if CALIBRATION_PATH.exists():
            cal = json.loads(CALIBRATION_PATH.read_text())
            print("Current calibrated weights:", cal.get("weights"))
        else:
            print("No calibration.json yet.")
        return

    print(f"Calibrating on {len(pairs)} pairs...")

    fusion_cal = calibrate_fusion(pairs)
    ai_cal = calibrate_ai_detector(pairs)

    calibration = {**fusion_cal, "note": "Auto-loaded by app/config._load_calibrated_weights()"}
    CALIBRATION_PATH.write_text(json.dumps(calibration, indent=2))
    print(f"\nWrote {CALIBRATION_PATH}")

    if ai_cal:
        AI_DETECTOR_PATH.write_text(json.dumps(ai_cal, indent=2))
        print(f"Wrote {AI_DETECTOR_PATH}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()
    calibrate(show=args.show)
