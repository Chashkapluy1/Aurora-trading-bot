"""
Bybit Trading Client Wrapper.
"""

from __future__ import annotations
import asyncio
import ccxt.async_support as ccxt
from typing import List, Dict, Optional, Any, Union

from config.loader import x_config as settings
from utils.stability import setup_logger
from core.resilience import retry_async
from core.exceptions import TraderError

logger, error_logger = setup_logger()

class BybitTrader:
    """
    Async client for Bybit USDT-M Futures trading.
    Wraps CCXT for Bybit V5 API.
    """
    
    def __init__(self, sandbox: bool = False):
        """
        Initializes BybitTrader.
        """
        try:
            if settings.use_sandbox:
                sandbox = True
            
            self.client = ccxt.bybit({
                'apiKey': settings.api_keys.bybit_api_key,
                'secret': settings.api_keys.bybit_secret_key,
                'enableRateLimit': True,
                'options': {
                    'defaultType': 'linear',  # USDT Perpetual
                }
            })
            
            if sandbox:
                self.client.set_sandbox_mode(True)
                logger.info("BybitTrader started in SANDBOX / TESTNET mode")
            
            self._markets_loaded = False
            logger.info("BybitTrader initialized successfully")
            
        except Exception as e:
            raise TraderError(f"Failed to init BybitTrader: {e}")

    async def get_account_balance(self) -> float:
        """
        Fetches USDT balance from Unified Trading Account.
        """
        try:
            balance = await retry_async(self.client.fetch_balance, {'type': 'unified'})
            # CCXT abstraction for unified balance
            usdt_bal = float(balance.get('USDT', {}).get('total', 0.0))
            
            if usdt_bal == 0.0:
                # Fallback for non-unified or specific wallet
                balance = await retry_async(self.client.fetch_balance, {'type': 'contract'})
                usdt_bal = float(balance.get('USDT', {}).get('total', 0.0))
                
            return usdt_bal
        except Exception as e:
            raise TraderError(f"Failed to get Bybit balance: {e}")

    async def _ensure_markets(self) -> None:
        if not self._markets_loaded:
            try:
                await retry_async(self.client.load_markets)
                self._markets_loaded = True
            except Exception as e:
                raise TraderError(f"Failed to load markets: {e}")

    async def get_price(self, symbol: str) -> float:
        try:
            ticker = await retry_async(self.client.fetch_ticker, symbol)
            return float(ticker['last'])
        except Exception as e:
            raise TraderError(f"Could not fetch price for {symbol}: {e}")

    async def get_ohlcv(self, symbol: str, timeframe: str, limit: int = 200) -> List[Dict[str, float]]:
        try:
            raw_candles = await retry_async(self.client.fetch_ohlcv, symbol, timeframe, limit=limit)
            return [{
                "timestamp": int(c[0]),
                "open": float(c[1]),
                "high": float(c[2]),
                "low": float(c[3]),
                "close": float(c[4]),
                "volume": float(c[5]),
            } for c in raw_candles]
        except Exception as e:
            raise TraderError(f"Failed to get OHLCV for {symbol}: {e}")

    async def set_leverage(self, symbol: str, leverage: int) -> None:
        try:
            await retry_async(self.client.set_leverage, leverage, symbol)
        except Exception as e:
            if "not modified" in str(e).lower() or "leverage not modified" in str(e).lower():
                return
            logger.warning(f"Set leverage failed for {symbol}: {e}")

    async def get_position(self, symbol: str) -> Optional[Dict[str, Any]]:
        await self._ensure_markets()
        try:
            positions = await retry_async(self.client.fetch_positions, [symbol])
            for pos in positions:
                if pos['symbol'] == symbol and float(pos.get('contracts', 0)) > 0:
                    return {
                        "size": float(pos['contracts']),
                        "side": pos['side'],
                        "entry_price": float(pos.get('entryPrice', 0.0)),
                        "leverage": int(float(pos.get('leverage', 1))),
                        "unrealized_pnl": float(pos.get('unrealizedPnl', 0.0))
                    }
            return None
        except Exception as e:
            raise TraderError(f"Failed to get position for {symbol}: {e}")

    async def market_order(self, symbol: str, side: str, qty: float) -> Dict[str, Any]:
        await self._ensure_markets()
        try:
            order = await retry_async(self.client.create_order, symbol, 'market', side, qty)
            return {
                "order_id": str(order['id']),
                "filled": float(order.get('filled', 0.0)),
                "price": float(order.get('average', 0.0) or order.get('price', 0.0)),
                "status": order.get('status', 'unknown'),
                "symbol": symbol,
                "side": side
            }
        except Exception as e:
            raise TraderError(f"Market order failed for {symbol}: {e}")

    async def place_conditional_order(
        self, symbol: str, side: str, qty: float, trigger_price: float, order_type: str = "stop"
    ) -> Dict[str, Any]:
        """Places a Stop/Market order on Bybit."""
        try:
            params = {'triggerPrice': trigger_price}
            order = await retry_async(self.client.create_order, symbol, 'market', side, qty, None, params)
            return {"algo_id": order['id'], "type": "conditional", "trigger": trigger_price}
        except Exception as e:
            raise TraderError(f"Failed to place conditional order: {e}")

    async def place_trailing_order(
        self, symbol: str, side: str, qty: float, callback_ratio: float, trigger_price: float
    ) -> Dict[str, Any]:
        """Bybit V5 Trailing Stop implementation."""
        try:
            # For Bybit, trailing stop is often an update to an existing position
            # but CCXT create_order with params can handle it
            params = {
                'trailingStop': str(callback_ratio * 100), # Bybit sometimes takes % or absolute
                'triggerPrice': trigger_price
            }
            order = await retry_async(self.client.create_order, symbol, 'market', side, qty, None, params)
            return {"algo_id": order['id'], "type": "trailing", "ratio": callback_ratio}
        except Exception as e:
            raise TraderError(f"Failed to place trailing order: {e}")

    async def cancel_algo_order(self, algo_id: str, symbol: str) -> None:
        try:
            await retry_async(self.client.cancel_order, algo_id, symbol)
        except Exception as e:
            raise TraderError(f"Failed to cancel order {algo_id}: {e}")

    async def get_algo_state(self, algo_id: str) -> Dict[str, str]:
        try:
            order = await retry_async(self.client.fetch_order, algo_id)
            return {"algoId": str(algo_id), "state": order.get('status', 'unknown')}
        except Exception as e:
            logger.warning(f"Failed to get order state {algo_id}: {e}")
            return {"algoId": str(algo_id), "state": "unknown"}

    async def close(self) -> None:
        if self.client:
            await self.client.close()
