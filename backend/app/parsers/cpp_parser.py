"""Engine 2 — Parser Engine (C++ side), via tree-sitter."""
from __future__ import annotations

import tree_sitter_cpp as tscpp
from tree_sitter import Language, Parser

from app.parsers.generic_tree import GNode, from_tree_sitter

_LANGUAGE = Language(tscpp.language())
_parser = Parser(_LANGUAGE)

LOOP_TYPES = {"for_statement", "while_statement", "do_statement"}
IF_TYPES = {"if_statement"}
FUNCTION_TYPES = {"function_definition"}


def try_parse_cpp(code: str):
    try:
        tree = _parser.parse(code.encode("utf-8"))
    except Exception:
        return None
    if tree.root_node.has_error:
        return None
    return tree


def parse(code: str):
    """Raises ValueError if the code has syntax errors tree-sitter can't recover from."""
    tree = _parser.parse(code.encode("utf-8"))
    return tree


def _walk(node):
    yield node
    for child in node.children:
        yield from _walk(child)


def extract_features(tree) -> dict:
    root = tree.root_node
    nodes = list(_walk(root))
    function_names = []
    recursion = False
    for n in nodes:
        if n.type in FUNCTION_TYPES:
            declarator = n.child_by_field_name("declarator")
            name_node = _find_identifier(declarator) if declarator else None
            if name_node:
                function_names.append(name_node.text.decode("utf-8"))

    for fn_name in function_names:
        for n in nodes:
            if n.type == "call_expression":
                fn_field = n.child_by_field_name("function")
                if fn_field and fn_field.text.decode("utf-8") == fn_name:
                    recursion = True
                    break
        if recursion:
            break

    return {
        "functions": len(function_names),
        "loops": sum(1 for n in nodes if n.type in LOOP_TYPES),
        "ifs": sum(1 for n in nodes if n.type in IF_TYPES),
        "recursion": recursion,
        "node_count": len(nodes),
    }


def _find_identifier(node):
    if node.type == "identifier":
        return node
    for child in node.children:
        found = _find_identifier(child)
        if found:
            return found
    return None


def to_generic_tree(tree) -> GNode:
    return from_tree_sitter(tree.root_node)


def root_has_error(tree) -> bool:
    return tree.root_node.has_error
