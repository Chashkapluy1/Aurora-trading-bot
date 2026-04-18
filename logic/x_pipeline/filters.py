from typing import List, Dict
from statistics import mean
from config.loader import x_config
from utils.stability import setup_logger

logger, _ = setup_logger()

def is_trash_market(candles: List[Dict]) -> bool:
    """
    Фильтр мусорного рынка.
    True если рынок непригоден для торговли.
    """
    if not candles or len(candles) < 10:
        return True # Нет данных - мусор
        
    # 1. Low Volume
    volumes = [c['volume'] for c in candles[-10:]]
    avg_vol = mean(volumes)
    min_vol = x_config.get("FILTERS", {}).get("MIN_VOLUME_USDT", 50000)
    # Volume in contracts/coins needs conversion to USDT roughly if not provided
    # Assume volume in candles is base currency * close ~ usdt volume
    last_close = candles[-1]['close']
    est_vol_usdt = avg_vol * last_close
    
    if est_vol_usdt < min_vol:
        # logger.debug(f"Trash Filter: Low Vol {est_vol_usdt:.0f} < {min_vol}")
        return True
        
    # 2. Micro Volatility (Flat)
    highs = [c['high'] for c in candles[-5:]]
    lows = [c['low'] for c in candles[-5:]]
    range_pct = (max(highs) - min(lows)) / min(lows)
    
    min_atr = x_config.get("FILTERS", {}).get("MIN_ATR_PCT", 0.0005)
    if range_pct < min_atr:
        # logger.debug(f"Trash Filter: Flat {range_pct:.5f} < {min_atr}")
        return True
        
    return False
