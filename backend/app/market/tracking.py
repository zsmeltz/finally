"""Ticker validation, and keeping the source in step with the database."""

from __future__ import annotations

import re

from .interface import MarketDataSource, normalize_ticker

TICKER_PATTERN = re.compile(r"[A-Z]{1,5}(\.[A-Z])?")  # AAPL, V, BRK.B


def parse_ticker(raw: str) -> str:
    """Return the canonical ticker, or raise ValueError if it is malformed."""
    ticker = normalize_ticker(raw)
    if not TICKER_PATTERN.fullmatch(ticker):
        raise ValueError(f"Invalid ticker: {raw!r}")
    return ticker


async def sync_tickers(source: MarketDataSource, wanted: set[str]) -> None:
    """Make the source track exactly `wanted`: watchlist plus open positions.

    Idempotent. Tickers already tracked keep their current price.
    """
    current = set(source.get_tickers())
    for ticker in sorted(wanted - current):
        await source.add_ticker(ticker)
    for ticker in sorted(current - wanted):
        await source.remove_ticker(ticker)
