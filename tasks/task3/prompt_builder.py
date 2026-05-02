"""Prompt construction helpers for Task 3."""

from __future__ import annotations

import json
from typing import Any


TONE_GUIDANCE: dict[str, str] = {
    "beginner": (
        "Use plain language, short sentences, and explain risk terms simply. "
        "Avoid jargon unless you define it."
    ),
    "experienced": (
        "Use practical investor language with moderate detail and direct explanations."
    ),
    "expert": (
        "Use concise professional language, keep precision high, and avoid oversimplifying."
    ),
}


def _json_dump(data: dict[str, Any]) -> str:
    """Serialize dictionaries for prompt embedding."""
    return json.dumps(data, indent=2, ensure_ascii=True)


def build_analysis_prompt(
    *, portfolio: dict[str, Any], risk_metrics: dict[str, Any], tone: str
) -> str:
    """Build strict JSON-output prompt for portfolio risk explanation."""
    tone_key = tone.strip().lower()
    if tone_key not in TONE_GUIDANCE:
        allowed = ", ".join(sorted(TONE_GUIDANCE))
        raise ValueError(f"Unsupported tone '{tone}'. Supported tones: {allowed}.")

    return (
        "Role: You are a friendly but honest financial advisor.\n"
        "Audience: Adjust your communication style based on tone.\n"
        f"Tone guidance: {TONE_GUIDANCE[tone_key]}\n\n"
        "Task:\n"
        "Analyze the portfolio and its computed risk metrics, then produce clear, specific, "
        "actionable advice.\n\n"
        "Portfolio data:\n"
        f"{_json_dump(portfolio)}\n\n"
        "Computed risk metrics:\n"
        f"{_json_dump(risk_metrics)}\n\n"
        "Strict requirements:\n"
        "1) summary: 3-4 sentences, natural, conversational, and specific.\n"
        "2) good: ALWAYS mention at least one constructive positive aspect (even if small).\n"
        "3) improvement: one specific improvement and WHY it matters.\n"
        "4) verdict: MUST be exactly one word: Aggressive, Balanced, or Conservative.\n"
        "5) Do NOT invent facts. Use ONLY the provided data.\n"
        "6) Avoid generic phrases like 'overall good portfolio'. Be precise.\n"
        "7) Write like a human advisor, NOT like a technical report.\n\n"
        "Return ONLY valid JSON with this exact schema:\n"
        "{\n"
        '  "summary": "...",\n'
        '  "good": "...",\n'
        '  "improvement": "...",\n'
        '  "verdict": "Aggressive | Balanced | Conservative"\n'
        "}"
    )

def build_critic_prompt(
    *, portfolio: dict[str, Any], risk_metrics: dict[str, Any], explanation_json: str
) -> str:
    """Build optional critic prompt to review explanation quality."""
    return (
        "You are a strict financial reviewer.\n"
        "Your job is to check if the explanation is factually correct and logically sound.\n\n"
        "Check for:\n"
        "- Incorrect calculations\n"
        "- Unsupported claims\n"
        "- Missing reasoning\n"
        "- Vague or generic advice\n\n"
        "Return ONLY valid JSON:\n"
        '{\n  "accurate": true/false,\n  "issues": ["..."],\n  "suggestion": "..."\n}\n\n'
        f"Portfolio:\n{_json_dump(portfolio)}\n\n"
        f"Risk metrics:\n{_json_dump(risk_metrics)}\n\n"
        f"Explanation JSON:\n{explanation_json}"
    )


def build_refinement_prompt(
    *,
    portfolio: dict[str, Any],
    risk_metrics: dict[str, Any],
    previous_explanation_json: str,
    critic_json: dict[str, Any],
    tone: str,
) -> str:
    """Build prompt to refine explanation using critic feedback in one pass."""
    tone_key = tone.strip().lower()
    if tone_key not in TONE_GUIDANCE:
        allowed = ", ".join(sorted(TONE_GUIDANCE))
        raise ValueError(f"Unsupported tone '{tone}'. Supported tones: {allowed}.")

    return (
        "Role: You are a careful financial advisor editor.\n"
        "Goal: Refine the previous explanation using critic feedback.\n"
        f"Tone guidance: {TONE_GUIDANCE[tone_key]}\n\n"
        "Rules:\n"
        "1) Fix all critic issues.\n"
        "2) Keep the exact JSON schema unchanged.\n"
        "3) Do NOT invent or assume any new data.\n"
        "4) Use only provided portfolio and risk metrics.\n"
        "5) Keep verdict constrained to Aggressive, Balanced, or Conservative.\n"
        "6) If critic has no issues, return the previous explanation unchanged.\n\n"
        "Portfolio data:\n"
        f"{_json_dump(portfolio)}\n\n"
        "Computed risk metrics:\n"
        f"{_json_dump(risk_metrics)}\n\n"
        "Previous explanation JSON:\n"
        f"{previous_explanation_json}\n\n"
        "Critic JSON:\n"
        f"{_json_dump(critic_json)}\n\n"
        "Return ONLY valid JSON with this exact schema:\n"
        "{\n"
        '  "summary": "...",\n'
        '  "good": "...",\n'
        '  "improvement": "...",\n'
        '  "verdict": "Aggressive | Balanced | Conservative"\n'
        "}"
    )