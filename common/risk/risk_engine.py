"""Shared risk engine for portfolio crash scenario analysis."""

from __future__ import annotations

import sys
from typing import Any


def _validate_numeric(value: Any, field_name: str) -> float:
    """Validate numeric fields and return normalized float value."""
    if not isinstance(value, (int, float)):
        raise ValueError(f"'{field_name}' must be an int or float.")
    return float(value)


def _validate_portfolio(portfolio: dict[str, Any]) -> dict[str, Any]:
    """Validate the portfolio payload and normalize its values."""
    if not isinstance(portfolio, dict):
        raise ValueError("Portfolio must be a dictionary.")

    required_keys = {"total_value_inr", "monthly_expenses_inr", "assets"}
    missing_keys = required_keys - portfolio.keys()
    if missing_keys:
        missing = ", ".join(sorted(missing_keys))
        raise ValueError(f"Portfolio is missing required keys: {missing}.")

    total_value_inr = _validate_numeric(portfolio["total_value_inr"], "total_value_inr")
    monthly_expenses_inr = _validate_numeric(
        portfolio["monthly_expenses_inr"], "monthly_expenses_inr"
    )
    assets = portfolio["assets"]

    if total_value_inr < 0:
        raise ValueError("'total_value_inr' cannot be negative.")
    if monthly_expenses_inr < 0:
        raise ValueError("'monthly_expenses_inr' cannot be negative.")
    if not isinstance(assets, list):
        raise ValueError("'assets' must be a list.")

    normalized_assets: list[dict[str, float | str]] = []
    for index, asset in enumerate(assets):
        if not isinstance(asset, dict):
            raise ValueError(f"Asset at index {index} must be a dictionary.")

        required_asset_keys = {"name", "allocation_pct", "expected_crash_pct"}
        missing_asset_keys = required_asset_keys - asset.keys()
        if missing_asset_keys:
            missing = ", ".join(sorted(missing_asset_keys))
            raise ValueError(
                f"Asset at index {index} is missing required keys: {missing}."
            )

        name = asset["name"]
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Asset at index {index} has invalid 'name'.")

        allocation_pct = _validate_numeric(asset["allocation_pct"], "allocation_pct")
        expected_crash_pct = _validate_numeric(
            asset["expected_crash_pct"], "expected_crash_pct"
        )
        if allocation_pct < 0:
            raise ValueError(
                f"Asset '{name}' has invalid 'allocation_pct': cannot be negative."
            )
        if expected_crash_pct > 0:
            raise ValueError(
                f"Asset '{name}' has invalid 'expected_crash_pct': must be <= 0."
            )

        normalized_assets.append(
            {
                "name": name.strip(),
                "allocation_pct": allocation_pct,
                "expected_crash_pct": expected_crash_pct,
            }
        )

    return {
        "total_value_inr": total_value_inr,
        "monthly_expenses_inr": monthly_expenses_inr,
        "assets": normalized_assets,
    }


def _compute_post_crash_value(
    total_value_inr: float, assets: list[dict[str, float | str]], crash_multiplier: float
) -> float:
    """Compute post-crash portfolio value for a crash severity multiplier."""
    return sum(
        total_value_inr
        * (float(asset["allocation_pct"]) / 100.0)
        * (
            1.0
            + (float(asset["expected_crash_pct"]) * crash_multiplier / 100.0)
        )
        for asset in assets
    )


def _compute_runway_months(
    post_crash_value: float, monthly_expenses_inr: float
) -> float:
    """Compute runway months with safe zero-expense handling."""
    if monthly_expenses_inr == 0:
        return float("inf")
    return post_crash_value / monthly_expenses_inr


def _compute_scenario(
    total_value_inr: float,
    monthly_expenses_inr: float,
    assets: list[dict[str, float | str]],
    crash_multiplier: float,
) -> dict[str, float | str]:
    """Compute one crash scenario output."""
    post_crash_value = _compute_post_crash_value(total_value_inr, assets, crash_multiplier)
    runway_months = _compute_runway_months(post_crash_value, monthly_expenses_inr)
    ruin_test = "PASS" if runway_months > 12 else "FAIL"
    return {
        "post_crash_value": post_crash_value,
        "runway_months": runway_months,
        "ruin_test": ruin_test,
    }


def _largest_risk_asset(assets: list[dict[str, float | str]]) -> str | None:
    """Return the highest risk-score asset name, or None for empty assets."""
    if not assets:
        return None
    top_asset = max(
        assets,
        key=lambda asset: float(asset["allocation_pct"]) * abs(float(asset["expected_crash_pct"])),
    )
    return str(top_asset["name"])


def _has_concentration_warning(assets: list[dict[str, float | str]]) -> bool:
    """Return True if any asset allocation exceeds 40%."""
    return any(float(asset["allocation_pct"]) > 40.0 for asset in assets)


def compute_risk_metrics(portfolio: dict[str, Any]) -> dict[str, Any]:
    """
    Compute portfolio crash risk metrics for severe and moderate scenarios.

    Severe scenario uses full expected crash percentages.
    Moderate scenario scales crash percentages to 50%.
    """
    validated = _validate_portfolio(portfolio)
    total_value_inr = float(validated["total_value_inr"])
    monthly_expenses_inr = float(validated["monthly_expenses_inr"])
    assets = validated["assets"]

    severe = _compute_scenario(
        total_value_inr=total_value_inr,
        monthly_expenses_inr=monthly_expenses_inr,
        assets=assets,
        crash_multiplier=1.0,
    )
    moderate = _compute_scenario(
        total_value_inr=total_value_inr,
        monthly_expenses_inr=monthly_expenses_inr,
        assets=assets,
        crash_multiplier=0.5,
    )

    return {
        "severe_crash": severe,
        "moderate_crash": moderate,
        "largest_risk_asset": _largest_risk_asset(assets),
        "concentration_warning": _has_concentration_warning(assets),
    }


def print_allocation_chart(portfolio: dict[str, Any]) -> None:
    """
    Print a simple CLI allocation bar chart.

    Uses one block character per 2% allocation.
    """
    validated = _validate_portfolio(portfolio)
    assets = validated["assets"]

    if not assets:
        print("No assets to display.")
        return

    encoding = (sys.stdout.encoding or "").lower()
    block_char = "█"
    try:
        block_char.encode(encoding or "utf-8")
    except UnicodeEncodeError:
        block_char = "#"

    name_width = max(len(str(asset["name"])) for asset in assets)
    for asset in assets:
        name = str(asset["name"])
        allocation_pct = float(asset["allocation_pct"])
        blocks = int(round(allocation_pct / 2.0))
        bar = block_char * max(0, blocks)
        print(f"{name.ljust(name_width)}  {bar} ({allocation_pct:.2f}%)")
