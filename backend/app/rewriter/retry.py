"""Retry Engine — Phase 5 revision.

Phase 5 changes:
  1. Strict acceptance gate: a rewrite is accepted ONLY when ALL three pass:
       (a) compiles / runs without error
       (b) output matches the original's output on all test cases
       (c) plagiarism score < accept_score (default 0.30)
     Partial successes (compiled but wrong output, or valid but above threshold)
     are rejected and drive the next attempt.

  2. Strategy cycling: the planner selects algorithm-level strategies based on
     code patterns (BFS→DFS, 2-D DP→1-D DP, etc.). When an attempt fails, the
     strategies it used are recorded and excluded from the *next* attempt so the
     LLM is forced to try a genuinely different algorithmic approach.

  3. Targeted feedback: the feedback dict now includes:
       - which specific detector was highest (weakest link in the chain)
       - the strategies that were tried (so they can be excluded next round)
       - embedding_similarity (newly passed through, helps prompt target semantic gap)
     The prompt builder turns this into a precise failure analysis rather than
     generic "try harder" advice.

  4. Full analytics metadata is returned in the result dict so the caller
     (API route / analytics endpoint) can record compile/validate/score stats.
"""
from __future__ import annotations

from app.config import (
    LLM_BASE_TEMPERATURE,
    LLM_MAX_TEMPERATURE,
    LLM_TEMPERATURE_STEP,
    REWRITE_ACCEPT_SCORE,
    REWRITE_MAX_RETRIES,
)
from app.detectors import detect_plagiarism
from app.rewriter.pipeline import rewrite_once
from app.validation.validator import compare_outputs


def run_rewrite_with_retry(
    code: str,
    language: str,
    test_cases: list[dict] | None = None,
    max_retries: int = REWRITE_MAX_RETRIES,
    accept_score: float = REWRITE_ACCEPT_SCORE,
    use_llm: bool = True,
) -> dict:
    attempts: list[dict] = []
    seen_code: set[str] = set()
    feedback: dict | None = None
    used_strategies: list[str] = []

    for attempt_num in range(1, max_retries + 1):
        temperature = min(
            LLM_MAX_TEMPERATURE,
            LLM_BASE_TEMPERATURE + LLM_TEMPERATURE_STEP * (attempt_num - 1),
        )

        result = rewrite_once(
            code,
            language,
            use_llm=use_llm,
            temperature=temperature,
            feedback=feedback,
            excluded_strategies=used_strategies,
        )
        rewritten_code = result["code"]

        if rewritten_code in seen_code:
            attempts.append({"attempt": attempt_num, "skipped_duplicate": True})
            break
        seen_code.add(rewritten_code)

        # ── Gate (a) + (b): compile + output match ─────────────────────────
        diff = compare_outputs(code, rewritten_code, language, test_cases)
        compiled_ok = diff["rewritten"].compiled if hasattr(diff["rewritten"], "compiled") else True
        output_ok = diff["match"]

        attempt_record: dict = {
            "attempt": attempt_num,
            "rule_transforms_applied": result["rule_transforms_applied"],
            "strategies_used": result.get("strategies_used", []),
            "llm_used": result["llm_used"],
            "compiled": compiled_ok,
            "outputs_match": output_ok,
            "reason": diff["reason"],
            "code": rewritten_code,
        }

        if not output_ok:
            attempts.append(attempt_record)
            # compile/output failure: don't carry strategies forward as "failed"
            # since the code was broken, not just above threshold
            feedback = None
            continue

        # ── Gate (c): plagiarism score ────────────────────────────────────
        plagiarism = detect_plagiarism(code, language, rewritten_code, language)
        score = plagiarism["fusion"]["final_score"]
        attempt_record["plagiarism_score"] = score
        attempts.append(attempt_record)

        if score < accept_score:
            return {
                "success": True,
                "code": rewritten_code,
                "plagiarism_score": score,
                "attempts": attempts,
                "analytics": _compute_analytics(attempts),
            }

        # ── Failure: build targeted feedback for next attempt ─────────────
        this_strategies = result.get("strategies_used", [])
        used_strategies = list({*used_strategies, *this_strategies})

        token_sim = plagiarism["token"]["token_similarity"]
        ast_sim = plagiarism["ast"]["ast_similarity"]
        embed_sim = (plagiarism.get("embedding") or {}).get("embedding_similarity", 0.0) or 0.0

        feedback = {
            "score": score,
            "token_similarity": token_sim,
            "ast_similarity": ast_sim,
            "fingerprint_jaccard": plagiarism["ast"]["fingerprint_jaccard"],
            "tree_edit_similarity": plagiarism["ast"]["tree_edit_similarity"],
            "embedding_similarity": embed_sim,
            "strategies_used": this_strategies,
            "previous_code": rewritten_code,
        }

    valid = [a for a in attempts if a.get("outputs_match")]
    best = min(valid, key=lambda a: a.get("plagiarism_score", 1.0), default=None)

    return {
        "success": False,
        "code": best["code"] if best else code,
        "best_plagiarism_score": best.get("plagiarism_score") if best else None,
        "attempts": [{k: v for k, v in a.items() if k != "code"} for a in attempts],
        "analytics": _compute_analytics(attempts),
    }


def _compute_analytics(attempts: list[dict]) -> dict:
    if not attempts:
        return {}
    real = [a for a in attempts if not a.get("skipped_duplicate")]
    compiled = [a for a in real if a.get("compiled", True)]
    validated = [a for a in real if a.get("outputs_match")]
    scored = [a for a in real if "plagiarism_score" in a]
    return {
        "total_attempts": len(real),
        "compile_rate": round(len(compiled) / len(real), 4) if real else 0.0,
        "validation_rate": round(len(validated) / len(real), 4) if real else 0.0,
        "below_threshold_rate": round(
            sum(1 for a in scored if a["plagiarism_score"] < REWRITE_ACCEPT_SCORE) / max(len(scored), 1),
            4,
        ),
        "avg_score": round(
            sum(a["plagiarism_score"] for a in scored) / max(len(scored), 1),
            4,
        ) if scored else None,
    }
