"""Alerting logic for prioritizing risk before opportunity."""

from __future__ import annotations

from typing import Any


def build_alert_messages(signals: list[dict[str, Any]]) -> list[str]:
    """Build alert messages from evaluated market signals."""
    alerts: list[str] = []

    risk_signals = [signal for signal in signals if signal.get("signal_type") == "risk"]
    opportunity_signals = [
        signal for signal in signals if signal.get("signal_type") == "opportunity"
    ]

    for signal in sorted(risk_signals, key=lambda item: item["risk_score"], reverse=True):
        alerts.append(
            f"URGENT RISK ALERT | {signal['asset']} moved {signal['change_pct']:.2f}% | "
            f"risk_score={signal['risk_score']}"
        )

    for signal in sorted(
        opportunity_signals,
        key=lambda item: item["opportunity_score"],
        reverse=True,
    ):
        alerts.append(
            f"Opportunity detected | {signal['asset']} moved +{signal['change_pct']:.2f}% | "
            f"opportunity_score={signal['opportunity_score']}"
        )

    if not alerts:
        alerts.append("No urgent alerts. Market moves are within normal range.")
    return alerts
