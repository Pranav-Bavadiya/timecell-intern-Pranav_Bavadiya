"""Live market data fetchers for Task 4 market shock detector."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import requests
import yfinance as yf


@dataclass(frozen=True)
class AssetSnapshot:
    """Normalized market snapshot for one asset."""

    asset: str
    price: float
    previous_close: float
    currency: str
    source: str
    timestamp_utc: str

    def as_dict(self) -> dict[str, Any]:
        """Serialize to dict for downstream modules."""
        return {
            "asset": self.asset,
            "price": self.price,
            "previous_close": self.previous_close,
            "currency": self.currency,
            "source": self.source,
            "timestamp_utc": self.timestamp_utc,
        }


def _now_utc_iso() -> str:
    """Return current UTC timestamp in ISO format."""
    return datetime.now(timezone.utc).isoformat()


def _fetch_yfinance_latest_and_previous(symbol: str) -> tuple[float, float]:
    """Fetch latest and previous close values from yfinance."""
    ticker = yf.Ticker(symbol)
    history = ticker.history(period="5d", interval="1d")
    if history.empty:
        raise ValueError(f"No history for ticker '{symbol}'.")

    closes = history["Close"].dropna()
    if closes.empty:
        raise ValueError(f"No close values for ticker '{symbol}'.")
    if len(closes) < 2:
        latest = float(closes.iloc[-1])
        return latest, latest
    return float(closes.iloc[-1]), float(closes.iloc[-2])


def fetch_btc() -> dict[str, Any] | None:
    """Fetch BTC spot data from CoinGecko with graceful failure."""
    try:
        response = requests.get(
            "https://api.coingecko.com/api/v3/coins/markets",
            params={"vs_currency": "usd", "ids": "bitcoin"},
            timeout=10,
        )
        response.raise_for_status()
        payload = response.json()
        if not payload:
            raise ValueError("CoinGecko response is empty for BTC.")
        item = payload[0]
        price = float(item["current_price"])
        # Use 24h open approximation when available.
        price_change_pct_24h = float(item.get("price_change_percentage_24h", 0.0))
        approx_previous_close = (
            price / (1 + price_change_pct_24h / 100.0)
            if price_change_pct_24h != -100
            else price
        )
        snapshot = AssetSnapshot(
            asset="BTC",
            price=price,
            previous_close=approx_previous_close,
            currency="USD",
            source="coingecko",
            timestamp_utc=_now_utc_iso(),
        )
        return snapshot.as_dict()
    except Exception:  # noqa: BLE001
        return None


def fetch_nifty() -> dict[str, Any] | None:
    """Fetch NIFTY snapshot from Yahoo Finance."""
    try:
        latest, previous = _fetch_yfinance_latest_and_previous("^NSEI")
        snapshot = AssetSnapshot(
            asset="NIFTY50",
            price=latest,
            previous_close=previous,
            currency="INR",
            source="yfinance:^NSEI",
            timestamp_utc=_now_utc_iso(),
        )
        return snapshot.as_dict()
    except Exception:  # noqa: BLE001
        return None


def fetch_gold() -> dict[str, Any] | None:
    """Fetch GOLD snapshot from Yahoo Finance futures symbol."""
    try:
        latest, previous = _fetch_yfinance_latest_and_previous("GC=F")
        snapshot = AssetSnapshot(
            asset="GOLD",
            price=latest,
            previous_close=previous,
            currency="USD/oz",
            source="yfinance:GC=F",
            timestamp_utc=_now_utc_iso(),
        )
        return snapshot.as_dict()
    except Exception:  # noqa: BLE001
        return None


def fetch_market_snapshots() -> list[dict[str, Any]]:
    """Fetch all configured assets and return only successful snapshots."""
    snapshots: list[dict[str, Any]] = []
    for fetcher in (fetch_btc, fetch_nifty, fetch_gold):
        data = fetcher()
        if data is not None:
            snapshots.append(data)
    return snapshots
