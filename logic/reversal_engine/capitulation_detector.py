"""
Детектор капитуляции (Capitulation Detector).

Определяет панические распродажи или покупки (кульминация тренда).
"""

from typing import List, Dict, Any
from utils.stability import setup_logger
from config.loader import x_config

logger, error_logger = setup_logger()

ENGINE_SETTINGS = x_config.engine_settings.get("REVERSAL", {})
CAPITULATION_LOOKBACK = ENGINE_SETTINGS.get("CAPITULATION_LOOKBACK", 10)


def detect_capitulation(
    candles: List[Dict[str, Any]]
) -> float:
    """
    Определяет признаки капитуляции.
    """
    try:
        if not candles or len(candles) < CAPITULATION_LOOKBACK:
            return 0.0

        current = candles[-1]
        
        current_vol = float(current.get("volume", 0))
        history = candles[-(CAPITULATION_LOOKBACK+1):-1]
        vols = [float(c.get("volume", 0)) for c in history]
        
        if not vols:
            return 0.0
            
        avg_vol = sum(vols) / len(vols)
        
        vol_ratio = 0.0
        if avg_vol > 0:
            vol_ratio = current_vol / avg_vol

        current_high = float(current.get("high", 0))
        current_low = float(current.get("low", 0))
        current_range = current_high - current_low
        
        ranges = [
            float(c.get("high", 0)) - float(c.get("low", 0)) 
            for c in history
        ]
        avg_range = sum(ranges) / len(ranges) if ranges else 1.0
        
        range_ratio = 0.0
        if avg_range > 0:
            range_ratio = current_range / avg_range

        if range_ratio > 3.0 and vol_ratio > 3.0:
            return 1.0
        elif range_ratio > 2.0 and vol_ratio > 2.0:
            return 0.7
        elif range_ratio > 1.5 and vol_ratio > 1.5:
            return 0.4
        
        return 0.0

    except Exception as e:
        error_logger.error(f"Capitulation error: {e}")
        return 0.0
