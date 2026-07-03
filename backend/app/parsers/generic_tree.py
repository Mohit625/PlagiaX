"""Language-agnostic structural tree used by the AST similarity engine.

Both the Python `ast` module and tree-sitter's C++ grammar produce very
different node objects. GNode is a small common shape (type + ordered
children) that strips away identifier names / literal values and keeps
only structure, so the same comparison code in detectors/ast_similarity.py
works for both languages.
"""
from __future__ import annotations

import ast as pyast
from dataclasses import dataclass, field


@dataclass
class GNode:
    type: str
    children: list["GNode"] = field(default_factory=list)

    def node_count(self) -> int:
        return 1 + sum(c.node_count() for c in self.children)


def from_python_ast(node: pyast.AST) -> GNode:
    g = GNode(type=type(node).__name__)
    for child in pyast.iter_child_nodes(node):
        g.children.append(from_python_ast(child))
    return g


def from_tree_sitter(node) -> GNode:
    g = GNode(type=node.type)
    for child in node.named_children:
        g.children.append(from_tree_sitter(child))
    return g
