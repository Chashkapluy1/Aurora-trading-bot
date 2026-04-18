"""
X-Strategy Pipeline.
Orchestrates different analytical engines to generate trading signals.
"""

from typing import Dict, Any
from logic.impulse_engine.impulse_detector import ImpulseDetector
from logic.breakout_engine.breakout_detector import BreakoutDetector
from logic.reversal_engine import calculate_reversal_score
from logic.reversal_engine.liquidation_map import build_liquidation_map
from logic.reversal_engine.capitulation_detector import detect_capitulation
from logic.reversal_engine.momentum_shift import detect_momentum_shift

from logic.x_pipeline.tfas import TFAS
from logic.x_pipeline.filters import is_trash_market
from risk.adaptive_leverage import AdaptiveLeverage
from utils.stability import setup_logger

logger, _ = setup_logger()

async def run_x_pipeline(
    symbol: str, 
    tf_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Executes the complete X-Strategy analysis cycle.
    
    Args:
        symbol: Trading pair symbol.
        tf_data: Dictionary with candle data (tf_1m, etc.).
        
    Returns:
        Dict containing signal decision, scores, and context.
    """
    candles_1m = tf_data.get("tf_1m", [])
    
    # 1. Filter Trash Markets
    try:
        if is_trash_market(candles_1m):
            return {
                "direction": "skip",
                "final_score": 0.0,
                "reason": ["Trash Market"],
                "raw_context": {}
            }
    except Exception as e:
        logger.warning(f"Trash filter error for {symbol}: {e}")
        return {
            "direction": "skip", 
            "final_score": 0.0, 
            "reason": ["Filter Error"]
        }

    # 2. Initialize Engines
    imp_det = ImpulseDetector()
    brk_det = BreakoutDetector()
    
    # 3. Analyze
    impulse = imp_det.detect_impulse(candles_1m)
    breakout = brk_det.detect_breakout(candles_1m)
    
    # Reversal Composite Analysis
    # Note: Liquidation map is a fallback (0.0) for v1.0 (No Orderbook Stream)
    lmap = build_liquidation_map({}, 0.0)
    liq_conc = 0.0
    if lmap:
        liq_conc = max(
            lmap.get('long_liq_intensity', 0.0), 
            lmap.get('short_liq_intensity', 0.0)
        )
        
    cap = detect_capitulation(candles_1m)
    mom = detect_momentum_shift(candles_1m)
    
    reversal = calculate_reversal_score(liq_conc, cap, mom)
    
    # Trend Analysis (Simplified for v1.0)
    # Uses neutral bias (0.5) to let Impulse/Breakout drive the signal
    trend = 0.5 
    
    # 4. TFAS Scoring
    final_score = TFAS.calculate_final_score(
        impulse, breakout, reversal, trend
    )
    
    scores = {
        "impulse": impulse,
        "breakout": breakout,
        "reversal": reversal,
        "trend": trend,
        "final": final_score
    }
    
    # 5. Initial Direction Determination
    # Determine bias based on trend/impulse for preliminary direction
    initial_direction = "skip"
    
    # Using a lower threshold for initial candidate selection
    # The strict 0.82 check happens in XWorker Gatekeeper
    if final_score >= 0.60:
        if trend >= 0.5:
             initial_direction = "long"
        else:
             initial_direction = "short"

    # 6. Calculate Leverage
    leverage = AdaptiveLeverage.calculate(
        impulse, breakout, reversal, trend, candles=candles_1m
    )
    
    return {
        "direction": initial_direction,
        "impulse_score": impulse,
        "breakout_score": breakout,
        "reversal_score": reversal,
        "trend_score": trend,
        "final_score": final_score,
        "leverage": leverage,
        "reasons": [f"TFAS Score {final_score:.2f}"],
        "raw_context": {
             "tf_data": tf_data,
             "scores": scores,
             "candles_1m": candles_1m
        }
    }
