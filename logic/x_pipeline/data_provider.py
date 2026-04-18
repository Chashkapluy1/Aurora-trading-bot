"""
Market Data Provider for X-Pipeline.
Fetches and aggregates candle data from Bybit via BybitTrader.
"""

from __future__ import annotations
import asyncio
from typing import Dict, Any, List, Tuple
from core.trader import BybitTrader
from core.exceptions import DataProviderError, TraderError
from utils.stability import setup_logger
from config.loader import x_config

logger, error_logger = setup_logger()


async def fetch_market_data(
    symbol: str, 
    trader: BybitTrader
) -> Dict[str, Any]:
    """
    Fetches multi-timeframe candle data and current price.
    
    Args:
        symbol: Trading pair symbol (e.g. "BTC-USDT-SWAP").
        trader: Initialized BybitTrader instance.
    
    Returns:
        Dict containing lists of candles for 1m, 5m, 15m and latest price.
    """
    try:
        # Configuration limits
        limit_1m = 200
        limit_5m = 200
        limit_15m = 200
        
        # Parallel fetch tasks
        task_1m = trader.get_ohlcv(symbol, "1m", limit=limit_1m)
        task_5m = trader.get_ohlcv(symbol, "5m", limit=limit_5m)
        task_15m = trader.get_ohlcv(symbol, "15m", limit=limit_15m)
        task_price = trader.get_price(symbol)
        
        results = await asyncio.gather(
            task_1m, 
            task_5m, 
            task_15m, 
            task_price, 
            return_exceptions=True
        )
        
        # Unpack results
        candles_1m: List[Dict] = results[0] # type: ignore
        candles_5m: List[Dict] = results[1] # type: ignore
        candles_15m: List[Dict] = results[2] # type: ignore
        price: float = results[3] # type: ignore
        
        # Check for exceptions in results
        for i, res in enumerate(results):
            if isinstance(res, Exception):
                error_logger.error(
                    f"DataProvider fetch error [{i}] for {symbol}: {res}"
                )
                raise DataProviderError(f"Failed component fetch: {res}")
        
        # Validate Data Content
        if not candles_1m:
            raise DataProviderError(f"Empty 1m candles for {symbol}")
        if not candles_5m:
            raise DataProviderError(f"Empty 5m candles for {symbol}")
        if not candles_15m:
            raise DataProviderError(f"Empty 15m candles for {symbol}")
        if price <= 0:
            raise DataProviderError(f"Invalid price for {symbol}: {price}")
            
        return {
            "symbol": symbol,
            "tf_1m": candles_1m,
            "tf_5m": candles_5m,
            "tf_15m": candles_15m,
            "latest_price": price
        }
        
    except TraderError as e:
        logger.warning(f"Trader error in fetch_data for {symbol}: {e}")
        raise DataProviderError(f"Market data unavailable: {e}")
        
    except Exception as e:
        error_logger.error(f"Critical data error for {symbol}: {e}")
        raise DataProviderError(f"Internal data error: {e}")


class XDataProvider:
    """
    Data Provider wrapper for XWorker compatibility.
    """
    def __init__(self, trader: BybitTrader):
        self.trader = trader
        self.config = x_config 

    async def get_data(self, symbol: str) -> Dict[str, Any]:
        """
        Facade method to fetch market data.
        """
        return await fetch_market_data(symbol, self.trader)
