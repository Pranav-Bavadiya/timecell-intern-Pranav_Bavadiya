"""Task 2 entrypoint: live market data CLI with fallback logic."""

from __future__ import annotations

import logging
import sys
import warnings
from datetime import datetime
from typing import Any, Callable
from zoneinfo import ZoneInfo

warnings.filterwarnings(
    "ignore",
    message=r"urllib3 .* doesn't match a supported version!",
    category=Warning,
)

import requests
import yfinance as yf

from common.utils.logger import get_logger

IST = ZoneInfo("Asia/Kolkata")
OUNCE_TO_GRAMS = 31.1034768


def _fetch_with_retry(fetcher: Callable[[], float], attempts: int = 2) -> float:
    """Execute a zero-argument fetcher with retry support."""
    last_error: Exception | None = None
    for _ in range(attempts):
        try:
            return float(fetcher())
        except Exception as error:  # noqa: BLE001
            last_error = error
    if last_error is None:
        raise RuntimeError("Fetch failed without an exception.")
    raise last_error


def _get_yfinance_last_price(symbol: str) -> float:
    """Return the latest close price from yfinance history."""
    ticker = yf.Ticker(symbol)
    history = ticker.history(period="1d", interval="1m")
    if history.empty:
        history = ticker.history(period="5d", interval="1d")
    if history.empty:
        raise ValueError(f"No data returned for ticker '{symbol}'.")

    price = history["Close"].dropna()
    if price.empty:
        raise ValueError(f"No close price found for ticker '{symbol}'.")
    return float(price.iloc[-1])


def _fetch_usd_inr_rate() -> float:
    """Fetch USD/INR FX rate via yfinance."""
    return _fetch_with_retry(lambda: _get_yfinance_last_price("USDINR=X"))


def _fetch_btc_from_coingecko() -> float:
    """Fetch BTC price from CoinGecko public API."""
    response = requests.get(
        "https://api.coingecko.com/api/v3/simple/price",
        params={"ids": "bitcoin", "vs_currencies": "usd"},
        timeout=10,
    )
    response.raise_for_status()
    payload = response.json()
    return float(payload["bitcoin"]["usd"])


def get_btc_price() -> dict[str, Any] | None:
    """Fetch BTC price with CoinGecko primary and yfinance fallback."""
    logger = get_logger("tasks.task2.btc")
    try:
        price = _fetch_with_retry(_fetch_btc_from_coingecko)
        return {"asset": "BTC", "price": price, "currency": "USD"}
    except Exception as error:  # noqa: BLE001
        logger.error("Failed to fetch BTC from CoinGecko: %s", error)

    try:
        price = _fetch_with_retry(lambda: _get_yfinance_last_price("BTC-USD"))
        return {"asset": "BTC", "price": price, "currency": "USD"}
    except Exception as error:  # noqa: BLE001
        logger.error("Failed to fetch BTC from yfinance fallback: %s", error)
        return None


def get_nifty_price() -> dict[str, Any] | None:
    """Fetch NIFTY50 with yfinance primary and secondary ticker fallback."""
    logger = get_logger("tasks.task2.nifty")
    try:
        price = _fetch_with_retry(lambda: _get_yfinance_last_price("^NSEI"))
        return {"asset": "NIFTY", "price": price, "currency": "INR"}
    except Exception as error:  # noqa: BLE001
        logger.error("Failed to fetch NIFTY from yfinance (^NSEI): %s", error)

    try:
        price = _fetch_with_retry(lambda: _get_yfinance_last_price("NIFTYBEES.NS"))
        return {"asset": "NIFTY", "price": price, "currency": "INR"}
    except Exception as error:  # noqa: BLE001
        logger.error("Failed to fetch NIFTY from fallback ticker: %s", error)
        return None


def get_gold_price() -> dict[str, Any] | None:
    """Fetch gold price in INR per gram with primary and fallback symbols."""
    logger = get_logger("tasks.task2.gold")
    try:
        usd_per_ounce = _fetch_with_retry(lambda: _get_yfinance_last_price("GC=F"))
        usd_inr = _fetch_usd_inr_rate()
        inr_per_gram = (usd_per_ounce * usd_inr) / OUNCE_TO_GRAMS
        return {"asset": "GOLD", "price": inr_per_gram, "currency": "INR/g"}
    except Exception as error:  # noqa: BLE001
        logger.error("Failed to fetch GOLD from yfinance (GC=F): %s", error)

    try:
        usd_per_ounce = _fetch_with_retry(lambda: _get_yfinance_last_price("MGC=F"))
        usd_inr = _fetch_usd_inr_rate()
        inr_per_gram = (usd_per_ounce * usd_inr) / OUNCE_TO_GRAMS
        return {"asset": "GOLD", "price": inr_per_gram, "currency": "INR/g"}
    except Exception as error:  # noqa: BLE001
        logger.error("Failed to fetch GOLD from fallback symbols: %s", error)
        return None


def _format_number(value: float) -> str:
    """Format numeric values with commas and 2 decimal places."""
    return f"{value:,.2f}"


def _print_price_table(rows: list[dict[str, Any]], fetched_at_ist: datetime) -> None:
    """Render a fixed-layout box table for successful fetch results."""
    print(
        f"Asset Prices — fetched at {fetched_at_ist.strftime('%Y-%m-%d %H:%M:%S')} IST"
    )
    print("┌─────────┬────────────┬──────────┐")
    print("│ Asset   │ Price      │ Currency │")
    print("├─────────┼────────────┼──────────┤")
    for row in rows:
        asset = str(row["asset"])[:7].ljust(7)
        price = _format_number(float(row["price"]))[:10].rjust(10)
        currency = str(row["currency"])[:8].ljust(8)
        print(f"│ {asset} │ {price} │ {currency} │")
    print("└─────────┴────────────┴──────────┘")


def run() -> None:
    """Fetch all required assets and print a clean summary table."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    logging.getLogger("yfinance").setLevel(logging.CRITICAL)

    logger = get_logger("tasks.task2")
    results: list[dict[str, Any]] = []

    for fetcher in (get_btc_price, get_nifty_price, get_gold_price):
        item = fetcher()
        if item is not None:
            results.append(item)

    if not results:
        logger.error("All asset fetch attempts failed. No table output generated.")
        return

    fetched_at_ist = datetime.now(tz=IST)
    _print_price_table(results, fetched_at_ist)


if __name__ == "__main__":
    run()
