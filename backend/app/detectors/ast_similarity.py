"""Engine 5 — AST Similarity Engine.

Compares the language-agnostic GNode structural trees (see
parsers/generic_tree.py) using two complementary metrics:

1. Node-type frequency cosine similarity — robust to reordering, cheap.
2. Subtree fingerprint Jaccard similarity ("subtree matching") — hashes
   every subtree's shape and compares the multisets, which catches
   variable renaming, reformatting and reordering of sibling statements.

A bounded ordered tree-edit-distance is added on top when both trees are
small enough to make the O(n*m) recursive comparison cheap; for larger
trees it's skipped and the two metrics above carry the score.
"""
from __future__ import annotations

import math
from collections import Counter

from app.parsers.generic_tree import GNode

TED_NODE_LIMIT = 250


def node_type_frequencies(node: GNode, counter: Counter | None = None) -> Counter:
    if counter is None:
        counter = Counter()
    counter[node.type] += 1
    for child in node.children:
        node_type_frequencies(child, counter)
    return counter


def frequency_cosine(a: GNode, b: GNode) -> float:
    freq_a, freq_b = node_type_frequencies(a), node_type_frequencies(b)
    shared = set(freq_a) & set(freq_b)
    dot = sum(freq_a[t] * freq_b[t] for t in shared)
    norm_a = math.sqrt(sum(v * v for v in freq_a.values()))
    norm_b = math.sqrt(sum(v * v for v in freq_b.values()))
    if norm_a == 0 or norm_b == 0:
        return 1.0 if norm_a == norm_b else 0.0
    return dot / (norm_a * norm_b)


def subtree_fingerprints(node: GNode, out: list[str] | None = None) -> list[str]:
    if out is None:
        out = []
    child_fps = []
    for c in node.children:
        sub = subtree_fingerprints(c, out)
        child_fps.append(sub[-1])
    fp = node.type + "(" + ",".join(child_fps) + ")"
    out.append(fp)
    return out


def fingerprint_jaccard(a: GNode, b: GNode) -> float:
    fps_a, fps_b = Counter(subtree_fingerprints(a)), Counter(subtree_fingerprints(b))
    set_a, set_b = set(fps_a), set(fps_b)
    if not set_a and not set_b:
        return 1.0
    union = set_a | set_b
    if not union:
        return 0.0
    return len(set_a & set_b) / len(union)


def _tree_edit_distance(a: GNode, b: GNode) -> int:
    memo: dict[tuple[int, int], int] = {}

    def ted(na: GNode, nb: GNode) -> int:
        key = (id(na), id(nb))
        if key in memo:
            return memo[key]
        relabel_cost = 0 if na.type == nb.type else 1
        result = relabel_cost + _seq_edit_distance(na.children, nb.children, ted)
        memo[key] = result
        return result

    return ted(a, b)


def _seq_edit_distance(seq_a: list[GNode], seq_b: list[GNode], pairwise_cost) -> int:
    """Sequence edit distance over child lists, where deleting/inserting a
    child costs the full size of the subtree it roots (every node in it has
    to go), not a flat 1. A flat 1 would let an attacker bury an entire extra
    function (dozens of nodes) for the price of one edit, which is exactly
    the kind of restructuring an LLM rewrite produces — so undercounting it
    here would make the detector trivially evadable.
    """
    n, m = len(seq_a), len(seq_b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        dp[i][0] = dp[i - 1][0] + seq_a[i - 1].node_count()
    for j in range(1, m + 1):
        dp[0][j] = dp[0][j - 1] + seq_b[j - 1].node_count()
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sub_cost = pairwise_cost(seq_a[i - 1], seq_b[j - 1])
            dp[i][j] = min(
                dp[i - 1][j] + seq_a[i - 1].node_count(),
                dp[i][j - 1] + seq_b[j - 1].node_count(),
                dp[i - 1][j - 1] + sub_cost,
            )
    return dp[n][m]


def bounded_tree_edit_similarity(a: GNode, b: GNode) -> float | None:
    if a.node_count() > TED_NODE_LIMIT or b.node_count() > TED_NODE_LIMIT:
        return None
    distance = _tree_edit_distance(a, b)
    max_size = max(a.node_count(), b.node_count())
    if max_size == 0:
        return 1.0
    return max(0.0, 1.0 - distance / max_size)


_COMPONENT_WEIGHTS = {"frequency_cosine": 0.15, "fingerprint_jaccard": 0.35, "tree_edit_similarity": 0.50}


def ast_similarity(tree_a: GNode, tree_b: GNode) -> dict:
    freq_cos = frequency_cosine(tree_a, tree_b)
    fp_jac = fingerprint_jaccard(tree_a, tree_b)
    ted_sim = bounded_tree_edit_similarity(tree_a, tree_b)

    # frequency_cosine is the weakest signal of the three: it's a flat bag of
    # node-type counts with no hierarchy or order, so any two normal programs
    # in the same language sit close to 1.0 on it regardless of how
    # differently they're shaped. Weighting it equally with the two metrics
    # that actually encode tree shape would put a high floor under
    # ast_similarity that no amount of real restructuring could get under.
    present = {"frequency_cosine": freq_cos, "fingerprint_jaccard": fp_jac}
    if ted_sim is not None:
        present["tree_edit_similarity"] = ted_sim
    weight_sum = sum(_COMPONENT_WEIGHTS[k] for k in present)
    score = sum(_COMPONENT_WEIGHTS[k] * v for k, v in present.items()) / weight_sum

    return {
        "ast_similarity": round(score, 4),
        "frequency_cosine": round(freq_cos, 4),
        "fingerprint_jaccard": round(fp_jac, 4),
        "tree_edit_similarity": round(ted_sim, 4) if ted_sim is not None else None,
        "nodes_a": tree_a.node_count(),
        "nodes_b": tree_b.node_count(),
    }
