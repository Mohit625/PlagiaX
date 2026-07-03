"""Rewrite Strategy Library.

Concrete algorithm-level transformation strategies selected by the planner based
on structural code patterns. Strategies go far beyond variable renaming and
loop-type conversion — they target the algorithmic shape itself, which is what
drives AST and embedding similarity scores down.

Each Strategy has three responsibilities:
  matches()     — detect whether this transformation is applicable to the code
  instruction() — produce the prompt fragment that tells the LLM exactly what to do
  priority      — float in [0,1]; higher = try this strategy first when multiple match

The planner selects all matching strategies, ranks them by priority, and builds
the final prompt from the top-k instructions. The retry loop cycles through
different strategy subsets on each attempt so successive retries aren't just
hotter repetitions of the same instructions.
"""
from __future__ import annotations

import re

# ─── Base class ───────────────────────────────────────────────────────────────

class Strategy:
    name: str = ""
    priority: float = 0.5

    def matches(self, code: str, language: str, features: dict, freq: dict) -> bool:
        return False

    def instruction(self, code: str, language: str, features: dict) -> str:
        return ""

    def __repr__(self) -> str:
        return f"<Strategy {self.name}>"


# ─── Pattern helpers ──────────────────────────────────────────────────────────

def _has_queue_bfs(code: str) -> bool:
    return bool(re.search(r"deque|queue|Queue|popleft|push\b.*queue", code, re.IGNORECASE))

def _has_stack_dfs(code: str) -> bool:
    return bool(re.search(r"stack|\.append.*pop\b|push_back.*pop_back", code, re.IGNORECASE))

def _has_2d_dp(code: str, language: str) -> bool:
    if language == "python":
        return bool(re.search(r"\[\s*\[.*\].*for.*range|dp\[.*\]\[.*\]", code))
    return bool(re.search(r"vector<vector|dp\[.*\]\[.*\]|\[\w+\]\[\w+\]", code))

def _has_nested_loops(code: str) -> bool:
    return code.count("for") >= 2 or code.count("while") >= 2 or \
           (code.count("for") >= 1 and code.count("while") >= 1)

def _has_comparison_swap(code: str) -> bool:
    return bool(re.search(r"(swap|\.swap|<.*>.*swap|\[j\].*\[j\+1\]|arr\[j\])", code))

def _has_accumulator_loop(code: str) -> bool:
    return bool(re.search(r"(total|result|acc|sum)\s*[\+\-\*]=|\+=\s*\w+\(", code))


def _has_true_self_recursion(code: str, language: str) -> bool:
    """Verify a function actually calls itself from within its own body,
    not just that a function is called from module-level code."""
    if language == "python":
        import ast as _ast
        try:
            tree = _ast.parse(code)
        except SyntaxError:
            return False
        for fn in _ast.walk(tree):
            if not isinstance(fn, (_ast.FunctionDef, _ast.AsyncFunctionDef)):
                continue
            fn_name = fn.name
            for node in _ast.walk(fn):
                if isinstance(node, _ast.Call) and isinstance(node.func, _ast.Name) and node.func.id == fn_name:
                    return True
        return False
    # For C++: use the existing regex-based features dict (features["recursion"] is accurate for C++ via tree-sitter)
    return bool(re.search(
        r"(\w+)\s*\([^)]*\)\s*\{[^}]*\1\s*\(",  # crude: fn_name { ... fn_name(
        code, re.DOTALL
    ))

def _has_graph_adjacency(code: str) -> bool:
    return bool(re.search(r"(graph|adj|neighbors|edges)\[", code, re.IGNORECASE))

def _has_dict_memo(code: str) -> bool:
    return bool(re.search(r"(memo|cache|dp)\s*=\s*\{|if.*in\s+(memo|cache|dp)", code))

def _has_visited_set(code: str) -> bool:
    return bool(re.search(r"visited\s*=\s*\[|visited\s*=\s*\{|visited\[|\.add\(.*\)|visited\.count", code))

def _has_sorting_pattern(code: str) -> bool:
    return bool(re.search(
        r"(bubble|selection|insertion|quick|merge).*sort|sort.*bubble|"
        r"for.*i.*range.*for.*j.*range.*if.*arr\[",
        code, re.IGNORECASE
    ))


# ─── Strategies ───────────────────────────────────────────────────────────────

class BFSToIterativeDFS(Strategy):
    """Replace BFS (queue-based level traversal) with iterative DFS (stack-based).

    BFS and DFS are both O(V+E) but produce completely different AST shapes:
    queue vs stack, different traversal order, different result interpretation.
    """
    name = "bfs_to_iterative_dfs"
    priority = 0.95

    def matches(self, code, language, features, freq):
        return _has_queue_bfs(code) and _has_graph_adjacency(code)

    def instruction(self, code, language, features):
        return (
            "ALGORITHM SUBSTITUTION — BFS → Iterative DFS: The original uses a queue for "
            "breadth-first traversal. Replace it with a stack-based iterative depth-first "
            "search. Use a stack (list.append/pop in Python; vector push_back/pop_back in C++) "
            "instead of deque/queue. DFS and BFS are both O(V+E) but have completely different "
            "control-flow patterns and node-visit orders — this change fundamentally restructures "
            "the AST shape. Adapt the result computation to the DFS traversal order."
        )


class DFSToIterativeBFS(Strategy):
    """Replace iterative DFS or recursive DFS with BFS queue traversal."""
    name = "dfs_to_bfs"
    priority = 0.90

    def matches(self, code, language, features, freq):
        return _has_graph_adjacency(code) and not _has_queue_bfs(code) and \
               (_has_stack_dfs(code) or features.get("recursion"))

    def instruction(self, code, language, features):
        return (
            "ALGORITHM SUBSTITUTION — DFS → BFS: The original uses recursive or stack-based "
            "depth-first search. Replace it with a queue-based breadth-first search. "
            "Use collections.deque (Python) or std::queue (C++) with a while-not-empty loop. "
            "This fundamentally changes the traversal pattern and AST shape."
        )


class TwoDDPToOneDDP(Strategy):
    """Compress 2-D DP table to a 1-D rolling array where the recurrence allows it.

    Knapsack 0/1 and LCS can both be solved with a 1-D DP array iterated in
    reverse. The AST changes completely: no nested row-allocation, different
    indexing pattern, different loop structure.
    """
    name = "2d_dp_to_1d_dp"
    priority = 0.95

    def matches(self, code, language, features, freq):
        return _has_2d_dp(code, language) and _has_nested_loops(code)

    def instruction(self, code, language, features):
        return (
            "ALGORITHM RESTRUCTURING — 2-D DP → 1-D Space-Optimised DP: The original uses a "
            "2-D DP table (dp[i][j]). Compress it to a single 1-D array (dp[j]) by iterating "
            "the outer dimension in-place. For 0/1 Knapsack this requires iterating the weight "
            "dimension in reverse (for j from capacity down to weight) to avoid using an item "
            "twice. For LCS this requires storing only the previous row. This eliminates the "
            "2-D allocation, changes the indexing pattern, and produces a completely different "
            "loop structure and AST shape."
        )


class RecursiveDPToIterativeTabulation(Strategy):
    """Top-down memoized recursion → bottom-up iterative DP table."""
    name = "recursive_dp_to_iterative_tabulation"
    priority = 0.93

    def matches(self, code, language, features, freq):
        return _has_true_self_recursion(code, language) and _has_dict_memo(code)

    def instruction(self, code, language, features):
        return (
            "ALGORITHM RESTRUCTURING — Top-down Memoisation → Bottom-up Tabulation: "
            "The original uses a recursive function with a memo dict/cache. Replace it with a "
            "bottom-up iterative approach: allocate a table (list or array), fill it in a "
            "deterministic order (e.g., for Fibonacci: dp = [0,1]; for i in range(2, n+1): "
            "dp.append(dp[-1]+dp[-2])). Eliminate the memo dict entirely. This removes the "
            "recursive call pattern, changes the AST structure from a call tree to a loop, and "
            "fundamentally restructures the data flow."
        )


class IterativeTabulationToRecursiveMemo(Strategy):
    """Bottom-up iterative DP → top-down memoized recursion.

    Useful when the original is already iterative — the reverse direction.
    """
    name = "iterative_tabulation_to_recursive_memo"
    priority = 0.85

    def matches(self, code, language, features, freq):
        return (not features.get("recursion")) and _has_2d_dp(code, language) and _has_nested_loops(code)

    def instruction(self, code, language, features):
        return (
            "ALGORITHM RESTRUCTURING — Bottom-up Tabulation → Top-down Memoised Recursion: "
            "The original fills a DP table iteratively with nested for-loops. Rewrite it as a "
            "recursive function with a memo dict (@functools.lru_cache in Python, or unordered_map "
            "in C++). The function should call itself with sub-problem parameters and cache results "
            "before returning. This eliminates the outer loop and 2-D table, replacing them with "
            "a recursive call tree — a completely different AST shape."
        )


class BubbleSortToInsertionSort(Strategy):
    """Replace bubble sort (nested loops + swap) with insertion sort (shift-based insert).

    Both are O(n²) average-case but the inner loop direction and operation differ.
    """
    name = "bubble_sort_to_insertion_sort"
    priority = 0.96

    def matches(self, code, language, features, freq):
        return _has_nested_loops(code) and _has_comparison_swap(code) and _has_sorting_pattern(code)

    def instruction(self, code, language, features):
        return (
            "ALGORITHM SUBSTITUTION — Bubble/Selection Sort → Insertion Sort: "
            "The original uses a sorting algorithm with nested loops and element swaps. "
            "Replace it with insertion sort: iterate from left to right, for each element "
            "shift all larger elements one position right, then insert the current element "
            "into its correct position. Insertion sort is also O(n²) but uses element-shifting "
            "instead of swapping, has a different inner loop direction and exit condition — "
            "producing a completely different AST shape."
        )


class UnionFindConnectedComponents(Strategy):
    """Replace DFS/BFS connected-components counting with Union-Find (disjoint-set)."""
    name = "union_find_connected_components"
    priority = 0.88

    def matches(self, code, language, features, freq):
        return _has_graph_adjacency(code) and _has_visited_set(code) and not _has_queue_bfs(code)

    def instruction(self, code, language, features):
        return (
            "ALGORITHM SUBSTITUTION — DFS Connected Components → Union-Find: "
            "The original counts connected components using DFS/BFS with a visited array. "
            "Replace it with a Union-Find (Disjoint Set Union) data structure: implement "
            "find(x) with path compression and union(a, b) by rank/size. Then iterate all "
            "edges calling union(); the number of distinct roots is the component count. "
            "This completely eliminates the recursive/stack traversal pattern, replacing it "
            "with array-based parent pointers — a fundamentally different algorithm and AST."
        )


class LoopAccumulationToFunctional(Strategy):
    """Replace imperative accumulator loops with functional builtins.

    sum(f(x) for x in range(n)) replaces a for-loop with +=, and has a very
    different AST (Call → GeneratorExp vs For → AugAssign).
    """
    name = "loop_accumulation_to_functional"
    priority = 0.80

    def matches(self, code, language, features, freq):
        return _has_accumulator_loop(code) and language == "python" and features.get("loops", 0) > 0

    def instruction(self, code, language, features):
        return (
            "FUNCTIONAL REWRITE — Accumulator Loop → sum()/reduce(): "
            "The original uses a running accumulator variable updated inside a for-loop "
            "(total += f(i) style). Replace it with Python's functional builtins: "
            "sum(f(i) for i in range(n)), or functools.reduce(operator.mul, iterable, 1) "
            "for multiplicative accumulation. For complex cases use a generator expression. "
            "This eliminates the For node and AugAssign from the AST, replacing them with "
            "a Call containing a GeneratorExp — a completely different structural pattern."
        )


class ClassEncapsulation(Strategy):
    """Wrap free functions in a class with state to change the call graph shape."""
    name = "class_encapsulation"
    priority = 0.70

    def matches(self, code, language, features, freq):
        return features.get("functions", 0) >= 1 and features.get("functions", 0) <= 4

    def instruction(self, code, language, features):
        lang = "Python" if language == "python" else "C++"
        return (
            f"CLASS ENCAPSULATION ({lang}): Wrap the core logic inside a class. "
            f"{'Define a class with __init__ storing parameters and a solve()/run() method that performs the computation. Replace free-function calls with method calls on an instance.' if language == 'python' else 'Define a class with member variables and a solve() method. Move the algorithm into the class body. Create an instance in main() and call solve().'} "
            "This changes the call graph from free functions to method dispatch, and "
            "changes the AST shape significantly (ClassDef/class-definition node wraps "
            "the existing FunctionDef nodes, method calls replace direct calls)."
        )


class RecursionToIterationExplicitStack(Strategy):
    """General recursion → explicit stack iteration for non-DP recursive functions."""
    name = "recursion_to_explicit_stack"
    priority = 0.88

    def matches(self, code, language, features, freq):
        return (
            _has_true_self_recursion(code, language)
            and not _has_dict_memo(code)
            and not _has_graph_adjacency(code)
        )

    def instruction(self, code, language, features):
        return (
            "RECURSION → EXPLICIT STACK ITERATION (mandatory): "
            "The function calls itself recursively. Rewrite it using an explicit stack data "
            "structure to simulate the call frames. Push the initial arguments onto the stack. "
            "In a while-not-empty loop, pop the top frame, process it, and push sub-problems. "
            "For functions that return a value (like factorial/fibonacci), use a results "
            "accumulator list that is post-processed after the loop. "
            "The recursive call pattern MUST NOT appear in the result — every recursive call "
            "must be replaced by a stack.append() or stack.push_back()."
        )


class DataStructureSwap(Strategy):
    """Substitute one container for a behaviorally-equivalent alternative."""
    name = "data_structure_swap"
    priority = 0.65

    def matches(self, code, language, features, freq):
        return True  # always applicable as a supplementary strategy

    def instruction(self, code, language, features):
        if language == "python":
            return (
                "DATA STRUCTURE SUBSTITUTION: Replace at least one container with a "
                "behavior-equivalent alternative from the standard library: "
                "list → collections.deque (for queue/stack operations), "
                "dict → collections.defaultdict or collections.Counter (for counting/grouping), "
                "list-of-lists → numpy array or array.array (for numeric DP tables). "
                "Choose whichever substitution fits the usage pattern."
            )
        return (
            "DATA STRUCTURE SUBSTITUTION: Replace at least one container with a "
            "behavior-equivalent STL alternative: "
            "vector → deque (for front-insertion heavy usage), "
            "map → unordered_map (for hash-based lookup), "
            "set → unordered_set, stack → explicit vector with push_back/pop_back. "
            "Choose whichever fits the access pattern in the existing code."
        )


# ─── Registry ──────────────────────────────────────────────────────────────────

ALL_STRATEGIES: list[Strategy] = [
    BFSToIterativeDFS(),
    DFSToIterativeBFS(),
    TwoDDPToOneDDP(),
    RecursiveDPToIterativeTabulation(),
    IterativeTabulationToRecursiveMemo(),
    BubbleSortToInsertionSort(),
    UnionFindConnectedComponents(),
    LoopAccumulationToFunctional(),
    ClassEncapsulation(),
    RecursionToIterationExplicitStack(),
    DataStructureSwap(),
]


def select_strategies(code: str, language: str, features: dict, freq: dict) -> list[Strategy]:
    """Return all matching strategies, sorted by priority descending."""
    from app.detectors.ast_similarity import node_type_frequencies
    matched = [s for s in ALL_STRATEGIES if s.matches(code, language, features, freq)]
    return sorted(matched, key=lambda s: -s.priority)
