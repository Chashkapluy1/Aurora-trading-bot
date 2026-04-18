"""
Карта ликвидаций (Liquidation Map).
"""

from typing import List, Dict, Any
from utils.stability import setup_logger
from config.loader import x_config

logger, error_logger = setup_logger()

ENGINE_SETTINGS = x_config.engine_settings.get("REVERSAL", {})
LIQUIDATION_THRESHOLD = ENGINE_SETTINGS.get("LIQUIDATION_THRESHOLD", 100000)


def build_liquidation_map(
    orderbook: Dict[str, Any],
    current_price: float
) -> Dict[str, float]:
    """
    Строит карту ликвидаций на основе стакана (упрощенно).
    """
    try:
        if not orderbook:
            return {"long_liq_intensity": 0.0, "short_liq_intensity": 0.0}

        bids = orderbook.get("bids", [])
        asks = orderbook.get("asks", [])

        max_bid_vol = 0.0
        max_ask_vol = 0.0

        for price, vol in bids[:20]: 
            if vol > max_bid_vol:
                max_bid_vol = vol
        
        for price, vol in asks[:20]:
            if vol > max_ask_vol:
                max_ask_vol = vol
        
        long_liq_score = min(1.0, max_bid_vol / LIQUIDATION_THRESHOLD)
        short_liq_score = min(1.0, max_ask_vol / LIQUIDATION_THRESHOLD)

        return {
            "long_liq_intensity": long_liq_score,
            "short_liq_intensity": short_liq_score
        }

    except Exception as e:
        error_logger.error(f"Liq map error: {e}")
        return {"long_liq_intensity": 0.0, "short_liq_intensity": 0.0}
