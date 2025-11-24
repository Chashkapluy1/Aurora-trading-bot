"""
OKX Trading Client Wrapper.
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

class OKXTrader:
    """
    Async client for OKX USDT-M Futures trading.
    Wraps CCXT with resilience and specific OKX V5 logic.
    """
    
    def __init__(self, sandbox: bool = False):
        """
        Initializes OKXTrader.
        
        Args:
            sandbox: Force sandbox mode if True.
        """
        try:
            # Force sandbox if config says so
            if settings.use_sandbox:
                sandbox = True
            
            options = {'defaultType': 'swap'}
            
            self.client = ccxt.okx({
                'apiKey': settings.api_keys.okx_api_key,
                'secret': settings.api_keys.okx_secret_key,
                'password': settings.api_keys.okx_passphrase,
                'enableRateLimit': True,
                'options': options
            })
            
            if sandbox:
                self.client.set_sandbox_mode(True)
                # Explicitly set for V5 logic assurance
                self.client.options['defaultType'] = 'swap'
                logger.info("OKXTrader started in SANDBOX / DEMO mode")
            
            self._markets_loaded = False
            logger.info("OKXTrader initialized successfully")
            
        except Exception as e:
            raise TraderError(f"Failed to init OKXTrader: {e}")

    async def get_account_balance(self) -> float:
        """
        Fetches USDT equity (totalEq) or cash balance.
        
        Returns:
            float: Balance in USDT.
        """
        try:
            params = {'ccy': 'USDT'}
            response = await retry_async(
                self.client.private_get_account_balance, 
                params
            )
            
            if response['code'] != '0':
                raise TraderError(f"Balance check failed: {response}")
                
            data = response['data'][0]
            details = data.get('details', [])
            
            # Find USDT detail
            usdt_bal = 0.0
            found = False
            for d in details:
                if d['ccy'] == 'USDT':
                    usdt_bal = float(d.get('cashBal', 0.0))
                    found = True
                    break
            
            if not found:
                # Fallback to totalEq
                usdt_bal = float(data.get('totalEq', 0.0))
                
            return usdt_bal

        except Exception as e:
            raise TraderError(f"Failed to get account balance: {e}")

    async def _ensure_markets(self) -> None:
        """Loads markets if not already loaded."""
        if not self._markets_loaded:
            try:
                await retry_async(self.client.load_markets)
                self._markets_loaded = True
            except Exception as e:
                raise TraderError(f"Failed to load markets: {e}")

    async def get_price(self, symbol: str) -> float:
        """
        Fetches current price (last traded or mid-price).
        """
        try:
            ticker = await retry_async(self.client.fetch_ticker, symbol)
            if ticker and 'last' in ticker and ticker['last'] is not None:
                return float(ticker['last'])
        except Exception as e:
            logger.warning(f"get_price: Ticker failed for {symbol}: {e}")

        # Fallback to OrderBook
        try:
            ob = await retry_async(
                self.client.fetch_order_book, 
                symbol, 
                limit=1
            )
            bid = ob['bids'][0][0] if ob['bids'] else None
            ask = ob['asks'][0][0] if ob['asks'] else None
            if bid and ask:
                return (bid + ask) / 2.0
        except Exception as e:
            logger.warning(f"get_price: OrderBook failed for {symbol}: {e}")

        raise TraderError(f"CRITICAL: Could not fetch price for {symbol}")

    async def get_ohlcv(
        self, 
        symbol: str, 
        timeframe: str, 
        limit: int = 200
    ) -> List[Dict[str, float]]:
        """
        Fetches OHLCV candles.
        
        Returns:
            List of dicts with keys: timestamp, open, high, low, close, volume.
        """
        try:
            raw_candles = await retry_async(
                self.client.fetch_ohlcv, 
                symbol, 
                timeframe, 
                limit=limit
            )
            if not raw_candles:
                raise TraderError(f"Empty OHLCV data for {symbol} {timeframe}")

            formatted_candles = []
            for c in raw_candles:
                formatted_candles.append({
                    "timestamp": int(c[0]),
                    "open": float(c[1]),
                    "high": float(c[2]),
                    "low": float(c[3]),
                    "close": float(c[4]),
                    "volume": float(c[5]),
                })
            
            return formatted_candles
        except Exception as e:
            raise TraderError(f"Failed to get OHLCV for {symbol}: {e}")

    async def set_leverage(self, symbol: str, leverage: int) -> None:
        """Sets leverage for isolated margin mode (long & short)."""
        try:
            if leverage < 1:
                raise TraderError(f"Invalid leverage: {leverage}")
            
            # Set for both sides in Isolated mode
            await retry_async(
                self.client.set_leverage, 
                leverage, 
                symbol, 
                params={'mgnMode': 'isolated', 'posSide': 'long'}
            )
            await retry_async(
                self.client.set_leverage, 
                leverage, 
                symbol, 
                params={'mgnMode': 'isolated', 'posSide': 'short'}
            )
            
        except Exception as e:
            if "not modified" in str(e).lower():
                return
            raise TraderError(f"Failed to set leverage for {symbol}: {e}")

    async def get_position(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Fetches current open position for symbol.
        
        Returns:
            Dict with keys: size, side, entry_price, leverage, unrealized_pnl.
            None if no position.
        """
        await self._ensure_markets()
        try:
            positions = await retry_async(
                self.client.fetch_positions, 
                [symbol]
            )
            for pos in positions:
                # Contract size > 0 indicates active position
                if pos['symbol'] == symbol and float(pos.get('contracts', 0)) > 0:
                    return {
                        "size": float(pos['contracts']),
                        "side": pos['side'], # 'long' or 'short'
                        "entry_price": float(pos.get('entryPrice', 0.0)),
                        "leverage": int(float(pos.get('leverage', 1))),
                        "unrealized_pnl": float(pos.get('unrealizedPnl', 0.0))
                    }
            return None
        except Exception as e:
            raise TraderError(f"Failed to get position for {symbol}: {e}")

    async def market_order(
        self, 
        symbol: str, 
        side: str, 
        qty: float
    ) -> Dict[str, Any]:
        """
        Places a Market Order.
        
        Args:
            side: 'buy' or 'sell'
            qty: Quantity in contracts/coins
        """
        await self._ensure_markets()
        
        if qty <= 0:
            raise TraderError(f"Invalid quantity: {qty}")
        
        try:
            params = {
                "instId": symbol,
                "tdMode": "isolated",
                "side": side,
                "ordType": "market",
                "sz": str(abs(qty))
            }
            
            logger.info(f"Placing MARKET {side} on {symbol} Qty:{qty}")
            response = await retry_async(
                self.client.private_post_trade_order, 
                params
            )
            
            if response['code'] != '0':
                 raise TraderError(f"Market order failed: {response}")
                 
            data = response['data'][0]
            
            price = float(data.get('avgPx') or 0.0)
            filled = float(data.get('accFillSz') or 0.0)
            
            return {
                "order_id": str(data['ordId']),
                "filled": filled,
                "price": price,
                "status": data.get('state', 'unknown'),
                "symbol": symbol,
                "side": side
            }
        except Exception as e:
            raise TraderError(f"Market order failed for {symbol}: {e}")

    # --- ALGO ORDERS (SL/TP/TRAILING) ---

    def parse_algo_response(self, response: Dict[str, Any]) -> str:
        """Extracts algoId from OKX response."""
        try:
            if response['code'] != '0':
                raise TraderError(f"Algo response error code: {response}")
            return response['data'][0]['algoId']
        except (KeyError, IndexError) as e:
            raise TraderError(
                f"Failed to parse algo response: {response} ({e})"
            )

    async def place_conditional_order(
        self,
        symbol: str,
        side: str,
        qty: float,
        trigger_price: float,
        order_type: str = "stop" 
    ) -> Dict[str, Any]:
        """
        Places Conditional Order (SL or TP).
        """
        try:
            params = {
                "instId": symbol,
                "tdMode": "isolated",
                "side": side,
                "ordType": "conditional",
                "sz": str(abs(qty)),
                "triggerPx": str(trigger_price),
                "orderPx": "-1" 
            }
            
            logger.info(
                f"Placing CONDITIONAL ({order_type}) {side} on {symbol}: "
                f"Trigger {trigger_price}"
            )
            response = await retry_async(
                self.client.private_post_trade_order_algo, 
                params
            )
            
            algo_id = self.parse_algo_response(response)
            return {
                "algo_id": algo_id, 
                "type": "conditional", 
                "trigger": trigger_price
            }
            
        except Exception as e:
            raise TraderError(f"Failed to place conditional order: {e}")

    async def place_trailing_order(
        self,
        symbol: str,
        side: str,
        qty: float,
        callback_ratio: float,
        trigger_price: float
    ) -> Dict[str, Any]:
        """
        Places Trailing Stop Order.
        """
        try:
            params = {
                "instId": symbol,
                "tdMode": "isolated",
                "side": side,
                "ordType": "move_order_stop",
                "sz": str(abs(qty)),
                "callbackRatio": str(callback_ratio),
                "triggerPx": str(trigger_price)
            }
            
            logger.info(
                f"Placing TRAILING {side} on {symbol}: "
                f"Ratio {callback_ratio}, Trigger {trigger_price}"
            )
            response = await retry_async(
                self.client.private_post_trade_order_algo, 
                params
            )
            
            algo_id = self.parse_algo_response(response)
            return {
                "algo_id": algo_id, 
                "type": "trailing", 
                "ratio": callback_ratio
            }

        except Exception as e:
            raise TraderError(f"Failed to place trailing order: {e}")

    async def cancel_algo_order(self, algo_id: str, symbol: str) -> None:
        """Cancels a specific algo order."""
        try:
            logger.info(f"Cancelling Algo Order: {algo_id} on {symbol}")
            
            payload = {
                "algo": [
                    {
                        "algoId": str(algo_id),
                        "instId": symbol
                    }
                ]
            }
            
            response = await retry_async(
                self.client.private_post_trade_cancel_algos, 
                payload
            )
            
            if response['code'] != '0':
                 raise TraderError(f"Cancel failed: {response}")
                 
        except Exception as e:
            raise TraderError(f"Failed to cancel algo {algo_id}: {e}")
            
    async def get_algo_state(self, algo_id: str) -> Dict[str, str]:
        """
        Gets algo order state.
        
        Returns:
            Dict with 'algoId' and 'state'.
        """
        try:
            res = await retry_async(
                self.client.private_get_trade_order_algo, 
                {'algoId': str(algo_id)}
            )
            if res['code'] == '0' and res['data']:
                data = res['data'][0]
                return {
                    "algoId": data.get('algoId'),
                    "state": data.get('state', 'unknown')
                }
            return {"algoId": str(algo_id), "state": "unknown"}
        except Exception as e:
            logger.warning(f"Failed to get algo state {algo_id}: {e}")
            return {"algoId": str(algo_id), "state": "unknown"}

    async def close(self) -> None:
        """Closes the client session."""
        if self.client:
            await self.client.close()
