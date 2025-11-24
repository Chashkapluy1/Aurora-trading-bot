"""
Order Execution Engine.
Handles trade execution, exits (SL/TP/Trailing), and monitoring.
"""

import asyncio
from typing import Dict, Any, Optional
from core.trader import OKXTrader
from core.db_manager import DBManager
from core.exceptions import ExecutorError, TraderError
from risk.intelligent_position_sizing import calculate_smart_position_size
from config.loader import x_config
from utils.stability import setup_logger
from core.resilience import retry_async, safe_async

logger, error_logger = setup_logger()


class OrderExecutor:
    """
    Executes trades in X-Mode.
    Handles Market entries and Algo exits with Soft-OCO monitoring.
    """
    def __init__(self, trader: OKXTrader, db: DBManager):
        self.trader = trader
        self.db = db

    async def execute_signal_x_mode(
        self, 
        symbol: str, 
        side: str, 
        leverage: int, 
        pipeline_info: Dict[str, Any]
    ) -> None:
        """
        Executes a trading signal.
        
        Steps:
        1. Set leverage.
        2. Calculate position size.
        3. Execute Market Entry.
        4. Place Algo Exits (SL/TP/Trailing).
        5. Start Monitoring.
        6. Log to DB.
        """
        try:
            logger.info(f"⚡ EXECUTING {symbol} {side} x{leverage}...")
            
            # 1. Leverage (Retry)
            await retry_async(self.trader.set_leverage, symbol, leverage)
            
            # 2. Data for sizing
            price = await retry_async(self.trader.get_price, symbol)
            equity = 1000.0 # Default fallback
            
            try:
                bal = await safe_async(
                    self.trader.client.fetch_balance, 
                    {'type': 'swap'}
                )
                if bal and 'USDT' in bal:
                    equity = float(bal['USDT']['total'])
            except Exception as e:
                logger.warning(f"Balance fetch failed, using default equity: {e}")

            # Get Market Info for Precision
            min_qty_step = 0.0
            try:
                market = self.trader.client.market(symbol)
                if market:
                    min_qty_step = market.get('precision', {}).get('amount', 0.0)
            except Exception as e:
                logger.warning(
                    f"Could not get market precision for {symbol}: {e}"
                )

            # 3. Sizing
            qty = calculate_smart_position_size(
                symbol, price, equity, leverage, min_qty=min_qty_step
            )
            
            if qty <= 0:
                logger.warning(f"Qty 0 for {symbol}, aborting execution.")
                return

            # 4. Market Entry (Retry Critical)
            if x_config.is_live_trading:
                # Execute Market Order
                order_result = await retry_async(
                    self.trader.market_order, 
                    symbol, side, qty
                )
                
                entry_price = order_result['price']
                real_qty = float(order_result['filled'])
                
                if real_qty <= 0:
                    # Verify position if fill report is delayed
                    pos = await retry_async(self.trader.get_position, symbol)
                    if pos and pos['size'] > 0:
                        real_qty = pos['size']
                        entry_price = pos['entry_price']
                    else:
                        raise ExecutorError(
                            f"Entry failed or no position found for {symbol}"
                        )

                logger.info(
                    f"✅ Entry Filled: {symbol} {side} @ {entry_price} "
                    f"(Qty: {real_qty})"
                )
                
                # 5. Place Exits (SL / TP / Trailing)
                try:
                    algo_ids = await self._place_exit_orders(
                        symbol, side, real_qty, entry_price
                    )
                except Exception as e:
                    error_logger.error(f"Failed to place exit orders: {e}")
                    # Critical error, position is unprotected!
                    # Ideally should close position immediately, but for now raising.
                    raise ExecutorError(
                        f"Critical: Failed to place exits for {symbol}: {e}"
                    )
                
                # 6. Start Soft-OCO Monitor
                # Only if SL and TP exists
                if algo_ids.get('sl') and algo_ids.get('tp'):
                    asyncio.create_task(self.monitor_orders(
                        symbol, 
                        algo_ids.get('sl'), 
                        algo_ids.get('tp'), 
                        algo_ids.get('trailing')
                    ))
                
                # 7. DB Save
                trade_data = {
                    "symbol": symbol,
                    "side": side,
                    "entry_price": entry_price,
                    "quantity": real_qty,
                    "leverage": leverage,
                    "strategy_info": {
                        **pipeline_info,
                        "algo_orders": algo_ids
                    }
                }
                await self.db.save_trade(trade_data)
                
            else:
                # Simulation Mode Log
                logger.info(f"[SIM] {symbol} {side} Qty:{qty} Lev:{leverage}")

        except ExecutorError as e:
            error_logger.error(f"Execution ExecutorError: {e}")
            raise 
        except TraderError as e:
            error_logger.error(f"Execution TraderError: {e}")
            raise
        except Exception as e:
            error_logger.error(f"Execution Critical: {e}", exc_info=True)
            raise ExecutorError(f"Execution Critical: {e}")

    async def _place_exit_orders(
        self, 
        symbol: str, 
        entry_side: str, 
        qty: float, 
        entry_price: float
    ) -> Dict[str, str]:
        """
        Places a group of exit orders (SL, TP, Trailing).
        Returns dictionary of algo_ids.
        """
        algo_ids = {}
        exit_side = 'sell' if entry_side == 'long' else 'buy'
        
        sl_conf = x_config.execution.get("SL_TP", {})
        sl_pct = sl_conf.get("STOP_LOSS_PCT", 0.003)
        tp_pct = sl_conf.get("TAKE_PROFIT_PCT", 0.007)
        
        # 1. Calculate Prices
        if entry_side == 'long':
            sl_price = entry_price * (1 - sl_pct)
            tp_price = entry_price * (1 + tp_pct)
        else:
            sl_price = entry_price * (1 + sl_pct)
            tp_price = entry_price * (1 - tp_pct)
            
        # 2. Place Conditional SL
        sl_res = await retry_async(
            self.trader.place_conditional_order, 
            symbol, exit_side, qty, sl_price, "stop"
        )
        algo_ids['sl'] = sl_res['algo_id']
        logger.info(f"SL order placed: {sl_res['algo_id']}")

        # 3. Place Conditional TP
        tp_res = await retry_async(
            self.trader.place_conditional_order,
            symbol, exit_side, qty, tp_price, "take_profit"
        )
        algo_ids['tp'] = tp_res['algo_id']
        logger.info(f"TP order placed: {tp_res['algo_id']}")

        # 4. Place Trailing Stop (if enabled)
        trailing_conf = x_config.execution.get("TRAILING", {})
        if trailing_conf.get("ENABLED", False):
            try:
                ratio = trailing_conf.get("OFFSET", 0.005)
                act_pct = trailing_conf.get("ACTIVATION_THRESHOLD", 0.0)
                
                activation_px = None
                if act_pct > 0:
                    if entry_side == 'long':
                        activation_px = entry_price * (1 + act_pct)
                    else:
                        activation_px = entry_price * (1 - act_pct)
                
                # OKX Trigger: if activation is set, use it, else start trailing from entry?
                # Usually for 'move_order_stop', triggerPx is activation price.
                trigger_px_val = activation_px if activation_px else entry_price

                trail_res = await retry_async(
                    self.trader.place_trailing_order,
                    symbol, exit_side, qty, ratio, trigger_px_val
                )
                algo_ids['trailing'] = trail_res['algo_id']
                logger.info(f"Trailing order placed: {trail_res['algo_id']}")
                
            except Exception as e:
                error_logger.error(f"Failed to place Trailing: {e}")
                # Non-critical failure, continue

        return algo_ids

    async def monitor_orders(
        self, 
        symbol: str, 
        sl_algo: str, 
        tp_algo: str, 
        trailing_algo: Optional[str] = None
    ) -> None:
        """
        Soft-OCO Monitoring Loop.
        Cancels other orders if one is triggered.
        """
        logger.info(
            f"Started Soft-OCO monitor for {symbol} "
            f"(SL:{sl_algo}, TP:{tp_algo}, TR:{trailing_algo})"
        )
        active = True
        check_interval = 3
        
        while active:
            try:
                orders_to_check = {'sl': sl_algo, 'tp': tp_algo}
                if trailing_algo:
                    orders_to_check['trailing'] = trailing_algo
                    
                triggered_type = None
                
                for o_type, o_id in orders_to_check.items():
                    res = await safe_async(self.trader.get_algo_state, o_id)
                    
                    if not res or not res.get('state'):
                        continue
                        
                    state = res['state']

                    # Triggered/Filled means the order executed
                    if state in ['triggered', 'filled', 'effective']: 
                        # 'effective' usually means active for trailing, but sometimes used for triggered
                        # Focusing on 'triggered' and 'filled'
                        if state in ['triggered', 'filled']:
                            triggered_type = o_type
                            break
                
                if triggered_type:
                    logger.info(
                        f"{triggered_type.upper()} triggered -> cleanup others."
                    )
                    
                    ids_to_cancel = []
                    if triggered_type == 'sl':
                        ids_to_cancel.append(tp_algo)
                        if trailing_algo: 
                            ids_to_cancel.append(trailing_algo)
                            
                    elif triggered_type == 'tp':
                        ids_to_cancel.append(sl_algo)
                        if trailing_algo: 
                            ids_to_cancel.append(trailing_algo)
                            
                    elif triggered_type == 'trailing':
                        ids_to_cancel.append(sl_algo)
                        ids_to_cancel.append(tp_algo)
                    
                    if ids_to_cancel:
                        for aid in ids_to_cancel:
                            await safe_async(
                                self.trader.cancel_algo_order, aid, symbol
                            )
                    
                    active = False
                    break
                
                await asyncio.sleep(check_interval)
                
            except Exception as e:
                error_logger.error(f"Monitor error loop: {e}")
                await asyncio.sleep(5)
