"""Rewrite Quality Analytics.

Aggregates per-attempt data stored in the `rewrites` table (attempts JSON field)
to compute quality metrics across all rewrite jobs. No extra DB schema needed.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.database.models import Rewrite


def _flatten_attempts(rewrites: list[Rewrite]) -> list[dict]:
    flat: list[dict] = []
    for rw in rewrites:
        attempts = rw.attempts or []
        for a in attempts:
            if isinstance(a, dict) and not a.get("skipped_duplicate"):
                flat.append(a)
    return flat


def compute_analytics(db: Session, limit: int = 500) -> dict:
    rewrites = db.query(Rewrite).order_by(Rewrite.created_at.desc()).limit(limit).all()
    attempts = _flatten_attempts(rewrites)

    if not attempts:
        return {
            "total_rewrite_jobs": 0,
            "total_attempts": 0,
            "compile_rate": None,
            "validation_rate": None,
            "avg_score": None,
            "below_threshold_rate": None,
            "avg_score_reduction_per_job": None,
            "success_rate": None,
            "strategy_usage": {},
        }

    total_jobs = len(rewrites)
    compiled = [a for a in attempts if a.get("compiled", True)]
    validated = [a for a in attempts if a.get("outputs_match")]
    scored = [a for a in attempts if "plagiarism_score" in a and a["plagiarism_score"] is not None]
    below = [a for a in scored if a["plagiarism_score"] < 0.30]
    successful_jobs = sum(1 for rw in rewrites if rw.success)

    # Average score reduction: for each job that was scored, compare first vs last scored attempt
    score_reductions: list[float] = []
    for rw in rewrites:
        job_attempts = [a for a in (rw.attempts or []) if "plagiarism_score" in a and a.get("plagiarism_score") is not None]
        if len(job_attempts) >= 2:
            first = job_attempts[0]["plagiarism_score"]
            last = job_attempts[-1]["plagiarism_score"]
            score_reductions.append(first - last)

    strategy_counts: dict[str, int] = {}
    for a in attempts:
        for s in a.get("strategies_used", []):
            strategy_counts[s] = strategy_counts.get(s, 0) + 1

    return {
        "total_rewrite_jobs": total_jobs,
        "total_attempts": len(attempts),
        "compile_rate": round(len(compiled) / len(attempts), 4) if attempts else None,
        "validation_rate": round(len(validated) / len(attempts), 4) if attempts else None,
        "avg_score": round(sum(a["plagiarism_score"] for a in scored) / len(scored), 4) if scored else None,
        "below_threshold_rate": round(len(below) / len(scored), 4) if scored else None,
        "avg_score_reduction_per_job": round(sum(score_reductions) / len(score_reductions), 4) if score_reductions else None,
        "success_rate": round(successful_jobs / total_jobs, 4) if total_jobs else None,
        "strategy_usage": dict(sorted(strategy_counts.items(), key=lambda kv: -kv[1])),
    }
