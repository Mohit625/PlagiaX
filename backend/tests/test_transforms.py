from app.rewriter.transforms import apply_rule_transforms, for_to_while_cpp, for_to_while_python
from app.validation.validator import compare_outputs

SAMPLES = __file__.rsplit("/", 1)[0] + "/samples"


def read_sample(name):
    with open(f"{SAMPLES}/{name}") as f:
        return f.read()


def test_python_rewrite_preserves_output():
    original = read_sample("original.py")
    rewritten, applied = apply_rule_transforms(original, "python")
    assert "variable_rename" in applied
    assert "loop_for_to_while" in applied
    assert compare_outputs(original, rewritten, "python")["match"]


def test_cpp_rewrite_preserves_output():
    original = read_sample("original.cpp")
    rewritten, applied = apply_rule_transforms(original, "cpp")
    assert "variable_rename" in applied
    assert "loop_for_to_while" in applied
    assert compare_outputs(original, rewritten, "cpp")["match"]


def test_continue_guard_skips_unsafe_python_loop():
    code = "total = 0\nfor i in range(10):\n    if i % 2 == 0:\n        continue\n    total += i\n"
    _, applied = for_to_while_python(code)
    assert applied is False


def test_continue_guard_skips_unsafe_cpp_loop():
    code = (
        "int main(){ int total=0; "
        "for(int i=0;i<10;i++){ if(i%2==0) continue; total += i; } "
        "return total; }"
    )
    _, applied = for_to_while_cpp(code)
    assert applied is False
