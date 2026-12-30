"""Market data subsystem for FinAlly.

Public API:
    PriceUpdate         - Immutable price snapshot dataclass
    PriceCache          - Thread-safe in-memory price store
    MarketDataSource    - Abstract interface for data providers
    SimulatorDataSource - GBM price simulator, the app's data source
    create_stream_router - FastAPI router factory for SSE endpoint
    parse_ticker        - Validates and normalizes a symbol from user or AI input
    sync_tickers        - Makes the source track exactly the given tickers
"""

from .cache import PriceCache
from .interface import MarketDataSource
from .models import PriceUpdate
from .simulator import SimulatorDataSource
from .stream import create_stream_router
from .tracking import parse_ticker, sync_tickers

__all__ = [
    "PriceUpdate",
    "PriceCache",
    "MarketDataSource",
    "SimulatorDataSource",
    "create_stream_router",
    "parse_ticker",
    "sync_tickers",
]
