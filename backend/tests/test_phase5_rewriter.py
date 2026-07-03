"""Phase-5: Rewrite Quality Engine tests.

Covers strategy detection, planner output, prompt building,
retry analytics, and the analytics API endpoint.
"""
from pathlib import Path
import pytest

from app.rewriter.strategies import select_strategies, ALL_STRATEGIES
from app.rewriter.planner import plan_transforms
from app.rewriter.prompt_builder import build_prompt, _weakest_detector
from app.rewriter.retry import _compute_analytics
from app.parsers import parse_code

SAMPLES = Path(__file__).parent / "samples"


def feats_and_freq(code, lang):
    from app.detectors.ast_similarity import node_type_frequencies
    _, features, gnode = parse_code(code, lang)
    return features, dict(node_type_frequencies(gnode))


# ─── Strategy detection ───────────────────────────────────────────────────────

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

FIBONACCI_MEMO_PY = """
memo={}
def fib(n):
    if n in memo: return memo[n]
    if n<=1: return n
    r = fib(n-1)+fib(n-2); memo[n]=r; return r
total=sum(fib(i) for i in range(10))
print(total)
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


def test_bubble_sort_strategy_detected():
    f, fr = feats_and_freq(BUBBLE_PY, "python")
    strats = select_strategies(BUBBLE_PY, "python", f, fr)
    names = [s.name for s in strats]
    assert "bubble_sort_to_insertion_sort" in names, f"got {names}"


def test_bubble_sort_no_false_recursion_strategy():
    f, fr = feats_and_freq(BUBBLE_PY, "python")
    strats = select_strategies(BUBBLE_PY, "python", f, fr)
    names = [s.name for s in strats]
    assert "recursion_to_explicit_stack" not in names


def test_bfs_strategy_detected():
    f, fr = feats_and_freq(BFS_PY, "python")
    strats = select_strategies(BFS_PY, "python", f, fr)
    assert any(s.name == "bfs_to_iterative_dfs" for s in strats)


def test_fibonacci_memo_strategy_detected():
    f, fr = feats_and_freq(FIBONACCI_MEMO_PY, "python")
    strats = select_strategies(FIBONACCI_MEMO_PY, "python", f, fr)
    names = [s.name for s in strats]
    assert "recursive_dp_to_iterative_tabulation" in names


def test_knapsack_2d_dp_strategy_detected():
    f, fr = feats_and_freq(KNAPSACK_PY, "python")
    strats = select_strategies(KNAPSACK_PY, "python", f, fr)
    names = [s.name for s in strats]
    assert "2d_dp_to_1d_dp" in names


# ─── Planner ──────────────────────────────────────────────────────────────────

def test_planner_returns_expected_keys():
    plan = plan_transforms(BUBBLE_PY, "python")
    assert "instructions" in plan
    assert "matched_strategies" in plan
    assert "all_matched_strategies" in plan
    assert "features" in plan
    assert "node_frequencies" in plan


def test_planner_includes_bubble_sort_strategy():
    # Phase 6: abstract families come first; bubble_sort_to_insertion_sort
    # appears as a concrete supplement (somewhere in matched_strategies).
    plan = plan_transforms(BUBBLE_PY, "python")
    strats = plan["matched_strategies"]
    assert len(strats) > 0
    assert "bubble_sort_to_insertion_sort" in strats


def test_planner_excludes_strategies_when_asked():
    plan = plan_transforms(FIBONACCI_MEMO_PY, "python",
                           excluded_strategy_names=["recursive_dp_to_iterative_tabulation"])
    assert "recursive_dp_to_iterative_tabulation" not in plan["matched_strategies"]


def test_planner_instructions_are_concrete_not_generic_for_bfs():
    plan = plan_transforms(BFS_PY, "python")
    first_instruction = plan["instructions"][0]
    assert "stack" in first_instruction.lower() or "depth-first" in first_instruction.lower()


# ─── Prompt builder ───────────────────────────────────────────────────────────

def test_weakest_detector_identifies_ast_when_highest():
    feedback = {"token_similarity": 0.3, "ast_similarity": 0.75,
                "embedding_similarity": 0.5, "fingerprint_jaccard": 0.6}
    det, score = _weakest_detector(feedback)
    assert det == "ast"
    assert score == pytest.approx(0.75)


def test_weakest_detector_identifies_embedding_when_highest():
    feedback = {"token_similarity": 0.3, "ast_similarity": 0.4,
                "embedding_similarity": 0.85, "fingerprint_jaccard": 0.3}
    det, score = _weakest_detector(feedback)
    assert det == "embedding"


def test_build_prompt_contains_strategy_names():
    plan = plan_transforms(BUBBLE_PY, "python")
    prompt = build_prompt(BUBBLE_PY, "python", plan)
    assert "Bubble" in prompt or "Insertion" in prompt


def test_build_prompt_with_feedback_includes_root_cause():
    plan = plan_transforms(BUBBLE_PY, "python")
    feedback = {
        "score": 0.73,
        "token_similarity": 0.44,
        "ast_similarity": 0.58,
        "fingerprint_jaccard": 0.45,
        "tree_edit_similarity": 0.40,
        "embedding_similarity": 0.60,
        "strategies_used": ["bubble_sort_to_insertion_sort"],
        "previous_code": BUBBLE_PY,
    }
    prompt = build_prompt(BUBBLE_PY, "python", plan, feedback=feedback)
    assert "PREVIOUS ATTEMPT REJECTED" in prompt
    assert "0.73" in prompt
    assert "bubble_sort_to_insertion_sort" in prompt


# ─── Retry analytics ──────────────────────────────────────────────────────────

def test_compute_analytics_empty():
    result = _compute_analytics([])
    assert result == {}


def test_compute_analytics_compile_rate():
    attempts = [
        {"attempt": 1, "compiled": True, "outputs_match": True, "plagiarism_score": 0.70},
        {"attempt": 2, "compiled": True, "outputs_match": False},
        {"attempt": 3, "compiled": False, "outputs_match": False},
    ]
    analytics = _compute_analytics(attempts)
    assert analytics["total_attempts"] == 3
    assert analytics["compile_rate"] == pytest.approx(2 / 3, abs=1e-3)
    assert analytics["validation_rate"] == pytest.approx(1 / 3, abs=1e-3)


def test_compute_analytics_below_threshold():
    attempts = [
        {"attempt": 1, "compiled": True, "outputs_match": True, "plagiarism_score": 0.70},
        {"attempt": 2, "compiled": True, "outputs_match": True, "plagiarism_score": 0.25},
    ]
    analytics = _compute_analytics(attempts)
    assert analytics["below_threshold_rate"] == pytest.approx(0.5, abs=1e-3)


# ─── API endpoint ─────────────────────────────────────────────────────────────

def test_analytics_endpoint_returns_200(client):
    resp = client.get("/rewrite/analytics")
    assert resp.status_code == 200
    body = resp.json()
    assert "total_rewrite_jobs" in body
    assert "compile_rate" in body
    assert "success_rate" in body
    assert "strategy_usage" in body


def test_rewrite_response_includes_analytics(client):
    resp = client.post(
        "/rewrite",
        json={
            "source": {
                "code": "def f(n):\n    return n * 2\nprint(f(5))",
                "language": "python",
            },
            "use_llm": False,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "analytics" in body
    if body["analytics"]:
        assert "compile_rate" in body["analytics"]
        assert "validation_rate" in body["analytics"]
