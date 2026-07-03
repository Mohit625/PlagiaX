from app.parsers import cpp_parser, python_parser
from app.parsers.generic_tree import GNode


class ParseError(Exception):
    pass


def parse_code(code: str, language: str):
    """Returns (native_tree, features dict, GNode) for the given language."""
    if language == "python":
        try:
            tree = python_parser.parse(code)
        except SyntaxError as e:
            raise ParseError(str(e)) from e
        return tree, python_parser.extract_features(tree), python_parser.to_generic_tree(tree)

    if language == "cpp":
        tree = cpp_parser.parse(code)
        if cpp_parser.root_has_error(tree):
            raise ParseError("tree-sitter could not fully parse this C++ source (syntax error)")
        return tree, cpp_parser.extract_features(tree), cpp_parser.to_generic_tree(tree)

    raise ParseError(f"unsupported language: {language}")
