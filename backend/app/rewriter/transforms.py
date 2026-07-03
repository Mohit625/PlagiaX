"""Rule-based rewrite transforms (Engine 6, rule-transform stage).

Implemented for both languages:
  - variable/function/class identifier renaming
  - canonical `for` -> `while` loop conversion

Both are conservative: they skip patterns they can't transform safely
(e.g. a `for` loop containing a bare `continue`, since naively appending
the increment at the end of a `while` body changes `continue` semantics)
rather than emitting code that's likely wrong. The validation engine is
the real safety net — anything a transform gets subtly wrong should fail
compilation or the output-diff check and trigger a retry.

Function-split/merge, recursion<->iteration and data-structure substitution
are listed in the architecture doc but not implemented in this MVP.
"""
from __future__ import annotations

import ast
import builtins
import keyword

from app.parsers import cpp_parser

# ---------------------------------------------------------------------------
# Python
# ---------------------------------------------------------------------------

_PRESERVE_PY_NAMES = {"self", "cls", "main"}


class _IdentifierCollector(ast.NodeVisitor):
    def __init__(self):
        self.imported_names: set[str] = set()
        self.candidates: list[str] = []
        self._seen: set[str] = set()

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            self.imported_names.add((alias.asname or alias.name).split(".")[0])

    def visit_ImportFrom(self, node: ast.ImportFrom):
        for alias in node.names:
            self.imported_names.add(alias.asname or alias.name)

    def _add(self, name: str):
        if name in self._seen:
            return
        self._seen.add(name)
        self.candidates.append(name)

    def visit_Name(self, node: ast.Name):
        self._add(node.id)
        self.generic_visit(node)

    def visit_arg(self, node: ast.arg):
        self._add(node.arg)

    def visit_FunctionDef(self, node: ast.FunctionDef):
        self._add(node.name)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self._add(node.name)
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef):
        self._add(node.name)
        self.generic_visit(node)


class _IdentifierRenamer(ast.NodeTransformer):
    def __init__(self, mapping: dict[str, str]):
        self.mapping = mapping

    def visit_Name(self, node: ast.Name):
        node.id = self.mapping.get(node.id, node.id)
        return node

    def visit_arg(self, node: ast.arg):
        node.arg = self.mapping.get(node.arg, node.arg)
        return node

    def visit_FunctionDef(self, node: ast.FunctionDef):
        node.name = self.mapping.get(node.name, node.name)
        self.generic_visit(node)
        return node

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        node.name = self.mapping.get(node.name, node.name)
        self.generic_visit(node)
        return node

    def visit_ClassDef(self, node: ast.ClassDef):
        node.name = self.mapping.get(node.name, node.name)
        self.generic_visit(node)
        return node


def rename_identifiers_python(code: str) -> tuple[str, bool]:
    tree = ast.parse(code)
    collector = _IdentifierCollector()
    collector.visit(tree)

    excluded = collector.imported_names | _PRESERVE_PY_NAMES | set(keyword.kwlist)
    excluded |= set(dir(builtins))

    mapping: dict[str, str] = {}
    for name in collector.candidates:
        if name in excluded or (name.startswith("__") and name.endswith("__")):
            continue
        mapping[name] = f"v{len(mapping) + 1}"

    if not mapping:
        return code, False

    tree = _IdentifierRenamer(mapping).visit(tree)
    ast.fix_missing_locations(tree)
    return ast.unparse(tree), True


def _contains_unguarded_continue(stmts: list[ast.AST]) -> bool:
    found = False

    class Finder(ast.NodeVisitor):
        def visit_Continue(self, node):
            nonlocal found
            found = True

        def visit_For(self, node):
            pass  # nested loop owns its own `continue`

        def visit_While(self, node):
            pass

        def visit_AsyncFor(self, node):
            pass

        def visit_FunctionDef(self, node):
            pass  # a nested def owns its own control flow

        def visit_Lambda(self, node):
            pass

    finder = Finder()
    for stmt in stmts:
        finder.visit(stmt)
    return found


def _range_args(call: ast.Call) -> tuple[ast.expr, ast.expr, ast.expr] | None:
    if not (isinstance(call.func, ast.Name) and call.func.id == "range"):
        return None
    if call.keywords:
        return None
    if len(call.args) == 1:
        return ast.Constant(value=0), call.args[0], ast.Constant(value=1)
    if len(call.args) == 2:
        return call.args[0], call.args[1], ast.Constant(value=1)
    if len(call.args) == 3:
        return call.args[0], call.args[1], call.args[2]
    return None


class _ForToWhileTransformer(ast.NodeTransformer):
    def __init__(self):
        self.applied = False

    def visit_For(self, node: ast.For):
        self.generic_visit(node)
        if (
            not isinstance(node.target, ast.Name)
            or not isinstance(node.iter, ast.Call)
            or node.orelse
            or _contains_unguarded_continue(node.body)
        ):
            return node
        range_args = _range_args(node.iter)
        if range_args is None:
            return node

        start, stop, step = range_args
        var = node.target

        init = ast.Assign(targets=[ast.Name(id=var.id, ctx=ast.Store())], value=start)
        cond = ast.Compare(left=ast.Name(id=var.id, ctx=ast.Load()), ops=[ast.Lt()], comparators=[stop])
        increment = ast.AugAssign(target=ast.Name(id=var.id, ctx=ast.Store()), op=ast.Add(), value=step)
        while_node = ast.While(test=cond, body=node.body + [increment], orelse=[])

        self.applied = True
        return [init, while_node]


def for_to_while_python(code: str) -> tuple[str, bool]:
    tree = ast.parse(code)
    transformer = _ForToWhileTransformer()
    new_tree = transformer.visit(tree)
    ast.fix_missing_locations(new_tree)
    if not transformer.applied:
        return code, False
    return ast.unparse(new_tree), True


# ---------------------------------------------------------------------------
# C++
# ---------------------------------------------------------------------------

_CPP_DENYLIST = {
    "main", "cout", "cin", "cerr", "endl", "std", "string", "vector", "map",
    "set", "pair", "make_pair", "push_back", "pop_back", "size", "begin",
    "end", "first", "second", "insert", "erase", "find", "length", "substr",
    "sort", "swap", "max", "min", "abs", "printf", "scanf", "NULL",
}


def rename_identifiers_cpp(code: str) -> tuple[str, bool]:
    tree = cpp_parser.parse(code)
    if cpp_parser.root_has_error(tree):
        return code, False

    mapping: dict[str, str] = {}
    edits: list[tuple[int, int, str]] = []

    def visit(node):
        if node.type == "identifier":
            text = node.text.decode("utf-8")
            if text not in _CPP_DENYLIST:
                if text not in mapping:
                    mapping[text] = f"v{len(mapping) + 1}"
                edits.append((node.start_byte, node.end_byte, mapping[text]))
        for child in node.children:
            visit(child)

    visit(tree.root_node)

    if not mapping:
        return code, False

    # C++'s "most vexing parse": tree-sitter (no symbol table) reads
    # `vector<bool> visited(n, false);` as a function *declaration*, so the
    # `n` inside those parens comes back as a bare type_identifier, not an
    # identifier — invisible to the pass above. If we already know "n" is a
    # variable (it showed up as a real identifier elsewhere), catch this
    # second occurrence too; otherwise the signature's `n` gets renamed but
    # this one doesn't, and the result fails to compile.
    def visit_ambiguous_type_identifiers(node):
        if node.type == "type_identifier":
            text = node.text.decode("utf-8")
            if text in mapping:
                edits.append((node.start_byte, node.end_byte, mapping[text]))
        for child in node.children:
            visit_ambiguous_type_identifiers(child)

    visit_ambiguous_type_identifiers(tree.root_node)

    src = code.encode("utf-8")
    edits.sort(key=lambda e: e[0], reverse=True)
    for start, end, new_text in edits:
        src = src[:start] + new_text.encode("utf-8") + src[end:]
    return src.decode("utf-8"), True


def _cpp_contains_unguarded_continue(body_node) -> bool:
    STOP_TYPES = {"for_statement", "while_statement", "do_statement", "function_definition", "lambda_expression"}

    def walk(node):
        if node.type == "continue_statement":
            return True
        if node.type in STOP_TYPES:
            return False
        return any(walk(c) for c in node.children)

    return walk(body_node)


def for_to_while_cpp(code: str) -> tuple[str, bool]:
    tree = cpp_parser.parse(code)
    if cpp_parser.root_has_error(tree):
        return code, False

    for_node = None
    for node in _walk_nodes(tree.root_node):
        if node.type == "for_statement":
            for_node = node
            break

    if for_node is None:
        return code, False

    init = for_node.child_by_field_name("initializer")
    cond = for_node.child_by_field_name("condition")
    update = for_node.child_by_field_name("update")
    body = for_node.child_by_field_name("body")

    if init is None or cond is None or update is None or body is None:
        return code, False
    if _cpp_contains_unguarded_continue(body):
        return code, False

    init_text = init.text.decode("utf-8")
    cond_text = cond.text.decode("utf-8")
    update_text = update.text.decode("utf-8")
    body_text = body.text.decode("utf-8")

    if body.type == "compound_statement":
        inner = body_text.strip()
        inner = inner[1:-1].strip() if inner.startswith("{") and inner.endswith("}") else inner
        new_body = "{ " + inner + " " + update_text + "; }"
    else:
        new_body = "{ " + body_text + " " + update_text + "; }"

    init_stmt = init_text if init_text.endswith(";") else init_text + ";"
    replacement = f"{init_stmt} while ({cond_text}) {new_body}"

    src = code.encode("utf-8")
    new_src = src[:for_node.start_byte] + replacement.encode("utf-8") + src[for_node.end_byte:]
    return new_src.decode("utf-8"), True


def _walk_nodes(node):
    yield node
    for child in node.children:
        yield from _walk_nodes(child)


# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------

TRANSFORMS = {
    "python": [("variable_rename", rename_identifiers_python), ("loop_for_to_while", for_to_while_python)],
    "cpp": [("variable_rename", rename_identifiers_cpp), ("loop_for_to_while", for_to_while_cpp)],
}


def apply_rule_transforms(code: str, language: str) -> tuple[str, list[str]]:
    applied: list[str] = []
    for name, fn in TRANSFORMS.get(language, []):
        try:
            code, changed = fn(code)
        except (SyntaxError, ValueError):
            continue
        if changed:
            applied.append(name)
    return code, applied
