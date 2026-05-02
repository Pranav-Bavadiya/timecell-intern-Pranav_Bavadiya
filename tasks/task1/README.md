# Task 1 - Portfolio Risk Metrics

This task computes crash-risk metrics for a portfolio and provides a CLI allocation chart.

## What it does

- Validates portfolio input structure and value types.
- Computes two crash scenarios:
  - **Severe crash**: full `expected_crash_pct`.
  - **Moderate crash**: 50% of `expected_crash_pct`.
- Reports:
  - `post_crash_value`
  - `runway_months`
  - `ruin_test` (`PASS` if runway > 12 months, else `FAIL`)
  - `largest_risk_asset` based on `allocation_pct * abs(expected_crash_pct)`
  - `concentration_warning` (`True` if any allocation exceeds 40%)
- Prints a CLI bar chart of allocations using block characters.

## How to run

From project root:

```bash
python -m tasks.task1.main
```

## Assumptions and edge case handling

- Missing or invalid keys raise `ValueError` with clear messages.
- `total_value_inr` and `monthly_expenses_inr` must be numeric and non-negative.
- `monthly_expenses_inr == 0` returns `runway_months = inf`.
- Empty `assets` is supported:
  - scenario values are computed as zero-based totals
  - `largest_risk_asset` is `None`
  - allocation chart prints a safe message
- Allocations are not required to sum to 100%; metrics are computed using given percentages.
- Assets with `allocation_pct == 0` are handled normally.
- `expected_crash_pct` must be `<= 0`.

## AI Usage
- Implemented risk metrics calculation
- Includes severe and moderate crash scenarios
- Handles edge cases (zero expenses, empty assets, etc.)
- Includes CLI visualization
- AI tools used: Cursor AI for initial draft, manually refined
