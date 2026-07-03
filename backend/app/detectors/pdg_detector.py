"""Program Dependency Graph (PDG) Detector.

Captures structural relationships that AST-based metrics miss:
  - Data dependencies: variable definitions → uses (def-use chains)
  - Control dependencies: branch/loop conditions → governed statements
  - Variable flow: how data propagates through the program

Why PDG helps where AST fails
──────────────────────────────
When recursion is converted to iteration, the AST shape changes completely
(no recursive Call node, different loop structure), so AST similarity drops.
But the DATA DEPENDENCIES partially survive: the accumulator variable still
feeds into the output, the loop-counter / stack still drives the computation,
the final result still flows to the print/return. Comparing PDG fingerprints
across these structural changes captures algorithmic "shape" more faithfully
than pure syntactic tree comparison.

Similarity metrics used (all computable without a full semantic analysis)
──────────────────────────────────────────────────────────────────────────
1. Node-type frequency cosine  — fast O(n); captures control/data node mix.
2. Weisfeiler-Lehman (WL) subgraph hash cosine — standard graph kernel;
   captures the local neighbourhood topology around each node without
   requiring an expensive isomorphism test.
3. Structural feature vector cosine — graph density, avg degree, weakly-
   connected-component count; cheap and captures gross topology.

For small graphs (< PDG_GED_LIMIT nodes each) we additionally compute an
exact graph edit distance (NetworkX optimize_graph_edit_distance) and
include it in the blended score; for larger graphs this is too slow and the
first three metrics carry the full weight.
"""
from __future__ import annotations

import ast as pyast
import math
from collections import Counter

import networkx as nx

from app.parsers import cpp_parser

PDG_GED_LIMIT = 25
WL_ITERATIONS = 3


class PDGUnavailable(Exception):
    """Raised when a PDG score can't be produced (parse failure, etc.)."""


# ─── Python PDG ─────────────────────────────────────────────────────────────

class _PythonPDGBuilder(pyast.NodeVisitor):
    def __init__(self):
        self.G = nx.DiGraph()
        self._ctr = 0
        self._ctrl_stack: list[int] = []
        self.var_defs: dict[str, list[int]] = {}
        self.var_uses: dict[str, list[int]] = {}

    def _new(self, node_type: str) -> int:
        nid = self._ctr
        self._ctr += 1
        self.G.add_node(nid, type=node_type)
        for parent in self._ctrl_stack:
            self.G.add_edge(parent, nid, dep="ctrl")
        return nid

    @staticmethod
    def _loads(node) -> set[str]:
        return {n.id for n in pyast.walk(node) if isinstance(n, pyast.Name) and isinstance(n.ctx, pyast.Load)}

    @staticmethod
    def _stores(node) -> set[str]:
        return {n.id for n in pyast.walk(node) if isinstance(n, pyast.Name) and isinstance(n.ctx, pyast.Store)}

    def visit_FunctionDef(self, node: pyast.FunctionDef):
        nid = self._new("FunctionDef")
        for arg in node.args.args:
            self.var_defs.setdefault(arg.arg, []).append(nid)
        self._ctrl_stack.append(nid)
        for stmt in node.body:
            self.visit(stmt)
        self._ctrl_stack.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node: pyast.ClassDef):
        nid = self._new("ClassDef")
        self._ctrl_stack.append(nid)
        for item in node.body:
            self.visit(item)
        self._ctrl_stack.pop()

    def visit_Assign(self, node: pyast.Assign):
        nid = self._new("Assign")
        for t in node.targets:
            for v in self._stores(t):
                self.var_defs.setdefault(v, []).append(nid)
        for v in self._loads(node.value):
            self.var_uses.setdefault(v, []).append(nid)

    def visit_AugAssign(self, node: pyast.AugAssign):
        nid = self._new("AugAssign")
        for v in self._stores(node.target):
            self.var_defs.setdefault(v, []).append(nid)
            self.var_uses.setdefault(v, []).append(nid)
        for v in self._loads(node.value):
            self.var_uses.setdefault(v, []).append(nid)

    def visit_Return(self, node: pyast.Return):
        nid = self._new("Return")
        if node.value:
            for v in self._loads(node.value):
                self.var_uses.setdefault(v, []).append(nid)

    def visit_If(self, node: pyast.If):
        nid = self._new("If")
        for v in self._loads(node.test):
            self.var_uses.setdefault(v, []).append(nid)
        self._ctrl_stack.append(nid)
        for s in node.body:
            self.visit(s)
        for s in node.orelse:
            self.visit(s)
        self._ctrl_stack.pop()

    def visit_For(self, node: pyast.For):
        nid = self._new("For")
        for v in self._stores(node.target):
            self.var_defs.setdefault(v, []).append(nid)
        for v in self._loads(node.iter):
            self.var_uses.setdefault(v, []).append(nid)
        self._ctrl_stack.append(nid)
        for s in node.body:
            self.visit(s)
        self._ctrl_stack.pop()

    def visit_While(self, node: pyast.While):
        nid = self._new("While")
        for v in self._loads(node.test):
            self.var_uses.setdefault(v, []).append(nid)
        self._ctrl_stack.append(nid)
        for s in node.body:
            self.visit(s)
        self._ctrl_stack.pop()

    def visit_Expr(self, node: pyast.Expr):
        nid = self._new("Expr")
        for v in self._loads(node.value):
            self.var_uses.setdefault(v, []).append(nid)


def _add_data_edges(G: nx.DiGraph, var_defs: dict, var_uses: dict):
    for var in set(var_defs) & set(var_uses):
        for def_id in var_defs[var]:
            for use_id in var_uses[var]:
                if def_id != use_id:
                    G.add_edge(def_id, use_id, dep="data")


def build_python_pdg(code: str) -> nx.DiGraph:
    try:
        tree = pyast.parse(code)
    except SyntaxError as e:
        raise PDGUnavailable(str(e)) from e
    builder = _PythonPDGBuilder()
    builder.visit(tree)
    _add_data_edges(builder.G, builder.var_defs, builder.var_uses)
    return builder.G


# ─── C++ PDG ─────────────────────────────────────────────────────────────────

_CPP_CTRL = {"if_statement", "for_statement", "while_statement", "do_statement"}
_CPP_ASSIGN_TYPES = {"assignment_expression", "augmented_assignment_expression", "update_expression"}
_CPP_DECL_TYPES = {"declaration", "init_declarator"}


def _cpp_identifiers(node, kind: str = "all") -> set[str]:
    result: set[str] = set()
    for child in _walk_cpp(node):
        if child.type == "identifier":
            text = child.text.decode("utf-8")
            if len(text) > 1 or kind == "all":
                result.add(text)
    return result


def _walk_cpp(node):
    yield node
    for child in node.children:
        yield from _walk_cpp(child)


class _CppPDGBuilder:
    def __init__(self):
        self.G = nx.DiGraph()
        self._ctr = 0
        self._ctrl_stack: list[int] = []
        self.var_defs: dict[str, list[int]] = {}
        self.var_uses: dict[str, list[int]] = {}

    def _new(self, node_type: str) -> int:
        nid = self._ctr
        self._ctr += 1
        self.G.add_node(nid, type=node_type)
        for parent in self._ctrl_stack:
            self.G.add_edge(parent, nid, dep="ctrl")
        return nid

    def _visit(self, node):
        t = node.type
        if t == "function_definition":
            nid = self._new("FunctionDef")
            # parameters
            params = node.child_by_field_name("declarator")
            if params:
                for p in _walk_cpp(params):
                    if p.type == "identifier":
                        self.var_defs.setdefault(p.text.decode("utf-8"), []).append(nid)
            body = node.child_by_field_name("body")
            if body:
                self._ctrl_stack.append(nid)
                self._visit(body)
                self._ctrl_stack.pop()

        elif t == "compound_statement":
            for child in node.named_children:
                self._visit(child)

        elif t == "declaration":
            nid = self._new("Declaration")
            for child in node.named_children:
                if child.type == "init_declarator":
                    decl = child.child_by_field_name("declarator")
                    val = child.child_by_field_name("value")
                    if decl:
                        for ident in _walk_cpp(decl):
                            if ident.type == "identifier":
                                self.var_defs.setdefault(ident.text.decode("utf-8"), []).append(nid)
                    if val:
                        for ident in _walk_cpp(val):
                            if ident.type == "identifier":
                                self.var_uses.setdefault(ident.text.decode("utf-8"), []).append(nid)
                elif child.type == "identifier":
                    self.var_defs.setdefault(child.text.decode("utf-8"), []).append(nid)

        elif t == "expression_statement":
            inner = node.named_children[0] if node.named_children else None
            if inner and inner.type in _CPP_ASSIGN_TYPES:
                nid = self._new("Assign")
                left = inner.child_by_field_name("left") or inner.child_by_field_name("argument")
                right = inner.child_by_field_name("right")
                if left:
                    for ident in _walk_cpp(left):
                        if ident.type == "identifier":
                            self.var_defs.setdefault(ident.text.decode("utf-8"), []).append(nid)
                            self.var_uses.setdefault(ident.text.decode("utf-8"), []).append(nid)
                if right:
                    for ident in _walk_cpp(right):
                        if ident.type == "identifier":
                            self.var_uses.setdefault(ident.text.decode("utf-8"), []).append(nid)
            else:
                nid = self._new("Expr")
                if inner:
                    for ident in _walk_cpp(inner):
                        if ident.type == "identifier":
                            self.var_uses.setdefault(ident.text.decode("utf-8"), []).append(nid)

        elif t == "if_statement":
            nid = self._new("If")
            cond = node.child_by_field_name("condition")
            if cond:
                for ident in _walk_cpp(cond):
                    if ident.type == "identifier":
                        self.var_uses.setdefault(ident.text.decode("utf-8"), []).append(nid)
            self._ctrl_stack.append(nid)
            for part in ("consequence", "alternative"):
                child = node.child_by_field_name(part)
                if child:
                    self._visit(child)
            self._ctrl_stack.pop()

        elif t in ("for_statement", "while_statement", "do_statement"):
            nid = self._new(t.split("_")[0].capitalize())
            for child in node.named_children:
                if child.is_named and child.type not in ("compound_statement",):
                    for ident in _walk_cpp(child):
                        if ident.type == "identifier":
                            if t == "for_statement" and child == node.child_by_field_name("initializer"):
                                self.var_defs.setdefault(ident.text.decode("utf-8"), []).append(nid)
                            else:
                                self.var_uses.setdefault(ident.text.decode("utf-8"), []).append(nid)
            body = node.child_by_field_name("body")
            if body:
                self._ctrl_stack.append(nid)
                self._visit(body)
                self._ctrl_stack.pop()

        elif t == "return_statement":
            nid = self._new("Return")
            for child in node.named_children:
                for ident in _walk_cpp(child):
                    if ident.type == "identifier":
                        self.var_uses.setdefault(ident.text.decode("utf-8"), []).append(nid)

        else:
            for child in node.named_children:
                self._visit(child)


def build_cpp_pdg(code: str) -> nx.DiGraph:
    tree = cpp_parser.parse(code)
    if cpp_parser.root_has_error(tree):
        raise PDGUnavailable("tree-sitter could not fully parse the C++ source")
    builder = _CppPDGBuilder()
    builder._visit(tree.root_node)
    _add_data_edges(builder.G, builder.var_defs, builder.var_uses)
    return builder.G


def build_pdg(code: str, language: str) -> nx.DiGraph:
    if language == "python":
        return build_python_pdg(code)
    if language == "cpp":
        return build_cpp_pdg(code)
    raise PDGUnavailable(f"unsupported language: {language}")


# ─── Similarity metrics ───────────────────────────────────────────────────────

def _type_freq(G: nx.DiGraph) -> Counter:
    return Counter(G.nodes[n]["type"] for n in G.nodes)


def _freq_cosine(G1: nx.DiGraph, G2: nx.DiGraph) -> float:
    c1, c2 = _type_freq(G1), _type_freq(G2)
    shared = set(c1) & set(c2)
    dot = sum(c1[k] * c2[k] for k in shared)
    n1 = math.sqrt(sum(v * v for v in c1.values()))
    n2 = math.sqrt(sum(v * v for v in c2.values()))
    if n1 == 0 or n2 == 0:
        return 1.0 if n1 == n2 else 0.0
    return dot / (n1 * n2)


def _wl_cosine(G1: nx.DiGraph, G2: nx.DiGraph) -> float:
    def wl_counter(G: nx.DiGraph) -> Counter:
        hashes = nx.weisfeiler_lehman_subgraph_hashes(G.to_undirected(), node_attr="type", iterations=WL_ITERATIONS)
        c: Counter = Counter()
        for h_list in hashes.values():
            for h in h_list:
                c[h] += 1
        return c

    if len(G1.nodes) == 0 or len(G2.nodes) == 0:
        return 1.0 if len(G1.nodes) == len(G2.nodes) else 0.0

    c1, c2 = wl_counter(G1), wl_counter(G2)
    shared = set(c1) & set(c2)
    dot = sum(c1[k] * c2[k] for k in shared)
    n1 = math.sqrt(sum(v * v for v in c1.values()))
    n2 = math.sqrt(sum(v * v for v in c2.values()))
    if n1 == 0 or n2 == 0:
        return 1.0 if n1 == n2 else 0.0
    return dot / (n1 * n2)


def _structure_cosine(G1: nx.DiGraph, G2: nx.DiGraph) -> float:
    def features(G: nx.DiGraph) -> list[float]:
        n = len(G.nodes) or 1
        e = len(G.edges)
        density = e / (n * (n - 1)) if n > 1 else 0.0
        avg_deg = e / n
        wcc = nx.number_weakly_connected_components(G) if len(G.nodes) > 0 else 0
        return [density, avg_deg, wcc / n]

    f1, f2 = features(G1), features(G2)
    dot = sum(a * b for a, b in zip(f1, f2))
    n1 = math.sqrt(sum(a * a for a in f1))
    n2 = math.sqrt(sum(b * b for b in f2))
    if n1 == 0 or n2 == 0:
        return 1.0 if n1 == n2 else 0.0
    return dot / (n1 * n2)


def _ged_similarity(G1: nx.DiGraph, G2: nx.DiGraph) -> float | None:
    if len(G1.nodes) > PDG_GED_LIMIT or len(G2.nodes) > PDG_GED_LIMIT:
        return None
    u1, u2 = G1.to_undirected(), G2.to_undirected()
    max_size = max(len(G1.nodes), len(G2.nodes))
    if max_size == 0:
        return 1.0
    for dist in nx.optimize_graph_edit_distance(u1, u2, node_match=lambda a, b: a.get("type") == b.get("type")):
        return max(0.0, 1.0 - dist / max_size)
    return 0.0


def pdg_similarity(code_a: str, language_a: str, code_b: str, language_b: str) -> dict:
    G1 = build_pdg(code_a, language_a)
    G2 = build_pdg(code_b, language_b)

    freq_cos = _freq_cosine(G1, G2)
    wl_cos = _wl_cosine(G1, G2)
    struct_cos = _structure_cosine(G1, G2)
    ged_sim = _ged_similarity(G1, G2)

    components = [0.35 * freq_cos, 0.45 * wl_cos, 0.20 * struct_cos]
    score = sum(components)
    if ged_sim is not None:
        score = 0.60 * score + 0.40 * ged_sim

    return {
        "pdg_similarity": round(max(0.0, min(1.0, score)), 4),
        "freq_cosine": round(freq_cos, 4),
        "wl_cosine": round(wl_cos, 4),
        "structure_cosine": round(struct_cos, 4),
        "ged_similarity": round(ged_sim, 4) if ged_sim is not None else None,
        "nodes_a": len(G1.nodes),
        "nodes_b": len(G2.nodes),
    }
