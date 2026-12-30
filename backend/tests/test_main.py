"""Tests for the application and its price stream over HTTP."""

import asyncio
import json

from app.main import create_app
from app.market.seed_prices import SEED_PRICES


async def test_lifespan_starts_and_stops_the_feed():
    app = create_app()
    assert len(app.state.prices) == 0

    async with app.router.lifespan_context(app):
        assert set(app.state.prices.get_all()) == set(SEED_PRICES)
        assert not app.state.market._task.done()

    assert app.state.market._task is None


async def test_apps_do_not_share_prices():
    first, second = create_app(), create_app()
    async with first.router.lifespan_context(first):
        assert len(second.state.prices) == 0


async def test_stream_endpoint():
    """Calls the ASGI app directly, because HTTP test clients wait for the stream to end."""
    app = create_app()
    disconnected = asyncio.Event()
    sent = []

    async def receive():
        await disconnected.wait()
        return {"type": "http.disconnect"}

    async def send(message):
        sent.append(message)
        if message.get("body", b"").startswith(b"data: "):
            disconnected.set()

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/api/stream/prices",
        "raw_path": b"/api/stream/prices",
        "query_string": b"",
        "root_path": "",
        "headers": [],
        "client": ("test", 1),
        "server": ("test", 80),
    }
    async with app.router.lifespan_context(app):
        await asyncio.wait_for(app(scope, receive, send), timeout=5)

    assert sent[0]["status"] == 200
    headers = dict(sent[0]["headers"])
    assert headers[b"content-type"].startswith(b"text/event-stream")
    assert headers[b"cache-control"] == b"no-cache"
    assert sent[1]["body"] == b"retry: 1000\n\n"
    prices = json.loads(sent[2]["body"].removeprefix(b"data: "))
    assert set(prices) == set(SEED_PRICES)
