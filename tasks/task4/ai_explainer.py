"""LLM-powered explanation generator for detected market signals."""

from __future__ import annotations

from typing import Any

from common.llm.provider_router import generate_explanation


def _build_prompt(signal: dict[str, Any]) -> str:
    """Build a compact advisor prompt for one market signal."""
    return (
        "You are a practical wealth advisor for retail users.\n"
        "Explain market move in simple language and suggest one action.\n"
        "Keep output short and useful.\n\n"
        "Return exactly:\n"
        "Explanation: <one or two sentences>\n"
        "Suggested action: <one sentence>\n\n"
        f"Asset: {signal['asset']}\n"
        f"Price change (%): {signal['change_pct']:.2f}\n"
        f"Risk level: {signal['risk_level']}\n"
        f"Risk score: {signal['risk_score']}\n"
        f"Opportunity score: {signal['opportunity_score']}\n"
    )


def _mock_explanation(signal: dict[str, Any]) -> str:
    """Fallback explanation when API key is missing or API call fails."""
    if signal["signal_type"] == "risk":
        return (
            f"Explanation: {signal['asset']} has dropped sharply by "
            f"{abs(signal['change_pct']):.2f}%, which indicates elevated short-term risk.\n"
            "Suggested action: Review exposure and reduce position size if this "
            "asset concentration is high in your portfolio."
        )
    if signal["signal_type"] == "opportunity":
        return (
            f"Explanation: {signal['asset']} has moved up strongly by "
            f"{signal['change_pct']:.2f}%, signaling momentum but also potential volatility.\n"
            "Suggested action: Enter gradually and only if it aligns with your "
            "risk profile and allocation limits."
        )
    return (
        f"Explanation: {signal['asset']} shows a moderate move of {signal['change_pct']:.2f}% "
        "with no immediate extreme signal.\n"
        "Suggested action: Keep monitoring; no urgent action is required right now."
    )


def explain_signal(signal: dict[str, Any]) -> str:
    """Generate user-friendly explanation via shared LLM router or mock."""
    try:
        text = generate_explanation(
            _build_prompt(signal),
            provider="openai",
            model="gpt-4o-mini",
            temperature=0.2,
            max_tokens=180,
        )
        return text.strip() if text.strip() else _mock_explanation(signal)
    except Exception:  # noqa: BLE001
        return _mock_explanation(signal)
