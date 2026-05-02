"""Task 4 entrypoint: Market Shock Detector + AI Explanation System."""

from __future__ import annotations

from datetime import datetime
import sys
from zoneinfo import ZoneInfo

from tasks.task4.ai_explainer import explain_signal
from tasks.task4.alert_engine import build_alert_messages
from tasks.task4.data_fetcher import fetch_market_snapshots
from tasks.task4.risk_engine import evaluate_market_signals
from common.utils.logger import get_logger


IST = ZoneInfo("Asia/Kolkata")


def _print_header() -> None:
    """Print CLI header for run context."""
    timestamp = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")
    print("=" * 78)
    print("Timecell Task 4 | Market Shock Detector + AI Explanation")
    print(f"Run timestamp: {timestamp}")
    print("=" * 78)


def _print_signal_table(signals: list[dict[str, object]]) -> None:
    """Print normalized signal table."""
    if not signals:
        print("No market snapshots available.")
        return

    encoding = (sys.stdout.encoding or "").lower()
    use_box = True
    try:
        "┌".encode(encoding or "utf-8")
    except UnicodeEncodeError:
        use_box = False

    print("\nMarket signals:")
    if use_box:
        print("┌─────────┬────────────┬───────────┬───────────┬────────────────┐")
        print("│ Asset   │ Price      │ Change %  │ RiskScore │ Signal         │")
        print("├─────────┼────────────┼───────────┼───────────┼────────────────┤")
    else:
        print("+---------+------------+-----------+-----------+----------------+")
        print("| Asset   | Price      | Change %  | RiskScore | Signal         |")
        print("+---------+------------+-----------+-----------+----------------+")
    for signal in signals:
        asset = str(signal["asset"]).ljust(7)
        price = f"{float(signal['price']):,.2f}".rjust(10)
        change = f"{float(signal['change_pct']):+.2f}".rjust(9)
        risk_score = str(int(signal["risk_score"])).rjust(9)
        signal_type = str(signal["signal_type"]).ljust(14)
        print(
            f"| {asset} | {price} | {change} | {risk_score} | {signal_type} |"
        )
    if use_box:
        print("└─────────┴────────────┴───────────┴───────────┴────────────────┘")
    else:
        print("+---------+------------+-----------+-----------+----------------+")


def run() -> None:
    """Run market shock detection and explain notable signals."""
    logger = get_logger("tasks.task4")
    _print_header()

    snapshots = fetch_market_snapshots()
    if not snapshots:
        logger.error("No data sources returned a valid snapshot.")
        print("\nNo live data available right now. Please retry shortly.")
        return

    signals = evaluate_market_signals(snapshots)
    _print_signal_table(signals)

    print("\nAlerts:")
    for alert in build_alert_messages(signals):
        print(f"- {alert}")

    notable = [signal for signal in signals if signal["signal_type"] in {"risk", "opportunity"}]
    if not notable:
        print("\nAI explanation:")
        print("- Market moves are stable; no high-priority explanation needed.")
        return

    print("\nAI explanation:")
    for signal in notable:
        explanation = explain_signal(signal)
        print(f"\n{signal['asset']} ({signal['risk_level']}):")
        print(explanation)


if __name__ == "__main__":
    run()
