"""
Reversal Engine - модуль для детекции разворотов тренда.
"""

from logic.reversal_engine.liquidation_map import build_liquidation_map
from logic.reversal_engine.capitulation_detector import detect_capitulation
from logic.reversal_engine.momentum_shift import detect_momentum_shift

# Порог для допуска сделки
REVERSAL_THRESHOLD = 0.70

def calculate_reversal_score(
    liquidation_score: float,
    capitulation_score: float,
    momentum_score: float
) -> float:
    """
    Рассчитывает общий score разворота на основе всех метрик.
    """
    weights = {
        "liquidation": 0.35,
        "capitulation": 0.35,
        "momentum": 0.30
    }
    
    score = (
        liquidation_score * weights["liquidation"] +
        capitulation_score * weights["capitulation"] +
        momentum_score * weights["momentum"]
    )
    
    return min(1.0, max(0.0, score))
