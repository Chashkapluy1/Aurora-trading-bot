from typing import List, Dict
from statistics import mean

class ImpulseDetector:
    """
    Детектор импульсных движений.
    """
    def detect_impulse(self, candles: List[Dict]) -> float:
        """
        Возвращает score 0.0 - 1.0
        """
        if not candles or len(candles) < 5:
            return 0.0
            
        # 1. Velocity (Скорость изменения цены)
        closes = [c['close'] for c in candles[-3:]]
        velocity = (closes[-1] - closes[0]) / closes[0] * 100 # % change
        
        # 2. Volume Spike
        vols = [c['volume'] for c in candles[-20:]]
        avg_vol = mean(vols[:-1]) if len(vols) > 1 else 1.0
        cur_vol = vols[-1]
        vol_spike = cur_vol / avg_vol if avg_vol > 0 else 1.0
        
        # Оценка
        score = 0.0
        
        # Сильное движение (>0.2% за 3 свечи для 1m это много)
        if abs(velocity) > 0.2:
            score += 0.4
        if abs(velocity) > 0.5:
            score += 0.2
            
        # Объем
        if vol_spike > 2.0:
            score += 0.2
        if vol_spike > 5.0:
            score += 0.2
            
        return min(1.0, score)
