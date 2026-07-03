"""Validation Engine.

The architecture calls for a Docker sandbox (one container per job). Docker
isn't installed in this environment, so this implementation runs code in a
throwaway temp directory via subprocess with a wall-clock timeout and POSIX
resource limits (CPU time, address space, no core dumps) applied through
`resource.setrlimit` in the child before exec.

This is NOT a security sandbox — it doesn't stop syscalls, filesystem access,
or network access. Treat it as a correctness check for trusted-ish code, and
swap in the Docker-per-job design before accepting untrusted submissions in
production.
"""
from __future__ import annotations

import resource
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from app.config import VALIDATION_MEMORY_LIMIT_MB, VALIDATION_TIMEOUT_SECONDS


@dataclass
class RunResult:
    stdout: str = ""
    stderr: str = ""
    returncode: int | None = None
    timed_out: bool = False
    ok: bool = False


@dataclass
class ValidationResult:
    compiled: bool
    compile_stderr: str = ""
    runs: list[RunResult] = field(default_factory=list)
    all_passed: bool = False


def _limit_resources():
    # RLIMIT_AS is unreliable on macOS: the dyld shared cache makes virtual
    # address space huge for any process regardless of actual RSS, so a
    # tight RLIMIT_AS kills the interpreter before it can even start.
    if sys.platform != "darwin":
        mem_bytes = VALIDATION_MEMORY_LIMIT_MB * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
    resource.setrlimit(resource.RLIMIT_CPU, (VALIDATION_TIMEOUT_SECONDS, VALIDATION_TIMEOUT_SECONDS))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def _run(cmd: list[str], cwd: Path, stdin_text: str) -> RunResult:
    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            input=stdin_text,
            capture_output=True,
            text=True,
            timeout=VALIDATION_TIMEOUT_SECONDS,
            preexec_fn=_limit_resources if sys.platform != "win32" else None,
        )
        return RunResult(
            stdout=proc.stdout,
            stderr=proc.stderr,
            returncode=proc.returncode,
            timed_out=False,
            ok=proc.returncode == 0,
        )
    except subprocess.TimeoutExpired as e:
        return RunResult(stdout=e.stdout or "", stderr=e.stderr or "", timed_out=True, ok=False)


def compile_cpp(code: str, workdir: Path) -> tuple[bool, str, Path | None]:
    src_path = workdir / "main.cpp"
    bin_path = workdir / "main_bin"
    src_path.write_text(code)
    proc = subprocess.run(
        ["g++", str(src_path), "-O2", "-std=c++17", "-o", str(bin_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if proc.returncode != 0:
        return False, proc.stderr, None
    return True, "", bin_path


def validate_cpp(code: str, test_cases: list[dict]) -> ValidationResult:
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        compiled, stderr, bin_path = compile_cpp(code, workdir)
        if not compiled:
            return ValidationResult(compiled=False, compile_stderr=stderr)

        runs = [_run([str(bin_path)], workdir, tc.get("stdin", "")) for tc in (test_cases or [{}])]
        return ValidationResult(compiled=True, runs=runs, all_passed=all(r.ok for r in runs))


def validate_python(code: str, test_cases: list[dict]) -> ValidationResult:
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        src_path = workdir / "main.py"
        src_path.write_text(code)

        runs = [_run([sys.executable, str(src_path)], workdir, tc.get("stdin", "")) for tc in (test_cases or [{}])]
        return ValidationResult(compiled=True, runs=runs, all_passed=all(r.ok for r in runs))


def validate(code: str, language: str, test_cases: list[dict] | None = None) -> ValidationResult:
    if language == "cpp":
        return validate_cpp(code, test_cases or [])
    if language == "python":
        return validate_python(code, test_cases or [])
    raise ValueError(f"unsupported language: {language}")


def compare_outputs(original: str, rewritten: str, language: str, test_cases: list[dict] | None = None) -> dict:
    test_cases = test_cases or [{}]
    orig_result = validate(original, language, test_cases)
    new_result = validate(rewritten, language, test_cases)

    if not orig_result.compiled:
        return {"match": False, "reason": "original failed to compile", "original": orig_result, "rewritten": new_result}
    if not new_result.compiled:
        return {"match": False, "reason": "rewritten failed to compile", "original": orig_result, "rewritten": new_result}

    mismatches = []
    for i, (orig_run, new_run) in enumerate(zip(orig_result.runs, new_result.runs)):
        if orig_run.stdout != new_run.stdout or orig_run.ok != new_run.ok:
            mismatches.append(i)

    return {
        "match": len(mismatches) == 0,
        "reason": "output mismatch" if mismatches else "ok",
        "mismatched_cases": mismatches,
        "original": orig_result,
        "rewritten": new_result,
    }
