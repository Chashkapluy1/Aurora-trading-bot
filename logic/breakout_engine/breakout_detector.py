from typing import List, Dict

class BreakoutDetector:
    """
    Детектор пробоев уровней.
    """
    def detect_breakout(self, candles: List[Dict]) -> float:
        """
        Возвращает score 0.0 - 1.0
        """
        if not candles or len(candles) < 20:
            return 0.0
            
        # Простая логика: хай за N свечей пробит
        highs = [c['high'] for c in candles[-20:-1]]
        lows = [c['low'] for c in candles[-20:-1]]
        
        if not highs or not lows:
            return 0.0
            
        recent_high = max(highs)
        recent_low = min(lows)
        
        current = candles[-1]
        close = current['close']
        
        score = 0.0
        
        # Пробой вверх
        if close > recent_high:
            score = 0.7
            # Если закрытие сильно выше
            if (close - recent_high) / recent_high > 0.001:
                score += 0.2
                
        # Пробой вниз
        elif close < recent_low:
            score = 0.7
            if (recent_low - close) / recent_low > 0.001:
                score += 0.2
                
        return min(1.0, score)
