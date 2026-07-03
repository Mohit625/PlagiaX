from __future__ import annotations

from app.rewriter.llm_rewrite import LLMNotConfigured, get_llm_rewriter
from app.rewriter.transforms import apply_rule_transforms


def rewrite_once(
    code: str,
    language: str,
    use_llm: bool = True,
    temperature: float = 0.3,
    feedback: dict | None = None,
    excluded_strategies: list[str] | None = None,
) -> dict:
    rule_code, applied = apply_rule_transforms(code, language)

    llm_used = False
    strategies_used: list[str] = []
    final_code = rule_code

    if use_llm:
        try:
            rewriter = get_llm_rewriter()
            llm_result = rewriter.rewrite(
                rule_code,
                language,
                temperature=temperature,
                feedback=feedback,
                excluded_strategies=excluded_strategies,
            )
            final_code = llm_result["code"] if isinstance(llm_result, dict) else llm_result
            strategies_used = llm_result.get("strategies_used", []) if isinstance(llm_result, dict) else []
            llm_used = True
        except LLMNotConfigured:
            pass

    return {
        "code": final_code,
        "rule_transforms_applied": applied,
        "strategies_used": strategies_used,
        "llm_used": llm_used,
    }
