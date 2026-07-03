from app.parsers import parse_code
from app.parsers.language_detector import detect_language

SAMPLES = __file__.rsplit("/", 1)[0] + "/samples"


def read_sample(name):
    with open(f"{SAMPLES}/{name}") as f:
        return f.read()


def test_detect_language_by_extension():
    assert detect_language(read_sample("original.py"), "original.py") == "python"
    assert detect_language(read_sample("original.cpp"), "original.cpp") == "cpp"


def test_detect_language_by_heuristic_no_extension():
    assert detect_language(read_sample("original.py")) == "python"
    assert detect_language(read_sample("original.cpp")) == "cpp"


def test_python_parser_features():
    _, features, gtree = parse_code(read_sample("original.py"), "python")
    assert features["functions"] == 1
    assert features["loops"] == 1
    assert features["recursion"] is True
    assert gtree.node_count() > 0


def test_cpp_parser_features():
    _, features, gtree = parse_code(read_sample("original.cpp"), "cpp")
    assert features["functions"] == 2  # fact + main
    assert features["loops"] == 1
    assert features["recursion"] is True
    assert gtree.node_count() > 0
