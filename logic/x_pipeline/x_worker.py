"""
Aurora-X Main Worker.
Orchestrates the trading cycle: Data -> Strategy -> AI Validation -> Execution.
"""

import asyncio
import time
from typing import List, Dict, Any, Optional
from statistics import mean, stdev
from datetime import datetime

from core.trader import BybitTrader
from core.order_executor import OrderExecutor
from core.db_manager import DBManager
from core.resilience import retry_async, safe_async
from logic.x_pipeline.x_strategy import run_x_pipeline
from logic.x_pipeline.data_provider import XDataProvider
from logic.ai_validator.deepseek_controller import deepseek_controller
from logic.x_pipeline.omni_strategy import OmniStrategy
from logic.x_pipeline.deepseek import DeepSeekValidator
from utils.stability import setup_logger
from config.loader import x_config

logger, error_logger = setup_logger()


class XWorker:
    """
    Main Worker for Aurora-X Strategy.
    """
    def __init__(
        self, 
        trader: BybitTrader, 
        executor: OrderExecutor, 
        db: DBManager
    ):
        self.trader = trader
        self.executor = executor
        self.db = db
        self.provider = XDataProvider(trader)
        self.last_heartbeat = time.time()
        self.last_signal_time = time.time()
        self.deepseek_validator = DeepSeekValidator()

    def _calculate_atr(self, candles: List[Dict], period: int = 14) -> float:
        """Calculates ATR from candles."""
        if len(candles) < period + 1:
            return 0.0
        
        trs = []
        for i in range(1, len(candles)):
            h = candles[i]['high']
            l = candles[i]['low']
            pc = candles[i-1]['close']
            tr = max(h - l, abs(h - pc), abs(l - pc))
            trs.append(tr)
            
        if not trs:
            return 0.0
            
        return mean(trs[-period:])

    def _get_structure_points(self, candles: List[Dict]) -> Dict[str, Any]:
        """
        Finds last structure points (HH, HL, LH, LL candidates).
        """
        highs = [c['high'] for c in candles[-30:]] # Look at last 30
        lows = [c['low'] for c in candles[-30:]]
        
        pivots_h = []
        pivots_l = []
        
        # Find Pivot Highs/Lows (3-bar fractal)
        for i in range(1, len(highs)-1):
            if highs[i] > highs[i-1] and highs[i] > highs[i+1]:
                pivots_h.append(highs[i])
            if lows[i] < lows[i-1] and lows[i] < lows[i+1]:
                pivots_l.append(lows[i])
                
        res = {
            "hh": 0.0, "hl": 0.0, "lh": 0.0, "ll": 0.0,
            "bias": "neutral"
        }
        
        if len(pivots_h) >= 2:
            curr_h = pivots_h[-1]
            prev_h = pivots_h[-2]
            if curr_h > prev_h:
                res["hh"] = curr_h
                res["bias"] = "bullish"
            else:
                res["lh"] = curr_h
                res["bias"] = "bearish"
        elif pivots_h:
            res["hh"] = pivots_h[-1]

        if len(pivots_l) >= 2:
            curr_l = pivots_l[-1]
            prev_l = pivots_l[-2]
            if curr_l > prev_l:
                res["hl"] = curr_l
                if res["bias"] == "bullish": 
                    res["bias"] = "strong_bullish"
            else:
                res["ll"] = curr_l
                if res["bias"] == "bearish": 
                    res["bias"] = "strong_bearish"
        elif pivots_l:
            res["ll"] = pivots_l[-1]
            
        return res

    def _build_full_context(
        self, 
        symbol: str, 
        tf_data: Dict[str, Any], 
        decision: Dict[str, Any], 
        position: Any
    ) -> Dict[str, Any]:
        """
        Builds comprehensive JSON context for DeepSeek analysis.
        """
        candles_1m = tf_data.get("tf_1m", [])
        candles_5m = tf_data.get("tf_5m", [])
        
        if not candles_1m or len(candles_1m) < 50:
            return {}

        current_price = candles_1m[-1]['close']
        now_ts = datetime.now().isoformat()
        
        # --- Price Action ---
        open_1m = candles_1m[-1]['open']
        pct_1m = (current_price - open_1m) / open_1m if open_1m else 0
        
        idx_5m = max(0, len(candles_1m) - 5)
        open_5m = candles_1m[idx_5m]['open']
        pct_5m = (current_price - open_5m) / open_5m if open_5m else 0
        
        atr_14 = self._calculate_atr(candles_1m, 14)
        atr_50 = self._calculate_atr(candles_1m, 50)
        
        # --- Trend & Structure ---
        closes = [c['close'] for c in candles_1m]
        sma_20 = mean(closes[-20:])
        sma_50 = mean(closes[-50:]) if len(closes) >= 50 else sma_20
        
        trend_dir = "bullish" if sma_20 > sma_50 else "bearish"
        # Simple slope approximation
        trend_slope = (
            (sma_20 - closes[-20]) / closes[-20] if closes[-20] else 0
        )
        trend_str = decision.get("trend_score", 0.5)

        structure = self._get_structure_points(candles_1m)
        
        # --- Impulse ---
        start_3 = closes[-4] if len(closes) > 3 else closes[0]
        velocity = (
            (current_price - start_3) / start_3 * 100 if start_3 else 0
        )
        
        prev_start_3 = closes[-7] if len(closes) > 6 else closes[0]
        prev_end_3 = closes[-4]
        prev_vel = (
            (prev_end_3 - prev_start_3) / prev_start_3 * 100 
            if prev_start_3 else 0
        )
        acceleration = velocity - prev_vel
        
        impulse_score = decision.get("impulse_score", 0.0)
        
        # --- Breakout ---
        breakout_score = decision.get("breakout_score", 0.0)
        breakout_confirmed = breakout_score > 0.6
        
        highs_20 = [c['high'] for c in candles_1m[-20:]]
        max_h = max(highs_20) if highs_20 else current_price
        breakout_dist = (
            (current_price - max_h) / max_h if max_h else 0
        )
        is_breakout = current_price >= max_h
        
        # --- Volume ---
        vols = [c['volume'] for c in candles_1m[-20:]]
        avg_vol = mean(vols) if vols else 1.0
        cur_vol = candles_1m[-1]['volume']
        vol_ratio = cur_vol / avg_vol if avg_vol > 0 else 0
        vol_spike = vol_ratio > 2.5
        
        # --- Volatility ---
        std_1m = stdev(closes[-20:]) if len(closes) > 1 else 0
        vol_score = atr_14 / current_price if current_price else 0
        
        # --- Market Regime ---
        if vol_score < 0.0005:
            regime_label = "range"
        elif vol_score > 0.002 or abs(pct_5m) > 0.005:
            regime_label = "trend"
        else:
            regime_label = "chop"
            
        regime_conf = 0.8 
        
        # --- Position ---
        in_pos = False
        pos_size = 0.0
        entry_px = 0.0
        pos_side = "none"
        
        if position:
             sz = float(position.get('size', 0))
             if sz > 0:
                 in_pos = True
                 pos_size = sz
                 entry_px = float(position.get('entry_price', 0))
                 pos_side = position.get('side', 'net')

        # --- Risk ---
        leverage = decision.get("leverage", 1)
        sl_dist = atr_14 * 1.5 
        
        # --- Scores ---
        final_score = decision.get("final_score", 0.0)
        reversal_score = decision.get("reversal_score", 0.0)

        # --- Construct JSON ---
        raw_context = {
            "symbol": symbol,
            "timestamp": now_ts,
            # PRICE ACTION
            "price": current_price,
            "price_change_pct_1m": pct_1m,
            "price_change_pct_5m": pct_5m,
            "atr_14": atr_14,
            "atr_50": atr_50,
            # STRUCTURE
            "structure": {
                "hh": structure["hh"],
                "hl": structure["hl"],
                "lh": structure["lh"],
                "ll": structure["ll"],
                "bias": structure["bias"]
            },
            # TREND
            "trend": {
                "direction": trend_dir,
                "strength": trend_str,
                "slope": trend_slope
            },
            # IMPULSE
            "impulse": {
                "impulse_score": impulse_score,
                "strength": impulse_score,
                "velocity": velocity,
                "acceleration": acceleration
            },
            # BREAKOUT
            "breakout": {
                "is_breakout": is_breakout,
                "confirmed": breakout_confirmed,
                "distance": breakout_dist
            },
            # VOLUME
            "volume": {
                "current_volume": cur_vol,
                "average_volume": avg_vol,
                "volume_spike": vol_spike,
                "ratio": vol_ratio
            },
            # VOLATILITY
            "volatility": {
                "volatility_score": vol_score,
                "std_1m": std_1m,
                "atr": atr_14
            },
            # MARKET REGIME
            "regime": {
                "label": regime_label,
                "confidence": regime_conf
            },
            # TFAS
            "tfas": {
                "trend": trend_str,
                "force": impulse_score, 
                "acceleration": acceleration, 
                "structure": 0.0, 
                "total": final_score 
            },
            # SCORES
            "scores": {
                "final": final_score,
                "impulse": impulse_score,
                "breakout": breakout_score,
                "reversal": reversal_score,
                "trend": trend_str
            },
            # POSITION
            "position": {
                "in_position": in_pos,
                "side": pos_side,
                "entry_price": entry_px,
                "size": pos_size
            },
            # RISK
            "risk": {
                "max_risk_pct": x_config.risk_settings.get("RISK_PER_TRADE_PCT", 0.01),
                "leverage": leverage,
                "sl_distance": sl_dist
            },
            # CANDLES (Truncated)
            "candles_1m": candles_1m[-20:],
            "candles_5m": candles_5m[-10:]
        }
        
        # Flattened keys for Controller
        raw_context["impulse_strength"] = impulse_score
        raw_context["breakout_confirmed"] = breakout_confirmed
        raw_context["volume_spike"] = vol_spike
        raw_context["regime_label"] = regime_label
        raw_context["final_score"] = final_score
        raw_context["price_change_pct_5m"] = pct_5m
        raw_context["in_position"] = in_pos

        return raw_context

    async def process_cycle(self, symbol: str) -> None:
        """
        Executes one full trading cycle for a symbol.
        """
        # Heartbeat check
        if time.time() - self.last_heartbeat > 60:
            logger.info(
                f"❤️ XWorker alive {symbol}. "
                f"Last signal: {time.time() - self.last_signal_time:.0f}s ago"
            )
            self.last_heartbeat = time.time()

        try:
            # 1. Fetch Data
            tf_data = await asyncio.wait_for(
                retry_async(self.provider.get_data, symbol), 
                timeout=20
            )
            
            # 2. Run Strategy (OMNI MODE)
            decision = await OmniStrategy.get_signal(symbol, tf_data.get("tf_1m", []))
            
            # Fallback to X-Pipeline if Omni skips but we want extra checks
            if decision.get("direction") == "skip":
                 async def strategy_wrapper() -> Dict[str, Any]:
                     return await run_x_pipeline(symbol, tf_data)
                 x_decision = await safe_async(lambda: asyncio.wait_for(strategy_wrapper(), timeout=15))
                 if x_decision: decision = x_decision
            
            if not decision:
                return
            
            direction = decision.get("direction", "skip")
            score = decision.get("final_score", 0.0)
            leverage = decision.get("leverage", 1)

            # --- GATEKEEPER 1: Machine Signal Strength ---
            if score < 0.50:
                if direction != "skip":
                    logger.debug(
                        f"📉 Signal Weak (Score {score:.2f} < 0.50). AI Skip."
                    )
                direction = "skip"
            
            else:
                # 3. Get Position
                pos = await safe_async(self.trader.get_position, symbol)
                
                # 4. Build Context
                raw_context = self._build_full_context(
                    symbol, tf_data, decision, pos
                )
                decision["raw_context_full"] = raw_context

                # --- DeepSeek Integration ---
                should_call = await deepseek_controller.should_call_deepseek(
                    symbol=symbol,
                    raw_context=raw_context
                )
                
                if should_call:
                    ai_decision = await self.deepseek_validator.validate(
                        symbol, 
                        raw_context
                    )
                    if ai_decision != "skip":
                        direction = ai_decision
                    else:
                        direction = "skip"
                else:
                    direction = "skip"

            self.last_signal_time = time.time()
            
            # 5. Execute Signal
            # В БД записывается ТОЛЬКО когда реально открывается позиция (в order_executor.save_trade)
            # Не записываем каждый цикл или сигнал, только реальные сделки
            if direction in ["long", "short"]:
                logger.info(
                    f"✅ SIGNAL {symbol}: {direction.upper()} "
                    f"(Score: {score:.2f}, x{leverage})"
                )
                
                # Verify position locally
                if "raw_context_full" in decision:
                     pos_info = decision["raw_context_full"].get("position", {})
                     if pos_info.get("in_position"):
                         p_side = pos_info.get("side")
                         if p_side == direction:
                             logger.info(
                                 f"⚠ Position {direction} already open. Skipping."
                             )
                             return
                         else:
                             logger.info(
                                 "⚠ Opposite position open. Skipping."
                             )
                             return

                await safe_async(
                    self.executor.execute_signal_x_mode,
                    symbol=symbol,
                    side=direction,
                    leverage=leverage,
                    pipeline_info=decision
                )
            else:
                 if direction != "skip":
                     logger.info(f"Worker skipped: {direction}")

        except asyncio.TimeoutError:
            error_logger.error(f"Worker Timeout {symbol}")
            await asyncio.sleep(1)
        except Exception as e:
            error_logger.error(f"Worker Error {symbol}: {e}", exc_info=True)
            await asyncio.sleep(1)
