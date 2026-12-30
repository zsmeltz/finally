"""Tests for ticker validation and tracking."""

import pytest

from app.market import PriceCache, SimulatorDataSource, parse_ticker, sync_tickers


@pytest.mark.parametrize("raw, expected", [("aapl", "AAPL"), (" v ", "V"), ("brk.b", "BRK.B")])
def test_parse_ticker_accepts(raw, expected):
    assert parse_ticker(raw) == expected


@pytest.mark.parametrize("raw", ["", "   ", "TOOLONG", "AA PL", "123", "A/B", "<b>", "AAPL\nX"])
def test_parse_ticker_rejects(raw):
    with pytest.raises(ValueError):
        parse_ticker(raw)


async def test_sync_adds_removes_and_keeps_prices():
    cache = PriceCache()
    source = SimulatorDataSource(cache, update_interval=60)
    await source.start(["AAPL", "TSLA"])
    cache.update("AAPL", 200.0)

    await sync_tickers(source, {"AAPL", "PYPL"})

    assert set(source.get_tickers()) == {"AAPL", "PYPL"}
    assert cache.get_price("AAPL") == 200.0  # Untouched
    assert cache.get_price("PYPL") == 179.90  # Priced immediately
    assert cache.get("TSLA") is None
    await source.stop()


async def test_sync_is_idempotent():
    cache = PriceCache()
    source = SimulatorDataSource(cache, update_interval=60)
    await source.start(["AAPL"])
    await sync_tickers(source, {"AAPL", "PYPL"})
    version = cache.version

    await sync_tickers(source, {"AAPL", "PYPL"})

    assert cache.version == version
    await source.stop()


async def test_sync_to_nothing_empties_the_cache():
    cache = PriceCache()
    source = SimulatorDataSource(cache, update_interval=60)
    await source.start(["AAPL", "TSLA"])

    await sync_tickers(source, set())

    assert source.get_tickers() == []
    assert len(cache) == 0
    await source.stop()
