"""FastAPI application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.market import PriceCache, SimulatorDataSource, create_stream_router
from app.market.seed_prices import SEED_PRICES


@asynccontextmanager
async def lifespan(app: FastAPI):
    # The default watchlist. Once the database exists, load the watchlist plus
    # open positions instead (planning/MARKET_DATA_DESIGN.md, section 9).
    await app.state.market.start(list(SEED_PRICES))
    yield
    await app.state.market.stop()


def create_app() -> FastAPI:
    """Build an app with its own price cache and data source."""
    app = FastAPI(title="FinAlly", lifespan=lifespan)
    app.state.prices = PriceCache()
    app.state.market = SimulatorDataSource(app.state.prices)
    app.include_router(create_stream_router(app.state.prices))
    return app


app = create_app()
