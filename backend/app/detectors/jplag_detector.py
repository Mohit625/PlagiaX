"""Engine 4 — JPlag Detector.

Shells out to the vendored JPlag jar (see app/config.JPLAG_JAR_PATH) to get a
battle-tested structural-plagiarism score alongside our own token/AST
engines. JPlag is a CLI tool, not a library, so this module's whole job is:
build a throwaway submission directory, invoke the jar, and parse its
result file back into a single float.

Two non-obvious things learned by actually running it:
  - Without `--mode RUN`, JPlag defaults to launching an interactive local
    report-viewer web server and blocks forever on "Press Enter to exit" —
    fatal for a subprocess call, so RUN mode is hardcoded below.
  - The result file (`<name>.jplag`) is a zip; `topComparisons.json` inside
    it has the similarity scores we actually want.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from app.config import JPLAG_JAR_PATH, JPLAG_LANGUAGE_MAP, JPLAG_TIMEOUT_SECONDS

_EXTENSIONS = {"python": ".py", "cpp": ".cpp"}


class JPlagUnavailable(Exception):
    """Raised whenever a JPlag score can't be produced for this pair.

    Covers: jar missing, Java missing, unsupported/mismatched language,
    JPlag process failure, or a timeout. Callers (detect_plagiarism) catch
    this and drop "jplag" out of the score-fusion weights rather than fail
    the whole comparison.
    """


def _check_prerequisites(language_a: str, language_b: str) -> str:
    if language_a != language_b:
        raise JPlagUnavailable(f"JPlag needs both submissions in the same language, got {language_a} vs {language_b}")
    if language_a not in JPLAG_LANGUAGE_MAP:
        raise JPlagUnavailable(f"JPlag language mapping not defined for: {language_a}")
    if not Path(JPLAG_JAR_PATH).exists():
        raise JPlagUnavailable(f"JPlag jar not found at {JPLAG_JAR_PATH}; set JPLAG_JAR_PATH or vendor the jar there")
    if shutil.which("java") is None:
        raise JPlagUnavailable("java executable not found on PATH; JPlag requires a JRE")
    return JPLAG_LANGUAGE_MAP[language_a]


def _run_jplag(root_dir: Path, language: str) -> Path:
    result_name = "result"
    cmd = [
        "java", "-jar", str(JPLAG_JAR_PATH),
        "-l", language,
        "-M", "RUN",  # critical: any other mode launches a blocking report-viewer server
        "-r", result_name,
        "--overwrite",
        str(root_dir),
    ]
    try:
        proc = subprocess.run(
            cmd,
            cwd=root_dir.parent,
            capture_output=True,
            text=True,
            timeout=JPLAG_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as e:
        raise JPlagUnavailable(f"JPlag timed out after {JPLAG_TIMEOUT_SECONDS}s") from e
    except FileNotFoundError as e:
        raise JPlagUnavailable("java executable not found on PATH") from e

    result_path = root_dir.parent / f"{result_name}.jplag"
    if proc.returncode != 0 or not result_path.exists():
        # JPlag treats a submission shorter than --min-tokens as *invalid*
        # and refuses to compare anything, rather than reporting a low
        # score. That's a real signal ("too short to find a match"), not a
        # tool failure — surface it as a genuine 0.0 instead of dropping
        # the jplag component out of fusion entirely.
        # JPlag puts its actual [ERROR]/[INFO] log lines on stdout, not
        # stderr (stderr is just JVM/JLine startup warnings) — check both.
        combined_output = proc.stdout + proc.stderr
        if "below the minimum match length" in combined_output or "Not enough valid submissions" in combined_output:
            return None
        raise JPlagUnavailable(f"JPlag exited {proc.returncode}: {combined_output.strip()[-500:]}")
    return result_path


def _parse_result(result_path: Path, id_a: str, id_b: str) -> dict:
    with zipfile.ZipFile(result_path) as zf:
        comparisons = json.loads(zf.read("topComparisons.json"))

    wanted = {id_a, id_b}
    for comparison in comparisons:
        if {comparison["firstSubmission"], comparison["secondSubmission"]} == wanted:
            similarities = comparison["similarities"]
            return {
                "jplag_similarity": round(similarities.get("AVG", 0.0), 4),
                "jplag_max_similarity": round(similarities.get("MAX", 0.0), 4),
            }

    # No entry means JPlag found no matching token sequences at all between
    # the two submissions (e.g. below --min-tokens) — a real zero, not a failure.
    return {"jplag_similarity": 0.0, "jplag_max_similarity": 0.0}


def jplag_similarity(code_a: str, language_a: str, code_b: str, language_b: str) -> dict:
    jplag_language = _check_prerequisites(language_a, language_b)
    ext = _EXTENSIONS[language_a]

    with tempfile.TemporaryDirectory() as tmp:
        root_dir = Path(tmp) / "root"
        (root_dir / "a").mkdir(parents=True)
        (root_dir / "b").mkdir(parents=True)
        (root_dir / "a" / f"submission{ext}").write_text(code_a)
        (root_dir / "b" / f"submission{ext}").write_text(code_b)

        result_path = _run_jplag(root_dir, jplag_language)
        if result_path is None:
            return {"jplag_similarity": 0.0, "jplag_max_similarity": 0.0}
        return _parse_result(result_path, "a", "b")
