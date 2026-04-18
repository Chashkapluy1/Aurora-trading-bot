"""
DeepSeek AI Controller.
Manages when to call the expensive AI validation to optimize costs and latency.
"""

import time
from typing import Dict, Any, List, Optional
from config.loader import x_config
from utils.stability import setup_logger

logger, _ = setup_logger()

class DeepSeekController:
    """
    Gatekeeper for DeepSeek API calls.
    Evaluates market conditions to decide if AI analysis is worth the cost.
    """
    _instance: Optional['DeepSeekController'] = None
    _last_calls: Dict[str, float] = {}

    def __new__(cls) -> 'DeepSeekController':
        if cls._instance is None:
            cls._instance = super(DeepSeekController, cls).__new__(cls)
        return cls._instance

    def get_volatility_state(self, candles: List[Dict[str, Any]]) -> Dict[str, bool]:
        """
        Evaluates volatility state.
        
        Returns:
            Dict with keys:
            - "spike": True if volatility is abnormally high.
            - "low": True if volatility is dangerously low (flat).
        """
        if not candles or len(candles) < 20:
            return {"spike": False, "low": True}

        # Simplified ATR-like calculation (High - Low)
        ranges = [c['high'] - c['low'] for c in candles[-10:]]
        avg_range = sum(ranges) / len(ranges) if ranges else 0
        current_range = candles[-1]['high'] - candles[-1]['low']
        
        # Relative Volatility Spike (> 2x average)
        spike = current_range > (avg_range * 2.0)
        
        # Absolute low volatility check
        closes = [c['close'] for c in candles]
        avg_price = sum(closes[-10:]) / 10
        avg_range_pct = avg_range / avg_price if avg_price > 0 else 0
        
        # Threshold: < 0.05% average range is very low (flat)
        low = avg_range_pct < 0.0005

        return {"spike": spike, "low": low}

    def is_price_move_significant(self, candles: List[Dict[str, Any]]) -> bool:
        """
        Checks if price moved significantly from local average.
        Uses DEEPSEEK_TRIGGER_MOVE from config.
        """
        if not candles or len(candles) < 20:
            return False

        trigger_pct = getattr(x_config, "DEEPSEEK_TRIGGER_MOVE", 0.012)
        if trigger_pct is None: 
            trigger_pct = 0.012

        current_close = candles[-1]['close']
        
        # Local consolidation average (last 10 candles excluding current)
        past_closes = [c['close'] for c in candles[-11:-1]]
        if not past_closes:
            return False
            
        avg_price = sum(past_closes) / len(past_closes)
        move_pct = abs(current_close - avg_price) / avg_price
        
        return move_pct >= trigger_pct

    async def should_call_deepseek(
        self, 
        symbol: str, 
        raw_context: Dict[str, Any]
    ) -> bool:
        """
        Determines whether to invoke DeepSeek AI analysis.
        
        Args:
            symbol: Trading pair symbol.
            raw_context: Full market context dict built by XWorker.
            
        Returns:
            bool: True if AI should be called, False otherwise.
        """
        current_time = time.time()
        
        # 1. Rate Limiting (30 sec per symbol)
        last_call = self._last_calls.get(symbol, 0)
        if current_time - last_call < 30:
            logger.debug(
                f"[DeepSeek] SKIPPED for {symbol} because RateLimit "
                f"(last call {current_time - last_call:.1f}s ago)"
            )
            return False

        # 2. Position Check (Don't analyze if already in trade)
        if raw_context.get("in_position", False):
            logger.debug(
                f"[DeepSeek] SKIPPED for {symbol} because Position Open"
            )
            return False

        # 3. Extract Metrics
        impulse_strength = raw_context.get("impulse_strength", 0.0) 
        breakout_confirmed = raw_context.get("breakout_confirmed", False)
        volume_spike = raw_context.get("volume_spike", False)
        regime_label = raw_context.get("regime_label", "unknown")
        final_score = raw_context.get("final_score", 0.0)
        
        # Price Move Check (calculated in XWorker or re-verified here?)
        # Worker passes price_change_pct_5m
        price_change_pct_5m = raw_context.get("price_change_pct_5m", 0.0)
        
        trigger_move = getattr(x_config, "DEEPSEEK_TRIGGER_MOVE", 0.012)
        is_significant_move = abs(price_change_pct_5m) >= trigger_move
        
        # 4. Evaluate Conditions
        reasons = []
        
        # Condition A: Score must be high
        if final_score < 0.82:
            reasons.append(f"LowScore({final_score:.2f})")
            
        # Condition B: Must be in Trend
        if regime_label != "trend":
            reasons.append(f"Regime({regime_label})")
            
        # Condition C: Significant movement
        if not is_significant_move:
            reasons.append(f"SmallMove({price_change_pct_5m:.2%})")
            
        # Condition D: Volume confirmation
        if not volume_spike:
            reasons.append("NoVolSpike")
        
        # Condition E: Logic Trigger (Strong Impulse OR Breakout)
        # Assuming strength > 0.5 is significant
        has_strong_impulse = impulse_strength > 0.5 
        
        if not (has_strong_impulse or breakout_confirmed):
            reasons.append("NoImpulseOrBreakout")

        if not reasons:
            # All conditions met -> Call AI
            self._last_calls[symbol] = current_time
            logger.info(
                f"[DeepSeek] CALLED for {symbol} | "
                f"Score={final_score:.2f}, Regime={regime_label}, "
                f"Move={price_change_pct_5m:.2%}"
            )
            return True
        else:
            # Log debug reason for skip
            logger.debug(
                f"[DeepSeek] SKIPPED for {symbol}: {', '.join(reasons)}"
            )
            return False

# Global instance
deepseek_controller = DeepSeekController()
