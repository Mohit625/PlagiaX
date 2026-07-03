"""Comment stripping, variable normalization and tokenization (Engine 3 pipeline)."""
from __future__ import annotations

import io
import keyword
import tokenize as py_tokenize

from app.parsers import cpp_parser

_SKIP_PY_TOKEN_TYPES = {
    py_tokenize.COMMENT,
    py_tokenize.NL,
    py_tokenize.NEWLINE,
    py_tokenize.INDENT,
    py_tokenize.DEDENT,
    py_tokenize.ENCODING,
    py_tokenize.ENDMARKER,
}


class _Normalizer:
    def __init__(self):
        self._map: dict[str, str] = {}

    def normalize(self, name: str) -> str:
        if name not in self._map:
            self._map[name] = f"VAR{len(self._map) + 1}"
        return self._map[name]


def tokenize_python(code: str) -> list[str]:
    norm = _Normalizer()
    tokens: list[str] = []
    try:
        gen = py_tokenize.generate_tokens(io.StringIO(code).readline)
        for tok in gen:
            tok_type, tok_str = tok.type, tok.string
            if tok_type in _SKIP_PY_TOKEN_TYPES:
                continue
            if tok_type == py_tokenize.NAME:
                if keyword.iskeyword(tok_str):
                    tokens.append(tok_str)
                else:
                    tokens.append(norm.normalize(tok_str))
            elif tok_type == py_tokenize.NUMBER:
                tokens.append("NUM")
            elif tok_type == py_tokenize.STRING:
                tokens.append("STR")
            else:
                tokens.append(tok_str)
    except (py_tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return tokens


_CPP_KEYWORDS = {
    "if", "else", "for", "while", "do", "switch", "case", "default", "break",
    "continue", "return", "int", "float", "double", "char", "bool", "void",
    "long", "short", "unsigned", "signed", "const", "static", "class",
    "struct", "public", "private", "protected", "namespace", "using",
    "template", "typename", "include", "auto", "new", "delete", "true",
    "false", "nullptr", "this", "virtual", "override", "friend", "enum",
    "union", "typedef", "sizeof", "throw", "try", "catch",
}


def _leaves(node):
    if len(node.children) == 0:
        yield node
        return
    for child in node.children:
        yield from _leaves(child)


def tokenize_cpp(code: str) -> list[str]:
    norm = _Normalizer()
    tree = cpp_parser.parse(code)
    tokens: list[str] = []
    for leaf in _leaves(tree.root_node):
        if leaf.type == "comment":
            continue
        text = leaf.text.decode("utf-8", errors="ignore")
        if leaf.type == "identifier" and text not in _CPP_KEYWORDS:
            tokens.append(norm.normalize(text))
        elif leaf.type in ("number_literal",):
            tokens.append("NUM")
        elif leaf.type in ("string_literal", "char_literal"):
            tokens.append("STR")
        else:
            tokens.append(text)
    return tokens


def tokenize(code: str, language: str) -> list[str]:
    if language == "python":
        return tokenize_python(code)
    if language == "cpp":
        return tokenize_cpp(code)
    raise ValueError(f"unsupported language: {language}")
