"""Engine 2 — Parser Engine (Python side), via the stdlib ast module."""
from __future__ import annotations

import ast

from app.parsers.generic_tree import GNode, from_python_ast


def parse(code: str) -> ast.AST:
    """Raises SyntaxError if code is not valid Python."""
    return ast.parse(code)


def extract_features(tree: ast.AST) -> dict:
    function_names = [n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    loops = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.For, ast.While)))
    ifs = sum(1 for n in ast.walk(tree) if isinstance(n, ast.If))
    node_count = sum(1 for _ in ast.walk(tree))

    recursion = False
    for fn_name in function_names:
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == fn_name:
                recursion = True
                break
        if recursion:
            break

    return {
        "functions": len(function_names),
        "loops": loops,
        "ifs": ifs,
        "recursion": recursion,
        "node_count": node_count,
    }


def to_generic_tree(tree: ast.AST) -> GNode:
    return from_python_ast(tree)
