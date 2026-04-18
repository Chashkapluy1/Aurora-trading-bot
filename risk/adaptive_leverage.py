import math
import statistics
from typing import List, Dict
from config.loader import x_config
from utils.stability import setup_logger

logger, _ = setup_logger()

class AdaptiveLeverage:
    """
    Модуль расчета адаптивного плеча.
    """
    @staticmethod
    def calculate(impulse: float, breakout: float, reversal: float, trend: float, candles: List[Dict] = None) -> int:
        """
        Рассчитывает плечо на основе силы сигналов и волатильности.
        candles: список свечей для расчета волатильности (опционально).
        """
        base_lev = 1.0
        
        # Взвешиваем вклад каждого компонента
        base_lev += impulse * 5.0
        base_lev += breakout * 4.0
        base_lev += reversal * 3.0
        base_lev += trend * 2.0
        
        # Корректировка по волатильности (если есть свечи)
        vol_penalty = 0.0
        if candles and len(candles) > 20:
            try:
                closes = [c['close'] for c in candles[-20:]]
                if len(closes) > 1:
                    # Расчет относительной волатильности (CV) или ATR
                    # Используем StDev / Mean
                    mean_price = statistics.mean(closes)
                    stdev_price = statistics.stdev(closes)
                    cv = stdev_price / mean_price if mean_price > 0 else 0
                    
                    # Если CV > 0.01 (1%), режем плечо
                    if cv > 0.01:
                        vol_penalty = (cv - 0.01) * 100 * 2 # Примерно -2x за каждый 1% сверх нормы
                        # Ограничим штраф
                        vol_penalty = min(vol_penalty, 5.0)
                        
                    # logger.info(f"Lev calc: CV={cv:.4f}, penalty={vol_penalty:.2f}")
            except Exception as e:
                logger.warning(f"Volatility calc error: {e}")

        final_lev = base_lev - vol_penalty
        
        # Целочисленное значение
        final_lev = int(round(final_lev))
        
        # Лимиты
        min_lev = int(x_config.risk_settings.get("MIN_LEVERAGE", 1))
        # Ensure min_lev is at least 1
        min_lev = max(1, min_lev)
        
        max_lev = int(x_config.risk_settings.get("MAX_LEVERAGE", 20))
        
        # Если AG Mode выключен, режем плечо
        if not x_config.is_ag_mode:
            max_lev = min(max_lev, 10)
            
        result = max(min_lev, min(final_lev, max_lev))
        return result
