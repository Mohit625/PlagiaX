"""Abstract Strategy Library — Phase 6.

Moves from memorized algorithm labels (bfs_to_dfs, bubble_to_insertion) to
structural transformation *families* that generalise to unseen algorithms.

Each AbstractStrategy operates in three steps:

  detect_motifs(code, language) → list[str]
      Identifies which structural motifs are present in the code.
      Motifs are purely structural labels: "queue_frontier", "2d_dense_table",
      "sum_accumulator" — not algorithm names like "BFS" or "Knapsack".

  matches(code, language, features, freq) → bool
      Returns True if detect_motifs() is non-empty (at least one motif found).

  instruction(code, language, features, motifs) → str
      Produces the LLM instruction conditioned on which specific motifs were
      detected.  The instruction describes structural changes, never algorithm
      names, so the LLM generalises to unseen code rather than pattern-matching
      on trained keywords.

Planner integration
-------------------
The planner selects the top-2 abstract families by priority, generates their
motif-aware instructions, then supplements with Phase-5 concrete strategies
only for patterns NOT already covered by an active abstract family.  The
`subsumed_concrete` set on each family tells the planner which concrete
strategy names are redundant once that family fires.
"""
from __future__ import annotations

import ast as _pyast
import re


# ─── helpers ──────────────────────────────────────────────────────────────────

def _max_indent_depth(code: str) -> int:
    max_depth = 0
    for line in code.splitlines():
        stripped = line.lstrip()
        if not stripped or stripped.startswith("#"):
            continue
        leading = len(line) - len(stripped)
        depth = (leading // 4) + line[:leading].count("\t")
        max_depth = max(max_depth, depth)
    return max_depth


def _longest_function_lines(code: str, language: str) -> int:
    if language == "python":
        try:
            tree = _pyast.parse(code)
        except SyntaxError:
            return 0
        longest = 0
        for node in _pyast.walk(tree):
            if isinstance(node, (_pyast.FunctionDef, _pyast.AsyncFunctionDef)):
                start = node.lineno
                end = max(
                    (n.lineno for n in _pyast.walk(node) if hasattr(n, "lineno")),
                    default=start,
                )
                longest = max(longest, end - start)
        return longest
    # C++: rough brace-counting estimate
    depth, in_fn, fn_start, longest = 0, False, 0, 0
    for i, line in enumerate(code.splitlines()):
        for ch in line:
            if ch == "{":
                if depth == 0:
                    in_fn, fn_start = True, i
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0 and in_fn:
                    longest = max(longest, i - fn_start)
                    in_fn = False
    return longest


def _max_param_count(code: str, language: str) -> int:
    if language == "python":
        try:
            tree = _pyast.parse(code)
        except SyntaxError:
            return 0
        counts = []
        for node in _pyast.walk(tree):
            if isinstance(node, (_pyast.FunctionDef, _pyast.AsyncFunctionDef)):
                counts.append(len(node.args.args) + len(node.args.posonlyargs))
        return max(counts) if counts else 0
    matches = re.findall(r"\w[\w\s*&]+\s+\w+\s*\([^)]{15,}\)", code)
    return max((m.count(",") + 1 for m in matches), default=0)


def _has_true_self_recursion_py(code: str) -> bool:
    try:
        tree = _pyast.parse(code)
    except SyntaxError:
        return False
    for fn in _pyast.walk(tree):
        if not isinstance(fn, (_pyast.FunctionDef, _pyast.AsyncFunctionDef)):
            continue
        for node in _pyast.walk(fn):
            if (
                isinstance(node, _pyast.Call)
                and isinstance(node.func, _pyast.Name)
                and node.func.id == fn.name
            ):
                return True
    return False


# ─── Base class ───────────────────────────────────────────────────────────────

class AbstractStrategy:
    name: str = ""
    priority: float = 0.5
    subsumed_concrete: set[str] = set()

    def detect_motifs(self, code: str, language: str) -> list[str]:
        return []

    def matches(self, code: str, language: str, features: dict, freq: dict) -> bool:
        return bool(self.detect_motifs(code, language))

    def instruction(
        self, code: str, language: str, features: dict, motifs: list[str]
    ) -> str:
        return ""

    def __repr__(self) -> str:
        return f"<AbstractStrategy {self.name}>"


# ─── 1. TraversalTransform ────────────────────────────────────────────────────

class TraversalTransform(AbstractStrategy):
    """Structural frontier / traversal restructuring.

    Detects how a program explores a space (queue, stack, recursion) and
    which support structures it uses (adjacency access, visited tracking).
    Transforms between frontier types and between iterative / recursive forms.
    Does NOT mention BFS, DFS, or any named algorithm.
    """
    name = "traversal_transform"
    priority = 0.95
    subsumed_concrete = {
        "bfs_to_iterative_dfs",
        "dfs_to_bfs",
        "recursion_to_explicit_stack",
        "union_find_connected_components",
    }

    def detect_motifs(self, code: str, language: str) -> list[str]:
        motifs: list[str] = []

        if re.search(r"\bdeque\b|queue\.Queue|\.popleft\(\)|\.dequeue\(", code):
            motifs.append("queue_frontier")

        if re.search(r"(graph|adj|neighbors|edges)\[", code, re.I):
            motifs.append("adjacency_access")

        if re.search(
            r"visited\s*=\s*[\[\{]|\bvisited\b\s*=\s*set\(\)"
            r"|visited\[|\.add\(|visited\.count\b",
            code,
        ):
            motifs.append("visit_tracking")

        # Explicit stack-based frontier near adjacency
        if re.search(r"(graph|adj|neighbors)\[", code, re.I):
            if re.search(r"\bstack\s*=\s*\[|\.append\(.*\).*while.*\.pop\(", code, re.DOTALL):
                motifs.append("stack_frontier")
            elif (
                "queue_frontier" not in motifs
                and re.search(r"\.pop\(\)", code)
                and re.search(r"\.append\(", code)
            ):
                motifs.append("stack_frontier")

        if language == "python" and _has_true_self_recursion_py(code):
            if re.search(r"(graph|adj|neighbors)\[", code, re.I):
                motifs.append("recursive_traversal")
        elif language == "cpp":
            if re.search(r"(\w+)\s*\([^)]*\)\s*\{[^}]*\1\s*\(", code, re.DOTALL):
                if re.search(r"(graph|adj|neighbors)\[", code, re.I):
                    motifs.append("recursive_traversal")

        return motifs

    def instruction(
        self, code: str, language: str, features: dict, motifs: list[str]
    ) -> str:
        py = language == "python"
        stack_impl = "list.append/pop" if py else "std::vector push_back/pop_back"
        queue_impl = "collections.deque + popleft" if py else "std::queue + front/pop"

        if "queue_frontier" in motifs and "adjacency_access" in motifs:
            return (
                "TRAVERSAL RESTRUCTURING — Queue Frontier → Stack Frontier: "
                "The code uses a queue to pull the next node to explore. "
                f"Replace it with a stack ({stack_impl}). "
                "The exploration order changes from breadth-first to depth-first; "
                "adapt result accumulation to the new visit order. "
                "Remove every popleft/dequeue call — the control-flow shape changes "
                "completely and the AST will look structurally different."
            )

        if "stack_frontier" in motifs and "adjacency_access" in motifs:
            return (
                "TRAVERSAL RESTRUCTURING — Stack Frontier → Queue Frontier: "
                "The code uses an explicit stack (list + .pop()) to explore nodes. "
                f"Replace the stack with a queue ({queue_impl}). "
                "Nodes are now processed level-by-level instead of depth-first; "
                "adapt result collection to reflect the new visit ordering."
            )

        if "recursive_traversal" in motifs and "adjacency_access" in motifs:
            return (
                "TRAVERSAL RESTRUCTURING — Recursive Exploration → Explicit Frontier: "
                "The code explores adjacent nodes via recursive calls. "
                "Eliminate all recursion: maintain an explicit frontier collection "
                f"({'stack or queue' if py else 'std::stack or std::queue'}) and "
                "process it in a while-not-empty loop. "
                "Push unvisited neighbors; mark nodes visited before pushing. "
                "Every recursive call site must become a push onto the frontier."
            )

        if "recursive_traversal" in motifs:
            return (
                "TRAVERSAL RESTRUCTURING — Recursive → Explicit Stack Iteration: "
                f"The function recurses into sub-problems. Replace recursive calls "
                f"with an explicit stack ({stack_impl}): push the initial state, "
                "pop-and-process in a while loop, push sub-states. "
                "The recursive call-tree is replaced by a flat iterative structure."
            )

        return (
            "TRAVERSAL RESTRUCTURING: change the traversal frontier mechanism. "
            "If using a queue, switch to a stack. If using a stack, switch to a queue. "
            "If using recursion, convert to iterative with an explicit frontier. "
            "The frontier data structure and expansion order must both change."
        )


# ─── 2. TabulationTransform ───────────────────────────────────────────────────

class TabulationTransform(AbstractStrategy):
    """DP table storage shape transformation.

    Detects whether the code uses a 1-D dense array, a 2-D nested array, or a
    dict/hash-map as its memoisation store, and transforms between them:
      2-D dense → 1-D rolling (space optimisation)
      any dense  → sparse dict (on-demand keys)
      dict cache → dense iterative table (bottom-up)
    Does NOT name specific DP problems.
    """
    name = "tabulation_transform"
    priority = 0.93
    subsumed_concrete = {
        "2d_dp_to_1d_dp",
        "recursive_dp_to_iterative_tabulation",
        "iterative_tabulation_to_recursive_memo",
    }

    def detect_motifs(self, code: str, language: str) -> list[str]:
        motifs: list[str] = []

        # dp[i][c], dp[i][j], dp[i-1][anything], or [[0]*n for _ in range(m)]
        if re.search(
            r"\w+\[i[^\]]*\]\[\w+\]"             # dp[i][c], dp[i-1][c], etc.
            r"|\[\[(?:0|None|\w)[^\]]*\][\*\s]"  # [[0]*n or [[None] ...
            r"|vector<vector",                    # C++
            code,
        ):
            motifs.append("2d_dense_table")

        if re.search(r"\bdp\[i\]|\btable\[i\]|\bdp\[j\]", code):
            motifs.append("1d_dense_table")

        if re.search(r"(memo|cache|dp)\s*=\s*\{|if\s+\w+\s+in\s+(memo|cache|dp)\b", code):
            motifs.append("dict_cache")

        if re.search(r"(memo|cache)\[\s*\(|@functools\.lru_cache|@lru_cache", code):
            motifs.append("tuple_key_cache")

        # Dense preallocation marker
        if re.search(r"=\s*\[0\]\s*\*\s*\(?|=\s*\[None\]\s*\*", code):
            motifs.append("preallocated_dense")

        return motifs

    def instruction(
        self, code: str, language: str, features: dict, motifs: list[str]
    ) -> str:
        py = language == "python"

        if "2d_dense_table" in motifs:
            return (
                "STORAGE SHAPE TRANSFORMATION — 2-D Dense Table → 1-D Rolling Array: "
                "The code allocates a 2-D array (dp[i][j]) and fills it with nested loops. "
                "Compress it to a single 1-D array by processing the outer dimension in-place. "
                "For recurrences where dp[i][j] depends only on dp[i-1][j] and dp[i-1][j-w], "
                "iterate the inner dimension in reverse (j from capacity down to the threshold) "
                "so earlier values are not overwritten before use. "
                "This eliminates the 2-D allocation entirely, changes the indexing pattern, "
                "and produces a fundamentally different loop structure and AST shape."
            )

        if "dict_cache" in motifs or "tuple_key_cache" in motifs:
            dense_alloc = "[0] * (n + 1)" if py else "vector<int>(n + 1, 0)"
            return (
                "STORAGE SHAPE TRANSFORMATION — Dict/Cache → Iterative Dense Table: "
                "The code stores sub-problem results in a dict or cache (key→value). "
                f"Replace it with a preallocated dense array ({dense_alloc}). "
                "Fill the array iteratively from the smallest sub-problem upward "
                "(base cases first, then increasing parameter). "
                "Remove the dict, the cache lookup, and every recursive call — "
                "all sub-problems are filled in a deterministic forward loop. "
                "This replaces the recursive call-tree with a flat iterative structure."
            )

        if "1d_dense_table" in motifs and "preallocated_dense" in motifs:
            memo_init = "{}" if py else "unordered_map<int,int>"
            return (
                "STORAGE SHAPE TRANSFORMATION — Dense Array → Sparse Dict (On-Demand): "
                "The code pre-allocates a dense array and fills it sequentially. "
                f"Replace the array with a sparse dict ({memo_init}). "
                "Compute values on demand: wrap the computation in a helper that checks "
                "the dict before computing and stores the result before returning. "
                "Only the sub-problems actually needed will be computed; "
                "the indexing pattern and call structure both change completely."
            )

        return (
            "STORAGE SHAPE TRANSFORMATION: change how sub-problem results are stored. "
            "If using a dense array, switch to a sparse dict (on-demand). "
            "If using a dict/cache, convert to an iterative dense table filled bottom-up. "
            "If using a 2-D table, compress to a 1-D rolling array. "
            "The storage layout and access pattern must both change visibly in the code."
        )


# ─── 3. PrecomputeTransform ───────────────────────────────────────────────────

class PrecomputeTransform(AbstractStrategy):
    """Computation scheduling / precompute-vs-lazy transformation.

    Detects when a code precomputes a sequence eagerly (filling a table in a
    forward pass) vs. computes lazily on demand (memoised recursion).  Also
    detects sliding-window dependencies (table[i] uses table[i-1] and table[i-2]).
    Transforms between eager and lazy scheduling, and replaces fixed-size windows
    with running-variable state.
    """
    name = "precompute_transform"
    priority = 0.88
    subsumed_concrete: set[str] = set()   # complements TabulationTransform, not a duplicate

    def detect_motifs(self, code: str, language: str) -> list[str]:
        motifs: list[str] = []

        # table[i] = f(table[i-1])
        if re.search(
            r"\w+\[i\]\s*=\s*.*\w+\[i\s*-\s*1\]"
            r"|\w+\[i\]\s*=\s*.*\w+\[i\s*-\s*\d\]",
            code,
        ):
            motifs.append("sequential_dependency")

        # sliding window: references [i-1] AND [i-2]
        if re.search(r"\[i\s*-\s*2\]", code) and re.search(r"\[i\s*-\s*1\]", code):
            motifs.append("sliding_window")

        # full precomputation loop that builds a table before use
        if re.search(r"for\s+i\s+in\s+range", code) or re.search(r"for\s*\(\s*int\s+i", code):
            if re.search(r"\[i\]\s*=", code):
                motifs.append("eager_forward_fill")

        # on-demand recursive with explicit cache
        if language == "python" and _has_true_self_recursion_py(code):
            if re.search(r"(memo|cache|dp)\s*=\s*\{|@.*cache|@.*lru_cache", code):
                motifs.append("on_demand_recursive")

        return motifs

    def instruction(
        self, code: str, language: str, features: dict, motifs: list[str]
    ) -> str:
        py = language == "python"

        if "sliding_window" in motifs:
            return (
                "PRECOMPUTE RESTRUCTURING — Rolling State Variables: "
                "The code references table[i-1] and table[i-2] inside a forward loop. "
                "Replace the entire array with two running variables (prev, curr or a, b). "
                "At each step: next_val = f(curr, prev); prev = curr; curr = next_val. "
                "This eliminates the array allocation and index arithmetic completely — "
                "a fundamentally different memory footprint and AST shape."
            )

        if "on_demand_recursive" in motifs:
            return (
                "PRECOMPUTE RESTRUCTURING — On-Demand Lazy → Eager Forward Fill: "
                "The code computes sub-problems lazily (recursive call + cache lookup). "
                "Convert to an eager forward pass: allocate a table for all sub-problems, "
                "fill from the base case upward in a deterministic loop. "
                "Remove the cache dict and all recursive calls; "
                "results are always available before they are needed."
            )

        if "eager_forward_fill" in motifs and "sequential_dependency" in motifs:
            memo_impl = "a dict or @functools.lru_cache" if py else "an unordered_map"
            return (
                "PRECOMPUTE RESTRUCTURING — Eager Fill → Lazy On-Demand: "
                "The code fills a table in a forward pass before querying it. "
                f"Convert to lazy computation: use {memo_impl}. "
                "Wrap the sub-problem in a helper that checks the store before computing. "
                "Only the sub-problems on the actual query path are evaluated — "
                "the iteration structure is replaced by a recursive call graph."
            )

        if "sequential_dependency" in motifs:
            return (
                "PRECOMPUTE RESTRUCTURING — Sequential Dependency Reorder: "
                "The code fills table[i] using table[i-1] in a forward loop. "
                "Reorder computation: process the dimension in reverse, or reformulate "
                "the recurrence so the dependency is expressed through a different index "
                "or accumulator variable rather than an explicit array index."
            )

        return (
            "PRECOMPUTE RESTRUCTURING: change when sub-problem results are computed. "
            "If computing eagerly in a forward pass, switch to on-demand lazy evaluation. "
            "If computing lazily on demand, switch to an eager bottom-up fill. "
            "If referencing table[i-1] and table[i-2], replace the array with two "
            "rolling variables."
        )


# ─── 4. ReductionTransform ────────────────────────────────────────────────────

class ReductionTransform(AbstractStrategy):
    """Accumulator-loop / reduction restructuring.

    Detects loops that reduce a collection to a single value: sum, product,
    count, running max/min, conditional accumulation.  Transforms between
    imperative accumulator loops, recursive reduce, and functional builtins.
    """
    name = "reduction_transform"
    priority = 0.82
    subsumed_concrete = {"loop_accumulation_to_functional"}

    def detect_motifs(self, code: str, language: str) -> list[str]:
        motifs: list[str] = []

        if re.search(
            r"(total|result|acc|res|ans|s)\s*\+=\s*\w",
            code,
        ):
            motifs.append("sum_accumulator")

        if re.search(r"(result|product|ans|p)\s*\*=", code):
            motifs.append("product_accumulator")

        if re.search(r"\bcount\s*\+=\s*1|\bcount\s*\+=1", code):
            motifs.append("count_accumulator")

        if re.search(
            r"(best|max_val|min_val|ans|res)\s*=\s*(max|min)\s*\(",
            code,
        ):
            motifs.append("extremum_tracker")

        if re.search(
            r"if\s+[^\n]+:\s*\n\s+(total|result|count|acc|ans)\s*\+=",
            code,
            re.M,
        ):
            motifs.append("conditional_accumulator")

        return motifs

    def instruction(
        self, code: str, language: str, features: dict, motifs: list[str]
    ) -> str:
        py = language == "python"

        if "product_accumulator" in motifs and py:
            return (
                "REDUCTION TRANSFORMATION — Product Accumulator → functools.reduce: "
                "The code multiplies elements in a for-loop using *=. "
                "Replace the loop and accumulator with "
                "import functools; result = functools.reduce(lambda a,b: a*b, iterable, 1). "
                "Remove the loop variable, the initial assignment, and the loop body. "
                "The AugAssign + For AST nodes are replaced by a single Call node."
            )

        if "count_accumulator" in motifs and py:
            return (
                "REDUCTION TRANSFORMATION — Count Loop → sum() Generator: "
                "The code increments a count variable inside a for-loop. "
                "Replace with count = sum(1 for x in iterable if <condition>). "
                "Remove the initialisation, the loop, and the += statement entirely. "
                "The For + AugAssign AST pattern is replaced by a Call(GeneratorExp)."
            )

        if "sum_accumulator" in motifs and py:
            return (
                "REDUCTION TRANSFORMATION — Sum Accumulator → sum() / map(): "
                "The code accumulates a running total inside a for-loop using +=. "
                "Replace with result = sum(f(x) for x in iterable) or "
                "result = sum(map(f, iterable)). "
                "Remove the loop, the accumulator initialisation, and the AugAssign. "
                "The resulting AST has a single Call(GeneratorExp) instead of For+AugAssign."
            )

        if "extremum_tracker" in motifs and py:
            return (
                "REDUCTION TRANSFORMATION — Running Extremum → max()/min() with key: "
                "The code tracks a running best using max(best, f(x)) inside a loop. "
                "Replace with best = max(iterable, key=f) or "
                "best = max(f(x) for x in iterable). "
                "The loop and the repeated max() call-inside-loop pattern both disappear."
            )

        if "sum_accumulator" in motifs or "count_accumulator" in motifs:
            # C++ or fallback: suggest recursion
            return (
                "REDUCTION TRANSFORMATION — Accumulator Loop → Recursive Reduction: "
                "The code reduces a collection to a single value using a loop and +=. "
                "Rewrite as a recursive function: base case returns the identity element "
                "(0 for sum, 1 for product); the recursive step processes one element and "
                "recurses on the rest of the collection. "
                "The loop and mutable accumulator are replaced by a recursive call chain — "
                "a completely different AST and call-graph shape."
            )

        return (
            "REDUCTION TRANSFORMATION: restructure the accumulation pattern. "
            "If using an imperative loop with +=/*=, convert to a functional style "
            "(sum/reduce/map) or a recursive formulation. "
            "The mutable accumulator variable and explicit loop must both disappear."
        )


# ─── 5. DecompositionTransform ────────────────────────────────────────────────

class DecompositionTransform(AbstractStrategy):
    """Structural decomposition of monolithic code.

    Detects whether the code is structured as a single large function, has deep
    nesting, or passes many parameters.  Transforms to helper decomposition,
    class encapsulation, or pipeline restructuring based on the motif combination.
    """
    name = "decomposition_transform"
    priority = 0.70
    subsumed_concrete = {"class_encapsulation"}

    _LARGE_FN_THRESHOLD = 12   # lines
    _DEEP_NEST_THRESHOLD = 4   # indent levels
    _MANY_PARAMS_THRESHOLD = 4

    def detect_motifs(self, code: str, language: str) -> list[str]:
        motifs: list[str] = []

        if _longest_function_lines(code, language) >= self._LARGE_FN_THRESHOLD:
            motifs.append("single_large_function")

        if _max_indent_depth(code) >= self._DEEP_NEST_THRESHOLD:
            motifs.append("deep_nesting")

        if _max_param_count(code, language) >= self._MANY_PARAMS_THRESHOLD:
            motifs.append("many_params")

        # Repeated calls: same function called 3+ times
        calls = re.findall(r"\b(\w+)\s*\(", code)
        from collections import Counter
        call_counts = Counter(calls)
        keywords = {
            "if", "for", "while", "return", "print", "range", "len",
            "int", "str", "list", "dict", "set", "max", "min", "sum", "abs",
        }
        repeated = [fn for fn, cnt in call_counts.items() if cnt >= 3 and fn not in keywords]
        if repeated:
            motifs.append("repeated_calls")

        return motifs

    def instruction(
        self, code: str, language: str, features: dict, motifs: list[str]
    ) -> str:
        py = language == "python"

        if "many_params" in motifs:
            if py:
                return (
                    "DECOMPOSITION — Class Encapsulation (parameter consolidation): "
                    "A function takes many parameters that are threaded through the logic. "
                    "Wrap the whole thing in a class: __init__ receives and stores the "
                    "parameters as instance attributes; the algorithm goes into a solve() "
                    "or run() method that accesses self.* instead of local params. "
                    "Call it as obj = Solver(params...); obj.solve(). "
                    "This eliminates the long parameter list from the AST and changes "
                    "every call site from a plain Call to an Attribute call on an instance."
                )
            return (
                "DECOMPOSITION — Class Encapsulation (parameter consolidation): "
                "A function takes many parameters. Move them into a struct or class: "
                "declare a class with member variables, set them in a constructor, and "
                "make the algorithm a solve() method. Instantiate in main(). "
                "The function signature and all call sites change structurally."
            )

        if "single_large_function" in motifs and "deep_nesting" in motifs:
            return (
                "DECOMPOSITION — Helper Function Extraction: "
                "The main function is large and deeply nested. "
                "Extract ≥2 logical sub-tasks into separate named helper functions. "
                "Each helper should do exactly one thing: e.g., input parsing, "
                "core computation, result formatting, edge-case handling. "
                "The main function becomes a coordinator that calls the helpers. "
                "This reduces max nesting depth and adds new FunctionDef nodes to the AST."
            )

        if "single_large_function" in motifs:
            if py:
                return (
                    "DECOMPOSITION — Pipeline Restructuring: "
                    "The code is a single function handling multiple responsibilities. "
                    "Split it into a pipeline: each stage is a separate function that "
                    "takes the output of the previous stage as input. "
                    "E.g., def prepare(raw): ...; def compute(data): ...; def format(result): ... "
                    "Chain them: format(compute(prepare(input))). "
                    "The monolithic function disappears; the AST gains multiple FunctionDef "
                    "nodes and a pipeline call-chain at the top level."
                )
            return (
                "DECOMPOSITION — Pipeline Restructuring (C++): "
                "The code handles multiple concerns in one function. "
                "Split into ≥2 free functions, each doing one stage, "
                "and call them in sequence from main(). "
                "The monolithic function is replaced by a pipeline of smaller functions."
            )

        if "repeated_calls" in motifs:
            return (
                "DECOMPOSITION — Extract Repeated Sub-computation: "
                "The same function or expression is called multiple times in the code. "
                "Extract it into a named helper (or cache its result in a variable) so it "
                "appears only once. Then restructure the callers to use the helper or variable. "
                "This flattens repeated-call patterns in the AST and changes the call graph."
            )

        return (
            "DECOMPOSITION: break the monolithic structure into smaller units. "
            "Extract ≥1 helper function, or wrap the logic in a class. "
            "The number of function definitions must increase, and nesting depth decrease."
        )


# ─── Registry ──────────────────────────────────────────────────────────────────

ALL_ABSTRACT_STRATEGIES: list[AbstractStrategy] = [
    TraversalTransform(),
    TabulationTransform(),
    PrecomputeTransform(),
    ReductionTransform(),
    DecompositionTransform(),
]
