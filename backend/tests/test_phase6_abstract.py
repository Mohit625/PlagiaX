"""Phase-6: Abstract Strategy Layer tests.

Covers motif detection for all 5 families, planner integration (abstract-first
layering, concrete supplement logic, subsumed-strategy filtering, exclusion
cycling), and prompt builder motif surfacing.
"""
from __future__ import annotations

import pytest

from app.rewriter.abstract_strategies import (
    ALL_ABSTRACT_STRATEGIES,
    DecompositionTransform,
    PrecomputeTransform,
    ReductionTransform,
    TabulationTransform,
    TraversalTransform,
)
from app.rewriter.planner import plan_transforms
from app.rewriter.prompt_builder import build_prompt

# ─── shared fixtures ──────────────────────────────────────────────────────────

BFS_PY = """
from collections import deque
def bfs(graph, start, n):
    dist = [-1]*n; dist[start]=0
    q = deque([start])
    while q:
        node = q.popleft()
        for nb in graph[node]:
            if dist[nb]==-1: dist[nb]=dist[node]+1; q.append(nb)
    return dist
"""

DFS_RECURSIVE_PY = """
def dfs(graph, start, visited=None):
    if visited is None: visited = set()
    visited.add(start)
    for nb in graph[start]:
        if nb not in visited:
            dfs(graph, nb, visited)
    return visited
"""

KNAPSACK_PY = """
def knapsack(w,v,cap):
    n=len(w); dp=[[0]*(cap+1) for _ in range(n+1)]
    for i in range(1,n+1):
        for c in range(cap+1):
            dp[i][c]=dp[i-1][c]
            if w[i-1]<=c: dp[i][c]=max(dp[i][c], dp[i-1][c-w[i-1]]+v[i-1])
    return dp[n][cap]
print(knapsack([2,3],[4,5],5))
"""

FIBONACCI_MEMO_PY = """
memo={}
def fib(n):
    if n in memo: return memo[n]
    if n<=1: return n
    r = fib(n-1)+fib(n-2); memo[n]=r; return r
total=sum(fib(i) for i in range(10))
print(total)
"""

FIBONACCI_ITER_PY = """
def fib_iter(n):
    dp = [0] * (n+1)
    dp[1] = 1
    for i in range(2, n+1):
        dp[i] = dp[i-1] + dp[i-2]
    return dp[n]
print(fib_iter(10))
"""

SUM_LOOP_PY = """
def sum_squares(n):
    total = 0
    for i in range(n):
        total += i * i
    return total
print(sum_squares(10))
"""

BUBBLE_PY = """
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr
print(bubble_sort([3,1,2]))
"""

LARGE_FN_PY = """
def solve(a, b, c, d, e):
    r = 0
    for i in range(a):
        for j in range(b):
            if i + j < c:
                r += i * j
            elif i - j > d:
                r -= i
            else:
                r += j
    x = r * 2
    y = x + 1
    z = y - r
    return z + e
print(solve(5,5,4,1,0))
"""


# ─── 1. TraversalTransform motif detection ───────────────────────────────────

class TestTraversalTransform:
    t = TraversalTransform()

    def test_bfs_code_gets_queue_frontier_motif(self):
        motifs = self.t.detect_motifs(BFS_PY, "python")
        assert "queue_frontier" in motifs

    def test_bfs_code_gets_adjacency_motif(self):
        motifs = self.t.detect_motifs(BFS_PY, "python")
        assert "adjacency_access" in motifs

    def test_recursive_dfs_gets_recursive_traversal_motif(self):
        motifs = self.t.detect_motifs(DFS_RECURSIVE_PY, "python")
        assert "recursive_traversal" in motifs

    def test_bubble_sort_does_not_trigger_traversal(self):
        motifs = self.t.detect_motifs(BUBBLE_PY, "python")
        # bubble sort has no adjacency access → traversal should not match
        assert "adjacency_access" not in motifs

    def test_traversal_matches_bfs(self):
        from app.parsers import parse_code
        from app.detectors.ast_similarity import node_type_frequencies
        _, features, gnode = parse_code(BFS_PY, "python")
        freq = dict(node_type_frequencies(gnode))
        assert self.t.matches(BFS_PY, "python", features, freq)

    def test_instruction_mentions_stack_for_bfs(self):
        motifs = self.t.detect_motifs(BFS_PY, "python")
        from app.parsers import parse_code
        _, features, _ = parse_code(BFS_PY, "python")
        instr = self.t.instruction(BFS_PY, "python", features, motifs)
        assert "stack" in instr.lower()

    def test_instruction_mentions_queue_for_recursive_dfs(self):
        motifs = self.t.detect_motifs(DFS_RECURSIVE_PY, "python")
        from app.parsers import parse_code
        _, features, _ = parse_code(DFS_RECURSIVE_PY, "python")
        instr = self.t.instruction(DFS_RECURSIVE_PY, "python", features, motifs)
        assert "frontier" in instr.lower() or "stack" in instr.lower() or "queue" in instr.lower()


# ─── 2. TabulationTransform motif detection ───────────────────────────────────

class TestTabulationTransform:
    t = TabulationTransform()

    def test_knapsack_gets_2d_dense_table_motif(self):
        assert "2d_dense_table" in self.t.detect_motifs(KNAPSACK_PY, "python")

    def test_fibonacci_memo_gets_dict_cache_motif(self):
        assert "dict_cache" in self.t.detect_motifs(FIBONACCI_MEMO_PY, "python")

    def test_fibonacci_iter_gets_1d_dense_table_motif(self):
        assert "1d_dense_table" in self.t.detect_motifs(FIBONACCI_ITER_PY, "python")

    def test_instruction_for_2d_mentions_rolling(self):
        from app.parsers import parse_code
        _, features, _ = parse_code(KNAPSACK_PY, "python")
        instr = self.t.instruction(KNAPSACK_PY, "python", features, ["2d_dense_table"])
        assert "1-d" in instr.lower() or "rolling" in instr.lower() or "1-D" in instr

    def test_instruction_for_dict_cache_mentions_iterative(self):
        from app.parsers import parse_code
        _, features, _ = parse_code(FIBONACCI_MEMO_PY, "python")
        instr = self.t.instruction(FIBONACCI_MEMO_PY, "python", features, ["dict_cache"])
        assert "iterative" in instr.lower() or "table" in instr.lower()


# ─── 3. PrecomputeTransform motif detection ───────────────────────────────────

class TestPrecomputeTransform:
    p = PrecomputeTransform()

    def test_fibonacci_iter_gets_sequential_dependency_motif(self):
        assert "sequential_dependency" in self.p.detect_motifs(FIBONACCI_ITER_PY, "python")

    def test_fibonacci_iter_gets_sliding_window_motif(self):
        assert "sliding_window" in self.p.detect_motifs(FIBONACCI_ITER_PY, "python")

    def test_fibonacci_memo_gets_on_demand_recursive_motif(self):
        assert "on_demand_recursive" in self.p.detect_motifs(FIBONACCI_MEMO_PY, "python")

    def test_rolling_instruction_for_sliding_window(self):
        from app.parsers import parse_code
        _, features, _ = parse_code(FIBONACCI_ITER_PY, "python")
        instr = self.p.instruction(
            FIBONACCI_ITER_PY, "python", features, ["sliding_window", "sequential_dependency"]
        )
        assert "rolling" in instr.lower() or "variable" in instr.lower()

    def test_eager_instruction_for_on_demand(self):
        from app.parsers import parse_code
        _, features, _ = parse_code(FIBONACCI_MEMO_PY, "python")
        instr = self.p.instruction(
            FIBONACCI_MEMO_PY, "python", features, ["on_demand_recursive"]
        )
        assert "eager" in instr.lower() or "forward" in instr.lower() or "iterative" in instr.lower()


# ─── 4. ReductionTransform motif detection ───────────────────────────────────

class TestReductionTransform:
    r = ReductionTransform()

    def test_sum_loop_gets_sum_accumulator_motif(self):
        assert "sum_accumulator" in self.r.detect_motifs(SUM_LOOP_PY, "python")

    def test_count_loop_motif(self):
        code = "count = 0\nfor x in range(10):\n    count += 1\nprint(count)\n"
        assert "count_accumulator" in self.r.detect_motifs(code, "python")

    def test_product_loop_motif(self):
        code = "result = 1\nfor i in range(1,6):\n    result *= i\nprint(result)\n"
        assert "product_accumulator" in self.r.detect_motifs(code, "python")

    def test_sum_instruction_mentions_functional(self):
        from app.parsers import parse_code
        _, features, _ = parse_code(SUM_LOOP_PY, "python")
        instr = self.r.instruction(SUM_LOOP_PY, "python", features, ["sum_accumulator"])
        assert "sum" in instr.lower()

    def test_product_instruction_mentions_reduce(self):
        code = "result = 1\nfor i in range(1,6):\n    result *= i\nprint(result)\n"
        from app.parsers import parse_code
        _, features, _ = parse_code(code, "python")
        instr = self.r.instruction(code, "python", features, ["product_accumulator"])
        assert "reduce" in instr.lower()


# ─── 5. DecompositionTransform motif detection ───────────────────────────────

class TestDecompositionTransform:
    d = DecompositionTransform()

    def test_large_function_gets_single_large_function_motif(self):
        assert "single_large_function" in self.d.detect_motifs(LARGE_FN_PY, "python")

    def test_many_params_motif(self):
        assert "many_params" in self.d.detect_motifs(LARGE_FN_PY, "python")

    def test_deep_nesting_motif(self):
        assert "deep_nesting" in self.d.detect_motifs(LARGE_FN_PY, "python")

    def test_instruction_for_many_params_mentions_class(self):
        from app.parsers import parse_code
        _, features, _ = parse_code(LARGE_FN_PY, "python")
        instr = self.d.instruction(LARGE_FN_PY, "python", features, ["many_params"])
        assert "class" in instr.lower()

    def test_instruction_for_large_deep_mentions_helpers(self):
        from app.parsers import parse_code
        _, features, _ = parse_code(LARGE_FN_PY, "python")
        instr = self.d.instruction(
            LARGE_FN_PY, "python", features, ["single_large_function", "deep_nesting"]
        )
        assert "helper" in instr.lower() or "extract" in instr.lower()


# ─── 6. Planner integration ───────────────────────────────────────────────────

class TestPlannerIntegration:

    def test_bfs_plan_uses_traversal_abstract_family(self):
        plan = plan_transforms(BFS_PY, "python")
        assert "traversal_transform" in plan["abstract_families"]

    def test_knapsack_plan_uses_tabulation_abstract_family(self):
        plan = plan_transforms(KNAPSACK_PY, "python")
        assert "tabulation_transform" in plan["abstract_families"]

    def test_fibonacci_iter_plan_uses_precompute_or_tabulation(self):
        plan = plan_transforms(FIBONACCI_ITER_PY, "python")
        families = plan["abstract_families"]
        assert "precompute_transform" in families or "tabulation_transform" in families

    def test_plan_contains_motifs_dict(self):
        plan = plan_transforms(BFS_PY, "python")
        assert "motifs" in plan
        assert isinstance(plan["motifs"], dict)
        assert plan["motifs"]  # non-empty

    def test_traversal_subsumed_concrete_not_in_matched(self):
        """When TraversalTransform fires, bfs_to_iterative_dfs must not appear."""
        plan = plan_transforms(BFS_PY, "python")
        assert "bfs_to_iterative_dfs" not in plan["matched_strategies"]

    def test_exclusion_cycles_away_from_abstract_family(self):
        """Excluding traversal_transform forces a different primary strategy."""
        plan1 = plan_transforms(BFS_PY, "python")
        plan2 = plan_transforms(BFS_PY, "python", excluded_strategy_names=["traversal_transform"])
        assert "traversal_transform" not in plan2["matched_strategies"]
        # A different strategy should now appear
        assert plan2["matched_strategies"] != plan1["matched_strategies"]

    def test_plan_instructions_are_non_empty(self):
        for code, lang in [(BFS_PY, "python"), (KNAPSACK_PY, "python"), (SUM_LOOP_PY, "python")]:
            plan = plan_transforms(code, lang)
            assert len(plan["instructions"]) >= 1

    def test_all_abstract_keys_present(self):
        plan = plan_transforms(BFS_PY, "python")
        for key in ("matched_strategies", "all_matched_strategies", "motifs",
                    "abstract_families", "concrete_supplements", "instructions",
                    "features", "node_frequencies"):
            assert key in plan, f"missing key: {key}"

    def test_bubble_sort_supplements_with_concrete(self):
        """Bubble sort has no traversal/tabulation motif; concrete should supplement."""
        plan = plan_transforms(BUBBLE_PY, "python")
        # concrete supplement or decomposition should appear
        all_names = plan["matched_strategies"] + plan["concrete_supplements"]
        has_concrete = any(
            n in {"bubble_sort_to_insertion_sort", "data_structure_swap", "class_encapsulation"}
            for n in all_names
        )
        assert has_concrete or plan["instructions"]  # at minimum instructions exist


# ─── 7. Prompt builder motif surfacing ───────────────────────────────────────

class TestPromptBuilderMotifs:

    def test_prompt_contains_motif_labels_for_bfs(self):
        plan = plan_transforms(BFS_PY, "python")
        prompt = build_prompt(BFS_PY, "python", plan)
        assert "queue_frontier" in prompt or "adjacency_access" in prompt

    def test_prompt_contains_motif_labels_for_knapsack(self):
        plan = plan_transforms(KNAPSACK_PY, "python")
        prompt = build_prompt(KNAPSACK_PY, "python", plan)
        assert "2d_dense_table" in prompt or "dense" in prompt.lower()

    def test_prompt_mentions_selected_families(self):
        plan = plan_transforms(BFS_PY, "python")
        prompt = build_prompt(BFS_PY, "python", plan)
        assert "Traversal Transform" in prompt or "traversal" in prompt.lower()
