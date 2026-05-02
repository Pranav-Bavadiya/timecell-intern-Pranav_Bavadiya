"""Risk and opportunity scoring logic for market shocks."""

from __future__ import annotations

from typing import Any


def compute_change_pct(current_price: float, previous_close: float) -> float:
    """Compute percentage change against previous close."""
    if previous_close == 0:
        return 0.0
    return ((current_price - previous_close) / previous_close) * 100.0


def evaluate_market_signal(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one asset snapshot and return signal classification."""
    current_price = float(snapshot["price"])
    previous_close = float(snapshot["previous_close"])
    change_pct = compute_change_pct(current_price, previous_close)

    risk_level = "NORMAL"
    risk_score = 0
    opportunity_score = 0
    signal_type = "none"

    if change_pct <= -5.0:
        risk_level = "HIGH RISK"
        signal_type = "risk"
        risk_score = min(100, int(abs(change_pct) * 10))
    elif change_pct >= 5.0:
        risk_level = "OPPORTUNITY"
        signal_type = "opportunity"
        opportunity_score = min(100, int(change_pct * 10))
    else:
        risk_score = min(100, int(abs(change_pct) * 4))
        opportunity_score = min(100, int(max(change_pct, 0.0) * 4))

    return {
        **snapshot,
        "change_pct": change_pct,
        "risk_level": risk_level,
        "risk_score": risk_score,
        "opportunity_score": opportunity_score,
        "signal_type": signal_type,
    }


def evaluate_market_signals(snapshots: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Evaluate all snapshots and return signal records."""
    return [evaluate_market_signal(snapshot) for snapshot in snapshots]
