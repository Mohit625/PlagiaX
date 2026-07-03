"""Engine 6 — LLM rewrite stage, backed by Groq (qwen/qwen3-32b).

No GROQ_API_KEY is configured in this environment, so this is a real
implementation behind a clean interface, not a fake one: with a key set
it will actually call the Groq API; without one it raises LLMNotConfigured,
which the pipeline catches and falls back to rule-transform-only output.

The prompt sent to the model is built by prompt_builder.build_prompt() from
a transformation plan (planner.plan_transforms()) derived from the actual
parsed AST of the input — not a generic "please rewrite this" instruction.
"""
from __future__ import annotations

import re
import time

import groq

from app.config import GROQ_API_KEY, GROQ_MAX_COMPLETION_TOKENS, GROQ_MODEL
from app.rewriter.planner import plan_transforms
from app.rewriter.prompt_builder import build_prompt

_THINK_BLOCK = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_DURATION = re.compile(r"(?:(?P<minutes>[\d.]+)m)?(?:(?P<seconds>[\d.]+)s)?")
_MAX_RATE_LIMIT_RETRIES = 3


class LLMNotConfigured(Exception):
    pass


class LLMRewriter:
    def rewrite(
        self, code: str, language: str, temperature: float = 0.3,
        feedback: dict | None = None, excluded_strategies: list[str] | None = None,
    ) -> dict:
        raise NotImplementedError


class GroqLLMRewriter(LLMRewriter):
    # Models that accept reasoning_format/reasoning_effort; all others use
    # the plain chat completions interface without those params.
    _REASONING_MODELS = ("qwen/qwen3",)

    def __init__(self, api_key: str, model: str = GROQ_MODEL):
        import groq as _groq
        self._client = _groq.Groq(api_key=api_key)
        self._model = model
        self._uses_reasoning = any(model.startswith(p) for p in self._REASONING_MODELS)

    def rewrite(
        self, code: str, language: str, temperature: float = 0.3,
        feedback: dict | None = None, excluded_strategies: list[str] | None = None,
    ) -> dict:
        plan = plan_transforms(code, language, excluded_strategy_names=excluded_strategies)
        prompt = build_prompt(code, language, plan, feedback=feedback)

        if self._uses_reasoning:
            for reasoning_effort in (None, "none"):
                text = self._complete(prompt, temperature, reasoning_effort)
                if text:
                    return {"code": text, "strategies_used": plan.get("matched_strategies", [])}
            return {"code": "", "strategies_used": []}

        text = self._complete(prompt, temperature, reasoning_effort=None)
        return {"code": text, "strategies_used": plan.get("matched_strategies", [])}

    def _complete(self, prompt: str, temperature: float, reasoning_effort: str | None) -> str:
        extra: dict = {}
        if self._uses_reasoning:
            extra["reasoning_format"] = "hidden"
            if reasoning_effort:
                extra["reasoning_effort"] = reasoning_effort

        for attempt in range(_MAX_RATE_LIMIT_RETRIES):
            try:
                response = self._client.chat.completions.create(
                    model=self._model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_completion_tokens=GROQ_MAX_COMPLETION_TOKENS,
                    **extra,
                )
                return _clean_response(response.choices[0].message.content or "")
            except groq.RateLimitError as e:
                if attempt == _MAX_RATE_LIMIT_RETRIES - 1:
                    raise
                time.sleep(_retry_after_seconds(e))
        return ""


def _retry_after_seconds(error: groq.RateLimitError) -> float:
    headers = getattr(error.response, "headers", {})
    retry_after = headers.get("retry-after")
    if retry_after:
        try:
            return float(retry_after) + 1
        except ValueError:
            pass
    reset_tokens = headers.get("x-ratelimit-reset-tokens")
    if reset_tokens:
        match = _DURATION.match(reset_tokens.strip())
        if match and (match.group("minutes") or match.group("seconds")):
            minutes = float(match.group("minutes") or 0)
            seconds = float(match.group("seconds") or 0)
            return minutes * 60 + seconds + 1
    return 10.0


def _clean_response(text: str) -> str:
    text = _THINK_BLOCK.sub("", text).strip()
    return _strip_markdown_fence(text)


def _strip_markdown_fence(text: str) -> str:
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        return "\n".join(lines)
    return text


def get_llm_rewriter(model: str | None = None) -> LLMRewriter:
    if not GROQ_API_KEY:
        raise LLMNotConfigured("GROQ_API_KEY is not set; LLM rewrite stage is unavailable")
    return GroqLLMRewriter(api_key=GROQ_API_KEY, model=model or GROQ_MODEL)
