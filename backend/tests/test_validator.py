from app.validation.validator import validate

SAMPLES = __file__.rsplit("/", 1)[0] + "/samples"


def read_sample(name):
    with open(f"{SAMPLES}/{name}") as f:
        return f.read()


def test_python_validation_passes():
    result = validate(read_sample("original.py"), "python")
    assert result.all_passed
    assert result.runs[0].stdout.strip() == "409114"


def test_cpp_validation_compiles_and_runs():
    result = validate(read_sample("original.cpp"), "cpp")
    assert result.compiled
    assert result.all_passed
    assert result.runs[0].stdout.strip() == "409114"


def test_cpp_validation_reports_compile_error():
    result = validate("int main() { this is not valid c++ ", "cpp")
    assert result.compiled is False
    assert result.compile_stderr != ""


def test_python_validation_times_out_on_infinite_loop():
    result = validate("while True:\n    pass\n", "python")
    assert result.runs[0].ok is False
