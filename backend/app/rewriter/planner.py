"""Transformation Planner — Phase 6 revision.

Phase 6 changes
---------------
Abstract structural families (Phase 6) now sit above concrete algorithm
strategies (Phase 5) in the selection hierarchy:

  1. Run ALL abstract families against the code.
     Each family's detect_motifs() returns structural labels
     ("queue_frontier", "2d_dense_table", etc.) — no algorithm names.

  2. Pick the top-2 abstract families by priority.
     Their motif-aware instructions go first in the prompt.

  3. Determine which concrete Phase-5 strategies are *subsumed* by the
     active abstract families (e.g. TraversalTransform subsumes
     bfs_to_iterative_dfs and dfs_to_bfs, so those are redundant).

  4. Add concrete strategies as supplements only for patterns not already
     covered — at most 1, only when fewer than 2 abstract families fired.

This layered approach lets the planner generalise to unseen algorithms
(via abstract families) while retaining precision for known patterns
(via concrete strategies as a fallback).

Phase-5 behaviour is fully preserved: excluded_strategy_names cycles
through both abstract and concrete names across retry attempts; the
returned plan still contains matched_strategies (now a mix of abstract
family names and concrete supplement names) that the retry loop uses.
"""
from __future__ import annotations

from app.detectors.ast_similarity import node_type_frequencies
from app.parsers import parse_code
from app.rewriter.abstract_strategies import ALL_ABSTRACT_STRATEGIES
from app.rewriter.strategies import select_strategies


def plan_transforms(
    code: str,
    language: str,
    excluded_strategy_names: list[str] | None = None,
) -> dict:
    _, features, gnode = parse_code(code, language)
    frequencies = node_type_frequencies(gnode)
    freq_dict = dict(frequencies)

    excluded = set(excluded_strategy_names or [])

    # ── Phase 6: abstract structural families ──────────────────────────────
    abstract_candidates: list = []
    all_motifs: dict[str, list[str]] = {}

    for family in ALL_ABSTRACT_STRATEGIES:
        if family.name in excluded:
            continue
        motifs = family.detect_motifs(code, language)
        if motifs and family.matches(code, language, features, freq_dict):
            all_motifs[family.name] = motifs
            abstract_candidates.append(family)

    abstract_candidates.sort(key=lambda s: -s.priority)
    top_abstract = abstract_candidates[:2]

    # Concrete strategies subsumed by active abstract families
    subsumed: set[str] = set()
    for fam in top_abstract:
        subsumed |= fam.subsumed_concrete

    # ── Phase 5: concrete strategies as supplements ────────────────────────
    all_concrete = select_strategies(code, language, features, freq_dict)
    available_concrete = [
        s for s in all_concrete
        if s.name not in excluded and s.name not in subsumed
    ]

    # Build instruction list
    instructions: list[str] = []
    matched_strategy_names: list[str] = []
    concrete_supplement_names: list[str] = []

    for family in top_abstract:
        motifs = all_motifs[family.name]
        instructions.append(family.instruction(code, language, features, motifs))
        matched_strategy_names.append(family.name)

    # Supplement with one concrete strategy when abstract coverage < 2
    if len(top_abstract) < 2 and available_concrete:
        s = available_concrete[0]
        instructions.append(s.instruction(code, language, features))
        matched_strategy_names.append(s.name)
        concrete_supplement_names.append(s.name)

    # ── Generic fallback instructions for uncovered patterns ───────────────
    has_algo_instruction = bool(top_abstract) or bool(concrete_supplement_names)
    if not has_algo_instruction:
        if features["recursion"]:
            instructions.append(
                "RECURSION → EXPLICIT STACK ITERATION (mandatory): the function calls itself. "
                "Rewrite using an explicit stack; the recursive call pattern must not appear."
            )
        elif features["loops"] > 0:
            instructions.append(
                "ITERATION → RECURSION: convert the main loop to a recursive function "
                "with a base case, reducing by the same step as the loop increment."
            )

    # Decomposition supplement when DecompositionTransform wasn't selected
    # and the code has few functions
    decomp_active = any(f.name == "decomposition_transform" for f in top_abstract)
    if not decomp_active and features.get("functions", 0) <= 2:
        instructions.append(
            f"FUNCTION DECOMPOSITION: the original defines only {features['functions']} "
            "function(s). Split the logic into ≥2 additional smaller functions "
            "(input handling, core computation, output) so the call graph differs."
        )

    # Data structure swap when not covered by any active abstract family
    abstract_covers_ds = any(
        f.name in {"traversal_transform", "tabulation_transform"}
        for f in top_abstract
    )
    if not abstract_covers_ds and "data_structure_swap" not in concrete_supplement_names:
        instructions.append(
            "DATA STRUCTURES: substitute at least one container for a behaviour-equivalent "
            "alternative (list↔deque, dict↔defaultdict in Python; vector↔deque, "
            "map↔unordered_map in C++)."
        )

    return {
        "features": features,
        "node_frequencies": freq_dict,
        "instructions": instructions,
        "matched_strategies": matched_strategy_names,
        "all_matched_strategies": (
            [f.name for f in abstract_candidates]
            + [s.name for s in all_concrete]
        ),
        "motifs": all_motifs,
        "abstract_families": [f.name for f in top_abstract],
        "concrete_supplements": concrete_supplement_names,
    }
