"""
Extreme Strategy Fusion Hub.
Combines multiple analytical approaches for maximum market participation.
"""

from typing import Dict, Any, List
import pandas as pd
import pandas_ta as ta
from statistics import mean
from utils.stability import setup_logger

logger, _ = setup_logger()

class OmniStrategy:
    """
    Orchestrates multiple strategy modules.
    Returns the first signal that meets threshold.
    """
    
    @staticmethod
    def calculate_indicators(candles: List[Dict]) -> pd.DataFrame:
        df = pd.DataFrame(candles)
        if df.empty: return df
        
        # Trend
        df['ema_short'] = ta.ema(df['close'], length=9)
        df['ema_long'] = ta.ema(df['close'], length=21)
        df['sma_200'] = ta.sma(df['close'], length=200)
        
        # Momentum
        df['rsi_3'] = ta.rsi(df['close'], length=3)
        df['rsi_14'] = ta.rsi(df['close'], length=14)
        
        # Volatility
        bbands = ta.bbands(df['close'], length=20, std=2)
        if bbands is not None:
             df = pd.concat([df, bbands], axis=1)
        
        # Volume
        df['vol_sma'] = ta.sma(df['volume'], length=20)
        
        return df

    @classmethod
    async def get_signal(cls, symbol: str, candles: List[Dict]) -> Dict[str, Any]:
        """
        Runs all strategy modules and aggregates results.
        """
        if not candles or len(candles) < 50:
            return {"direction": "skip", "score": 0.0, "reason": "Insufficient Data"}

        df = cls.calculate_indicators(candles)
        last = df.iloc[-1]
        prev = df.iloc[-2]
        
        # --- 1. ⚡ Flash Scalper (EMA Cross + Tight RSI) ---
        scalper_score = 0.0
        scalper_dir = "skip"
        if last['ema_short'] > last['ema_long'] and prev['ema_short'] <= prev['ema_long'] and last['rsi_3'] < 70:
            scalper_score = 0.85
            scalper_dir = "long"
        elif last['ema_short'] < last['ema_long'] and prev['ema_short'] >= prev['ema_long'] and last['rsi_3'] > 30:
            scalper_score = 0.85
            scalper_dir = "short"
            
        # --- 2. 🌊 Volatility Breakout (B-Bands + Volume) ---
        breakout_score = 0.0
        breakout_dir = "skip"
        if 'BBU_20_2.0' in df.columns:
            if last['close'] > last['BBU_20_2.0'] and last['volume'] > last['vol_sma'] * 1.5:
                breakout_score = 0.90
                breakout_dir = "long"
            elif last['close'] < last['BBL_20_2.0'] and last['volume'] > last['vol_sma'] * 1.5:
                breakout_score = 0.90
                breakout_dir = "short"

        # --- 3. 📉 Mean Reversion (Distance from SMA 200) ---
        reversion_score = 0.0
        reversion_dir = "skip"
        if pd.notnull(last['sma_200']):
            dist = (last['close'] - last['sma_200']) / last['sma_200']
            if dist < -0.02 and last['rsi_14'] < 30: # 2% deviation
                reversion_score = 0.80
                reversion_dir = "long"
            elif dist > 0.02 and last['rsi_14'] > 70:
                reversion_score = 0.80
                reversion_dir = "short"

        # --- Aggregation (Priority: Breakout > Scalper > Reversion) ---
        final_dir = "skip"
        final_score = 0.0
        reason = "No Setup"

        if breakout_dir != "skip":
            final_dir, final_score, reason = breakout_dir, breakout_score, "Volatility Breakout"
        elif scalper_dir != "skip":
            final_dir, final_score, reason = scalper_dir, scalper_score, "Flash Scalp"
        elif reversion_dir != "skip":
            final_dir, final_score, reason = reversion_dir, reversion_score, "Mean Reversion"
            
        return {
            "direction": final_dir,
            "final_score": final_score,
            "reason": reason,
            "indicators": last.to_dict()
        }
