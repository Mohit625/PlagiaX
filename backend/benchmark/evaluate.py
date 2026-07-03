"""Evaluation Pipeline — Phase 2 + Phase 3.

Runs all detectors (token, AST, JPlag, embedding, PDG, AI-rewrite) over the
benchmark dataset and computes per-detector + fusion classification metrics.

Output: benchmark/benchmark_report.json

Usage:
  # Phase-2 only (default)
  python -m benchmark.evaluate

  # Include Phase-3 multi-LLM pairs
  python -m benchmark.evaluate --phase3

  # Skip slow detectors for a fast pass
  python -m benchmark.evaluate --no-jplag --no-pdg
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.detectors.ai_rewrite_detector import (
    ai_rewrite_detect,
    ai_rewrite_probability,
    compute_features,
    should_flag_as_plagiarised,
)
from app.detectors.ast_similarity import ast_similarity
from app.detectors.embedding_detector import EmbeddingUnavailable, embedding_similarity
from app.detectors.fusion import fuse
from app.detectors.jplag_detector import JPlagUnavailable, jplag_similarity
from app.detectors.pdg_detector import PDGUnavailable, pdg_similarity
from app.detectors.token_similarity import token_similarity
from app.parsers import ParseError, parse_code

_HERE = Path(__file__).resolve().parent
DATASET_DIR = _HERE / "dataset"
PHASE3_DIR = _HERE / "phase3_dataset"
REPORT_PATH = _HERE / "benchmark_report.json"

DECISION_THRESHOLD = 0.50


# ─── per-pair scoring ─────────────────────────────────────────────────────────

def score_pair(
    code_a: str, lang_a: str,
    code_b: str, lang_b: str,
    use_jplag: bool = True,
    use_embedding: bool = True,
    use_pdg: bool = True,
    use_ai: bool = True,
) -> dict:
    _, _, gtree_a = parse_code(code_a, lang_a)
    _, _, gtree_b = parse_code(code_b, lang_b)

    tok = token_similarity(code_a, lang_a, code_b, lang_b)
    ast = ast_similarity(gtree_a, gtree_b)

    jplag_score = embedding_score = pdg_score = None

    if use_jplag:
        try:
            jplag_score = jplag_similarity(code_a, lang_a, code_b, lang_b)["jplag_similarity"]
        except JPlagUnavailable:
            pass

    if use_embedding:
        try:
            embedding_score = embedding_similarity(code_a, lang_a, code_b, lang_b)["embedding_similarity"]
        except EmbeddingUnavailable:
            pass

    if use_pdg:
        try:
            pdg_score = pdg_similarity(code_a, lang_a, code_b, lang_b)["pdg_similarity"]
        except PDGUnavailable:
            pass

    fusion = fuse(
        token=tok["token_similarity"],
        ast=ast["ast_similarity"],
        jplag=jplag_score,
        embedding=embedding_score,
        pdg=pdg_score,
    )

    ai_prob = None
    ai_flagged = None
    if use_ai:
        scores = {
            "token": tok["token_similarity"],
            "ast": ast["ast_similarity"],
            "embedding": embedding_score,
        }
        ai_result = ai_rewrite_detect(code_a, lang_a, code_b, lang_b, scores=scores)
        ai_prob = ai_result["ai_rewrite_probability"]
        # Recompute fusion including ai_rewrite as a component
        fusion = fuse(
            token=tok["token_similarity"],
            ast=ast["ast_similarity"],
            jplag=jplag_score,
            embedding=embedding_score,
            pdg=pdg_score,
            ai_rewrite=ai_prob,
        )
        ai_flagged = should_flag_as_plagiarised(ai_prob, fusion["final_score"])

    return {
        "token": tok["token_similarity"],
        "ast": ast["ast_similarity"],
        "jplag": jplag_score,
        "embedding": embedding_score,
        "pdg": pdg_score,
        "ai_rewrite": ai_prob,
        "fusion": fusion["final_score"],
        "risk": fusion["risk"],
        "ai_rewrite_flagged": ai_flagged,
    }


# ─── classification metrics ───────────────────────────────────────────────────

def classify(scores: dict, threshold: float = DECISION_THRESHOLD) -> bool:
    """Use adaptive threshold when AI rewrite probability is high."""
    if scores.get("ai_rewrite_flagged") is not None:
        return scores["ai_rewrite_flagged"]
    return (scores.get("fusion") or 0) > threshold


def compute_metrics(labels: list[bool], preds: list[bool]) -> dict:
    tp = sum(l and p for l, p in zip(labels, preds))
    fp = sum(not l and p for l, p in zip(labels, preds))
    fn = sum(l and not p for l, p in zip(labels, preds))
    tn = sum(not l and not p for l, p in zip(labels, preds))
    n = len(labels)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "accuracy": round((tp + tn) / n, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "confusion_matrix": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
    }


# ─── main evaluation loop ─────────────────────────────────────────────────────

def _resolve_file(manifest_dir: Path, rel_path: str) -> Path:
    return (manifest_dir / rel_path).resolve()


def evaluate(
    use_phase3: bool = False,
    use_jplag: bool = True,
    use_embedding: bool = True,
    use_pdg: bool = True,
    use_ai: bool = True,
):
    manifests: list[tuple[Path, dict]] = []
    manifests.append((DATASET_DIR, json.loads((DATASET_DIR / "manifest.json").read_text())))
    if use_phase3 and (PHASE3_DIR / "manifest.json").exists():
        manifests.append((PHASE3_DIR, json.loads((PHASE3_DIR / "manifest.json").read_text())))

    all_pairs = []
    for manifest_dir, manifest in manifests:
        for pair in manifest["pairs"]:
            all_pairs.append((manifest_dir, pair))

    results, errors = [], []
    t_start = time.time()

    for i, (manifest_dir, pair) in enumerate(all_pairs):
        fa_path = _resolve_file(manifest_dir, pair["file_a"])
        fb_path = _resolve_file(manifest_dir, pair["file_b"])
        lang = pair["language"]
        print(f"[{i+1:3d}/{len(all_pairs)}] {pair['pair_id']} {pair['category'][:30]:30s} {lang}", flush=True)

        if not fa_path.exists() or not fb_path.exists():
            errors.append({"pair_id": pair["pair_id"], "error": "missing file"})
            continue
        try:
            scores = score_pair(
                fa_path.read_text(), lang, fb_path.read_text(), lang,
                use_jplag=use_jplag,
                use_embedding=use_embedding,
                use_pdg=use_pdg,
                use_ai=use_ai,
            )
        except (ParseError, Exception) as e:
            errors.append({"pair_id": pair["pair_id"], "error": str(e)})
            continue

        results.append({**pair, **scores})

    elapsed = round(time.time() - t_start, 1)
    labels = [r["label_plagiarized"] for r in results]
    preds = [classify(r) for r in results]

    single_detector_metrics = {}
    for det in ["token", "ast", "jplag", "embedding", "pdg", "ai_rewrite"]:
        det_preds = [bool((r.get(det) or 0) > DECISION_THRESHOLD) for r in results]
        single_detector_metrics[det] = compute_metrics(labels, det_preds)

    # Fusion with adaptive threshold
    single_detector_metrics["fusion_adaptive"] = compute_metrics(labels, preds)

    # Fusion without adaptive threshold (baseline comparison)
    base_preds = [bool(r["fusion"] > DECISION_THRESHOLD) for r in results]
    single_detector_metrics["fusion_base"] = compute_metrics(labels, base_preds)

    by_category: dict[str, dict] = {}
    for cat in sorted(set(r["category"] for r in results)):
        cat_r = [r for r in results if r["category"] == cat]
        cat_l = [r["label_plagiarized"] for r in cat_r]
        cat_p = [classify(r) for r in cat_r]
        pos = [l for l in cat_l if l]
        detected = sum(1 for l, p in zip(cat_l, cat_p) if l and p)
        fp = sum(1 for l, p in zip(cat_l, cat_p) if not l and p)
        avg_fusion = round(sum(r["fusion"] for r in cat_r) / len(cat_r), 4)
        avg_ai = round(sum(r.get("ai_rewrite") or 0 for r in cat_r) / len(cat_r), 4)
        by_category[cat] = {
            "n": len(cat_r),
            "detection_rate": round(detected / max(len(pos), 1), 4),
            "false_positive_rate": round(fp / max(len(cat_r) - len(pos), 1), 4),
            "avg_fusion_score": avg_fusion,
            "avg_ai_rewrite_prob": avg_ai,
        }

    report = {
        "dataset_size": len(all_pairs),
        "evaluated": len(results),
        "errors": errors,
        "elapsed_seconds": elapsed,
        "decision_threshold": DECISION_THRESHOLD,
        "detectors_used": {
            "jplag": use_jplag,
            "embedding": use_embedding,
            "pdg": use_pdg,
            "ai_rewrite": use_ai,
        },
        "per_detector_metrics": single_detector_metrics,
        "per_category": by_category,
        "pair_scores": results,
    }

    REPORT_PATH.write_text(json.dumps(report, indent=2))
    print(f"\nWrote {REPORT_PATH}")
    _print_summary(single_detector_metrics, by_category)
    return report


def _print_summary(metrics: dict, by_category: dict):
    print("\n" + "=" * 65)
    print("DETECTOR PERFORMANCE SUMMARY")
    print("=" * 65)
    print(f"{'Detector':<18} {'Accuracy':>9} {'Precision':>10} {'Recall':>8} {'F1':>7}")
    print("-" * 55)
    order = ["token", "ast", "jplag", "embedding", "pdg", "ai_rewrite", "fusion_base", "fusion_adaptive"]
    for det in order:
        m = metrics.get(det)
        if m is None:
            continue
        print(f"{det:<18} {m['accuracy']:>9.4f} {m['precision']:>10.4f} {m['recall']:>8.4f} {m['f1']:>7.4f}")

    print("\nPER-CATEGORY DETECTION RATES")
    print("-" * 55)
    cat_order = [
        "original_vs_original", "original_vs_copied",
        "original_vs_human_rewritten", "original_vs_ai_rewritten",
        "original_vs_ai_rewritten_phase3", "unrelated",
    ]
    for cat in cat_order:
        c = by_category.get(cat)
        if not c:
            continue
        print(f"  {cat[:38]:38s} n={c['n']:3d}  detected={c['detection_rate']*100:.0f}%"
              f"  avg_fusion={c['avg_fusion_score']:.3f}  avg_ai_prob={c['avg_ai_rewrite_prob']:.3f}")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase3", action="store_true")
    parser.add_argument("--no-jplag", action="store_true")
    parser.add_argument("--no-embedding", action="store_true")
    parser.add_argument("--no-pdg", action="store_true")
    parser.add_argument("--no-ai", action="store_true")
    args = parser.parse_args()
    evaluate(
        use_phase3=args.phase3,
        use_jplag=not args.no_jplag,
        use_embedding=not args.no_embedding,
        use_pdg=not args.no_pdg,
        use_ai=not args.no_ai,
    )
