from app.detectors import detect_plagiarism

SAMPLES = __file__.rsplit("/", 1)[0] + "/samples"


def read_sample(name):
    with open(f"{SAMPLES}/{name}") as f:
        return f.read()


def test_renamed_copy_scores_high():
    original = read_sample("original.py")
    renamed = read_sample("renamed_copy.py")
    result = detect_plagiarism(original, "python", renamed, "python")
    assert result["fusion"]["final_score"] > 0.9
    assert result["fusion"]["risk"] == "high plagiarism"


def test_unrelated_code_scores_lower():
    original = read_sample("original.py")
    unrelated = "class Stack:\n    def __init__(self):\n        self.items = []\n"
    result = detect_plagiarism(original, "python", unrelated, "python")
    assert result["fusion"]["final_score"] < 0.9


def test_identical_code_scores_perfect():
    original = read_sample("original.cpp")
    result = detect_plagiarism(original, "cpp", original, "cpp")
    assert result["fusion"]["final_score"] == 1.0
