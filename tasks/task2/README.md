# Task 2 - Live Market Data CLI

This CLI script fetches live prices for BTC, NIFTY50, and GOLD, then prints a clean terminal table with IST timestamp.

## APIs used

- CoinGecko (public, no API key) for BTC primary source
- yfinance (Yahoo Finance public data) for fallback and index/commodity prices

## Fallback system

Each asset uses primary + fallback logic:

- **BTC**
  - Primary: CoinGecko (`bitcoin` in USD)
  - Fallback: yfinance (`BTC-USD`)
- **NIFTY**
  - Primary: yfinance (`^NSEI`)
  - Fallback: yfinance (`NIFTYBEES.NS`)
- **GOLD**
  - Primary: yfinance (`GC=F`) converted to INR/g using `USDINR=X`
  - Fallback: yfinance (`MGC=F`) converted to INR/g using `USDINR=X`

If both attempts fail for an asset, the script logs the error and skips that asset without crashing.

## Error handling approach

- Uses `try/except` per fetch function
- Uses Python `logging` for failures (no noisy `print` errors)
- Retries each provider call once before moving to fallback
- Continues execution even if one or more assets fail

## How to run

From project root:

```bash
python -m tasks.task2.main
```

## Notes

- Output prices are rounded to 2 decimals and formatted with commas.
- Timestamp is printed in IST (`Asia/Kolkata`).
- Table is rendered only after all fetch attempts complete.
- Built with Cursor assistance and manually reviewed/refined for production readability.
