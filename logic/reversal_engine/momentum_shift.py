"""
Детектор смены импульса (Momentum Shift).

Использует RSI и MACD (упрощенно) для определения дивергенций и разворотов.
"""

from typing import List, Dict, Any
from utils.stability import setup_logger
from config.loader import x_config

logger, error_logger = setup_logger()

ENGINE_SETTINGS = x_config.engine_settings.get("REVERSAL", {})
MOMENTUM_PERIOD = ENGINE_SETTINGS.get("MOMENTUM_PERIOD", 14)


def calculate_rsi(prices: List[float], period: int = 14) -> float:
    """Простой расчет RSI."""
    if len(prices) < period + 1:
        return 50.0

    deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    gains = [d for d in deltas if d > 0]
    losses = [abs(d) for d in deltas if d < 0]

    avg_gain = sum(gains) / period if gains else 0.0
    avg_loss = sum(losses) / period if losses else 0.0

    if avg_loss == 0:
        return 100.0
    
    rs = avg_gain / avg_loss
    return 100.0 - (100.0 / (1.0 + rs))


def detect_momentum_shift(
    candles: List[Dict[str, Any]]
) -> float:
    """
    Определяет вероятность разворота на основе Momentum.
    """
    try:
        if not candles or len(candles) < MOMENTUM_PERIOD + 5:
            return 0.0

        closes = [float(c.get("close", 0)) for c in candles]
        
        current_rsi = calculate_rsi(closes, MOMENTUM_PERIOD)
        
        score = 0.0
        
        if current_rsi > 75: 
            score = (current_rsi - 75) / 25.0
        elif current_rsi < 25:
            score = (25 - current_rsi) / 25.0
            
        return min(1.0, max(0.0, score))

    except Exception as e:
        error_logger.error(f"Momentum error: {e}")
        return 0.0
