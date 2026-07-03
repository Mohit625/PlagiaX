"""Builds the Phase-2 benchmark dataset from benchmark/problems.py.

For each of the 10 original problems x 2 languages, generates three derived
variants and validates each one still produces the original's output:

  - copied: cosmetic-only changes (header comment + blank lines). Logic,
    identifiers and structure are untouched — this is the "obviously the
    same file" case.
  - human_rewritten: our own rule-based transforms (variable rename +
    for<->while conversion, app/rewriter/transforms.py). Deliberately a
    *lighter* touch than the AI rewrite, modeling a student who renamed
    things and tweaked the loop style but didn't restructure the algorithm
    — not literally hand-authored per problem, but produced by the same
    deterministic, non-LLM rule engine the rest of this codebase uses for
    that exact category of change.
  - ai_rewritten: a real call through app/rewriter/pipeline.rewrite_once
    with the Groq LLM stage enabled — genuine AI-restructured code, not a
    simulation. This is the "hardest case" the spec asks for.

Idempotent: re-running skips any variant file that already exists, so the
expensive ai_rewritten LLM calls only happen once per problem/language
unless --force is passed. The manifest (100 pairs: original/copied/
human/AI x 10 problems x 2 languages, plus 20 unrelated negative pairs) is
always regenerated since it's cheap.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.rewriter.pipeline import rewrite_once
from app.rewriter.transforms import apply_rule_transforms
from app.validation.validator import compare_outputs
from benchmark.problems import PROBLEMS

DATASET_DIR = Path(__file__).resolve().parent / "dataset"
PROBLEMS_DIR = DATASET_DIR / "problems"
MANIFEST_PATH = DATASET_DIR / "manifest.json"
EXTENSIONS = {"python": ".py", "cpp": ".cpp"}
COMMENT = {"python": "#", "cpp": "//"}


def make_copied(code: str, language: str) -> str:
    header = f"{COMMENT[language]} copy\n\n"
    lines = code.splitlines()
    spaced = "\n\n".join(lines)
    return header + spaced + "\n"


def build_variant(problem_id: str, language: str, original: str, force: bool) -> dict:
    ext = EXTENSIONS[language]
    problem_dir = PROBLEMS_DIR / problem_id
    problem_dir.mkdir(parents=True, exist_ok=True)

    original_path = problem_dir / f"original_{language}{ext}"
    original_path.write_text(original)

    status = {"problem_id": problem_id, "language": language}

    copied_path = problem_dir / f"copied_{language}{ext}"
    if force or not copied_path.exists():
        copied_path.write_text(make_copied(original, language))
    status["copied_valid"] = compare_outputs(original, copied_path.read_text(), language)["match"]

    human_path = problem_dir / f"human_rewritten_{language}{ext}"
    if force or not human_path.exists():
        human_code, applied = apply_rule_transforms(original, language)
        human_path.write_text(human_code)
        status["human_transforms_applied"] = applied
    status["human_valid"] = compare_outputs(original, human_path.read_text(), language)["match"]

    ai_path = problem_dir / f"ai_rewritten_{language}{ext}"
    if force or not ai_path.exists():
        print(f"  generating AI rewrite for {problem_id} ({language})...", flush=True)
        result = rewrite_once(original, language, use_llm=True)
        ai_path.write_text(result["code"])
        status["ai_llm_used"] = result["llm_used"]
    status["ai_valid"] = compare_outputs(original, ai_path.read_text(), language)["match"]

    return status


def build_manifest(problem_ids: list[str]) -> list[dict]:
    pairs = []
    pair_id = 0

    def add(category: str, language: str, problem_id: str, file_a: str, file_b: str, label: bool):
        nonlocal pair_id
        pair_id += 1
        pairs.append({
            "pair_id": f"p{pair_id:03d}",
            "category": category,
            "language": language,
            "problem_id": problem_id,
            "file_a": file_a,
            "file_b": file_b,
            "label_plagiarized": label,
        })

    for problem_id in problem_ids:
        for language in ("python", "cpp"):
            ext = EXTENSIONS[language]
            base = f"problems/{problem_id}"
            original = f"{base}/original_{language}{ext}"
            add("original_vs_original", language, problem_id, original, original, True)
            add("original_vs_copied", language, problem_id, original, f"{base}/copied_{language}{ext}", True)
            add("original_vs_human_rewritten", language, problem_id, original, f"{base}/human_rewritten_{language}{ext}", True)
            add("original_vs_ai_rewritten", language, problem_id, original, f"{base}/ai_rewritten_{language}{ext}", True)

    n = len(problem_ids)
    for i, problem_id in enumerate(problem_ids):
        other = problem_ids[(i + 1) % n]
        for language in ("python", "cpp"):
            ext = EXTENSIONS[language]
            add(
                "unrelated",
                language,
                problem_id,
                f"problems/{problem_id}/original_{language}{ext}",
                f"problems/{other}/original_{language}{ext}",
                False,
            )

    return pairs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="regenerate copied/human/ai variants even if they exist")
    args = parser.parse_args()

    statuses = []
    for problem_id, spec in PROBLEMS.items():
        for language in ("python", "cpp"):
            print(f"building {problem_id} ({language})...")
            statuses.append(build_variant(problem_id, language, spec[language], args.force))

    invalid = [s for s in statuses if not (s["copied_valid"] and s["human_valid"] and s["ai_valid"])]
    if invalid:
        print("\nWARNING: the following variants did not reproduce the original's output:")
        for s in invalid:
            print(f"  {s['problem_id']} ({s['language']}): copied={s['copied_valid']} human={s['human_valid']} ai={s['ai_valid']}")

    pairs = build_manifest(list(PROBLEMS.keys()))
    MANIFEST_PATH.write_text(json.dumps({"pairs": pairs, "variant_status": statuses}, indent=2))
    print(f"\nWrote {len(pairs)} pairs to {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
