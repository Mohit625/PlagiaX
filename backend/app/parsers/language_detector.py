"""Engine 1 — Language Detector."""
import ast
import re

from app.parsers.cpp_parser import try_parse_cpp

EXTENSION_MAP = {
    ".py": "python",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".hpp": "cpp",
    ".h": "cpp",
}

CPP_HINTS = re.compile(r"#include\s*<|::|std::|using namespace|int main\s*\(")
PY_HINTS = re.compile(r"^\s*def\s+\w+\s*\(|^\s*import\s+\w+|^\s*from\s+\w+\s+import|print\(", re.MULTILINE)


def detect_from_extension(filename: str) -> str | None:
    for ext, lang in EXTENSION_MAP.items():
        if filename.lower().endswith(ext):
            return lang
    return None


def detect_from_heuristics(code: str) -> str | None:
    cpp_score = len(CPP_HINTS.findall(code))
    py_score = len(PY_HINTS.findall(code))
    if cpp_score == 0 and py_score == 0:
        return None
    return "cpp" if cpp_score > py_score else "python"


def detect_from_ast(code: str) -> str | None:
    try:
        ast.parse(code)
        return "python"
    except SyntaxError:
        pass
    if try_parse_cpp(code) is not None:
        return "cpp"
    return None


def detect_language(code: str, filename: str | None = None) -> str:
    if filename:
        lang = detect_from_extension(filename)
        if lang:
            return lang
    lang = detect_from_heuristics(code)
    if lang:
        return lang
    lang = detect_from_ast(code)
    if lang:
        return lang
    return "unknown"
