"""AST-aware prompt builder (Phase 5 revision).

Three key changes from Phase 2:
  1. Feedback now identifies the SPECIFIC failing detector and explains WHY
     that detector is high — not generic "push harder" advice.
  2. The strategies used in the plan are named explicitly, so the LLM knows
     which algorithmic pattern it is being asked to execute.
  3. When a strategy was tried and still failed, the feedback block says
     "BFS-to-DFS was tried but the score is still 0.73 because the queue/
     deque structure and the distance-array pattern are still identical" —
     giving the model a concrete reason to try the next strategy.
"""
from __future__ import annotations

_TOP_NODE_TYPES = 10

_DETECTOR_EXPLANATIONS = {
    "token": (
        "TOKEN SIMILARITY is too high ({score:.2f}): the code still shares long sequences "
        "of tokens with the original. Rename every identifier that appeared in the original, "
        "rewrite all literal expressions differently, and ensure no line reads word-for-word "
        "the same as the original."
    ),
    "ast": (
        "AST SIMILARITY is too high ({score:.2f}): the structural shape of the code "
        "(which node types appear, how they nest) is still too close to the original. "
        "This means the previous attempt changed labels but not the tree shape — "
        "function call patterns, loop nesting, if-else depth, and recursion structure "
        "must all differ. Use the algorithm substitution in the instructions above; "
        "do NOT produce another variant that has the same skeletal shape."
    ),
    "embedding": (
        "SEMANTIC SIMILARITY (embedding) is too high ({score:.2f}): the code still "
        "expresses the same algorithm at the semantic level. This detector measures "
        "conceptual equivalence, not syntax — it stays high when the same data "
        "structures, the same traversal order, and the same computation patterns are used. "
        "To lower it you must express the answer using a genuinely different algorithmic "
        "approach: substitute the algorithm entirely (e.g. BFS for DFS, insertion sort "
        "for bubble sort, 1-D DP for 2-D DP) not just rename it."
    ),
    "fingerprint_jaccard": (
        "SUBTREE FINGERPRINT JACCARD is too high ({score:.2f}): the set of subtree "
        "shapes that appear in the code is too similar. Every unique statement pattern "
        "(e.g. 'while-not-empty pop-process-append' or 'for-range-augassign') that "
        "exists in the original should be replaced with a structurally different idiom."
    ),
}


def _ast_fingerprint(node_frequencies: dict) -> str:
    top = sorted(node_frequencies.items(), key=lambda kv: -kv[1])[:_TOP_NODE_TYPES]
    return ", ".join(f"{t}={c}" for t, c in top)


def _weakest_detector(feedback: dict) -> tuple[str, float]:
    """Return (detector_name, score) for the metric with the highest raw score.

    This is the thing the LLM needs to reduce most, not the thing that
    contributes most to the fusion formula. AST at 0.5 and embedding at 0.85
    → target embedding, because it's what's highest and most actionable.
    """
    candidates = {
        "token": feedback.get("token_similarity", 0.0),
        "ast": feedback.get("ast_similarity", 0.0),
        "embedding": feedback.get("embedding_similarity", 0.0),
        "fingerprint_jaccard": feedback.get("fingerprint_jaccard", 0.0),
    }
    name = max(candidates, key=candidates.__getitem__)
    return name, candidates[name]


def _specific_failure_reason(feedback: dict, strategy_names: list[str]) -> str:
    weak, score = _weakest_detector(feedback)
    template = _DETECTOR_EXPLANATIONS.get(weak, "The previous score was still too high.")
    reason = template.format(score=score)

    if strategy_names:
        strats = ", ".join(strategy_names)
        reason += (
            f"\n\nThe following strategies were applied in the previous attempt but were "
            f"insufficient: [{strats}]. This time you must go further — either apply the "
            f"same strategy MORE completely (no residual original patterns), OR switch to a "
            f"different algorithmic approach entirely."
        )
    return reason


def _feedback_block(feedback: dict | None) -> str:
    if feedback is None:
        return ""

    reason = _specific_failure_reason(
        feedback,
        feedback.get("strategies_used", []),
    )
    weak, _ = _weakest_detector(feedback)

    return f"""

PREVIOUS ATTEMPT REJECTED (score {feedback['score']:.4f} ≥ 0.30 threshold).
Here is that attempt — do NOT just lightly edit it, you must rethink the approach:

{feedback['previous_code']}

Root cause of failure:
{reason}

Primary metric to target this time: {weak.upper().replace('_', ' ')}
"""


def build_prompt(code: str, language: str, plan: dict, feedback: dict | None = None) -> str:
    features = plan["features"]
    instructions = plan["instructions"]
    fingerprint = _ast_fingerprint(plan["node_frequencies"])
    strategies_used = plan.get("matched_strategies", [])

    instructions_block = "\n".join(f"{i + 1}. {ins}" for i, ins in enumerate(instructions))

    # Surface both the strategy/family names and the raw structural motifs
    # so the LLM can see exactly what was detected before reading instructions.
    strategy_note = ""
    if strategies_used:
        names_display = ", ".join(s.replace("_", " ").title() for s in strategies_used)
        motifs_display = ""
        all_motifs: dict = plan.get("motifs", {})
        flat_motifs = [m for ms in all_motifs.values() for m in ms]
        if flat_motifs:
            motifs_display = (
                f"\nDETECTED STRUCTURAL MOTIFS: {', '.join(flat_motifs)}."
            )
        strategy_note = (
            f"\nSELECTED TRANSFORMATION FAMILIES: {names_display}.{motifs_display} "
            f"These were selected because the code matches the motifs above. "
            f"Execute the instructions precisely — partial application is not acceptable."
        )

    return f"""You are a code-restructuring engine inside a plagiarism-defense pipeline. \
Produce a rewrite of the ORIGINAL {language} code below that a plagiarism detector would \
NOT flag as structurally derived from it, while producing IDENTICAL output for all inputs.

STATIC ANALYSIS OF THE ORIGINAL:
- functions: {features['functions']}  loops: {features['loops']}  if-statements: {features['ifs']}
- contains recursion: {features['recursion']}  total AST nodes: {features['node_count']}
- dominant AST node types: {fingerprint}
{strategy_note}

REQUIRED TRANSFORMATIONS (apply ALL that are relevant):
{instructions_block}
{_feedback_block(feedback)}
HARD CONSTRAINTS:
- Produce IDENTICAL stdout and return code to the original for every possible input.
- Same or better algorithmic complexity (no O(n²) → O(n³) regressions).
- No comments explaining the rewrite. No markdown fences. Return ONLY source code.

ORIGINAL {language.upper()} CODE:
{code}
"""
