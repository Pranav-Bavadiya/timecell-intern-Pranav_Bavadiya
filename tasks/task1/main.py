"""Task 1 entrypoint: risk metrics workflow."""

from __future__ import annotations

from pprint import pprint
from typing import Any

from common.risk.risk_engine import compute_risk_metrics, print_allocation_chart
from common.utils.logger import get_logger


def _read_float(prompt: str) -> float:
    """Read a float value from stdin with retry on invalid input."""
    while True:
        raw_value = input(prompt).strip()
        try:
            return float(raw_value)
        except ValueError:
            print("Please enter a valid number.")


def _read_int(prompt: str) -> int:
    """Read a non-negative integer from stdin with retry logic."""
    while True:
        raw_value = input(prompt).strip()
        try:
            value = int(raw_value)
            if value < 0:
                print("Please enter a non-negative integer.")
                continue
            return value
        except ValueError:
            print("Please enter a valid integer.")


def _build_portfolio_from_input() -> dict[str, Any]:
    """Collect portfolio details interactively from the user."""
    total_value_inr = _read_float("Total portfolio value (INR): ")
    monthly_expenses_inr = _read_float("Monthly expenses (INR): ")
    asset_count = _read_int("Number of assets: ")

    assets: list[dict[str, float | str]] = []
    for index in range(asset_count):
        print(f"\nAsset {index + 1}")
        name = input("  Name: ").strip()
        while not name:
            print("  Name cannot be empty.")
            name = input("  Name: ").strip()

        allocation_pct = _read_float("  Allocation %: ")
        expected_crash_pct = _read_float("  Expected crash % (<= 0): ")
        assets.append(
            {
                "name": name,
                "allocation_pct": allocation_pct,
                "expected_crash_pct": expected_crash_pct,
            }
        )

    return {
        "total_value_inr": total_value_inr,
        "monthly_expenses_inr": monthly_expenses_inr,
        "assets": assets,
    }


def run() -> None:
    """Run Task 1 with user-provided portfolio input."""
    logger = get_logger("tasks.task1")
    portfolio = _build_portfolio_from_input()

    result = compute_risk_metrics(portfolio)
    logger.info("Task 1 computed risk metrics:")
    pprint(result)
    print("\nAllocation chart:")
    print_allocation_chart(portfolio)


if __name__ == "__main__":
    run()
