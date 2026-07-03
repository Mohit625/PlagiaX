"""Phase-3 Benchmark Expansion — Multi-LLM AI-Rewritten Pairs.

Generates 100 new AI-rewritten code pairs using 5 different model families
available on Groq, to stress-test PlagiaX against diverse LLM obfuscation
styles. Each model rewrites all 10 benchmark problems in both languages.

Models and their relationship to the spec's requested LLMs:
  qwen/qwen3.6-27b             → Qwen family (sibling of Phase-2's qwen3-32b)
  llama-3.3-70b-versatile      → Meta LLaMA 3 (GPT-family open-source proxy)
  meta-llama/llama-4-scout-17b → Meta LLaMA 4
  openai/gpt-oss-120b          → OpenAI open-source (GPT proxy)
  openai/gpt-oss-20b           → ChatGPT-scale open-source (lighter GPT)

We don't have separate API keys for OpenAI/Claude/Gemini, so Groq's
multi-model roster (5 architecturally diverse model families) serves as
the "multiple LLM sources" the spec asked for.

Output:
  benchmark/phase3_dataset/problems/<problem>/{model_id}/{lang}.{ext}
  benchmark/phase3_dataset/manifest.json

Idempotent — re-running skips existing files unless --force is passed.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.rewriter.llm_rewrite import LLMNotConfigured, get_llm_rewriter
from app.validation.validator import compare_outputs
from benchmark.problems import PROBLEMS

PHASE3_DIR = Path(__file__).resolve().parent / "phase3_dataset"
MANIFEST_PATH = PHASE3_DIR / "manifest.json"
EXTENSIONS = {"python": ".py", "cpp": ".cpp"}

# Five model families, each rewriting every problem in both languages = 100 pairs
MODELS = [
    "qwen/qwen3.6-27b",
    "llama-3.3-70b-versatile",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
]


def _safe_model_dir(model: str) -> str:
    return model.replace("/", "_").replace("-", "_")


def generate_rewrite(
    code: str, language: str, model: str, force: bool, out_path: Path
) -> dict:
    if not force and out_path.exists() and out_path.stat().st_size > 0:
        return {"skipped": True}

    try:
        rewriter = get_llm_rewriter(model=model)
        result = rewriter.rewrite(code, language, temperature=0.45)
    except LLMNotConfigured:
        return {"error": "LLM not configured"}

    if not result:
        return {"error": "empty response from model"}

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(result)
    valid = compare_outputs(code, result, language)["match"]
    return {"written": True, "valid": valid}


def build():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    pairs = []
    statuses = []
    pair_id = 1000  # Phase-3 pairs start at p1001

    for model in MODELS:
        model_dir = _safe_model_dir(model)
        print(f"\n=== Model: {model} ===", flush=True)

        for problem_id, spec in PROBLEMS.items():
            for language, code in [("python", spec["python"]), ("cpp", spec["cpp"])]:
                ext = EXTENSIONS[language]
                out_path = PHASE3_DIR / "problems" / problem_id / model_dir / f"ai_{language}{ext}"
                print(f"  {problem_id} ({language})...", end=" ", flush=True)

                t0 = time.time()
                status = generate_rewrite(code, language, model, args.force, out_path)
                elapsed = round(time.time() - t0, 1)
                status.update({"problem_id": problem_id, "language": language, "model": model})
                statuses.append(status)
                print(f"{'OK' if status.get('written') else status.get('skipped') and 'SKIP' or status.get('error', '?')}"
                      f" ({elapsed}s)", flush=True)

                orig_rel = f"../problems/{problem_id}/original_{language}{ext}"
                ai_rel = f"problems/{problem_id}/{model_dir}/ai_{language}{ext}"
                pair_id += 1
                pairs.append({
                    "pair_id": f"p{pair_id}",
                    "category": "original_vs_ai_rewritten_phase3",
                    "language": language,
                    "problem_id": problem_id,
                    "model": model,
                    "file_a": f"../dataset/problems/{problem_id}/original_{language}{ext}",
                    "file_b": ai_rel,
                    "label_plagiarized": True,
                })

    # Write manifest relative to phase3_dataset/
    PHASE3_DIR.mkdir(exist_ok=True)
    manifest = {"pairs": pairs, "statuses": statuses}
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2))

    invalid = [s for s in statuses if s.get("written") and not s.get("valid")]
    print(f"\nWrote {len(pairs)} pairs → {MANIFEST_PATH}")
    print(f"Invalid (wrong output): {len(invalid)}/{len([s for s in statuses if s.get('written')])}")


if __name__ == "__main__":
    build()
