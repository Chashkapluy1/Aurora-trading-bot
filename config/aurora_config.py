"""
AURORA v3 Configuration.

Централизованная конфигурация для всех модулей AURORA v3.
"""

from __future__ import annotations

AURORA_SETTINGS = {
    # ----- Режим -----
    "MODE": "PAPER",  # демо-режим

    # ----- Рабочие монеты -----
    "SYMBOLS": [
        "SOLUSDT",
        "XRPUSDT",
        "MATICUSDT",
        "ADAUSDT",
        "DOTUSDT"
    ],

    # ----- Интервал -----
    "TIMEFRAME": "1m",

    # ----- Пороговые настройки -----
    "ALLOW_MICRO_TREND": True,
    "MICRO_TREND_CONFIDENCE_THRESHOLD": 0.45,
    "TREND_MIN_CONFIDENCE": 0.60,

    # ----- Частота циклов -----
    "CYCLE_DELAY": 20,

    # ----- Риск -----
    "MAX_RISK_PER_TRADE": 0.015,
    "MICRO_TREND_RISK_MULTIPLIER": 0.5,

    # ----- Плечо -----
    "DEFAULT_LEVERAGE": 3,

    # ----- Ограничители -----
    "MIN_POSITION_USDT": 5,
    "MAX_POSITION_USDT": 30,

    # ----- Защита -----
    "VOLATILITY_GUARD": True,
    "FREEZE_ON_ERROR": True,

    # ----- DeepSeek -----
    "AI_ENABLED": True,
    "AI_TIMEOUT": 10,
    "AI_CACHE_CYCLES": 3,
}


class AuroraConfig:
    """Конфигурация для AURORA v3."""

    atr_limit: float = 0.03
    volatility_limit: float = 0.035
    freeze_minutes: int = 15
    min_rr: float = 1.4
    min_conf: float = 0.70
    ai_consensus: float = 0.65

    regime_factors: dict[str, float] = {
        "strong_trend": 1.3,
        "trend": 1.1,
        "early_trend": 1.0,
        "pullback": 0.9,
        "breakout": 1.0,
        "failed_breakout": 0.5,
        "micro_trend_up": 0.5,  # 50% от основного риска
        "micro_trend_down": 0.5,  # 50% от основного риска
        "range": 0.0,
        "heavy_choppy": 0.0,
        "reversal_zone": 0.4,
        "high_risk_regime": 0.0,
    }

    # Leverage
    leverage: float = 1.0

    # Поля для совместимости с DecisionLayer (TFAS)
    max_trades_per_day: int = 8
    max_volatility: float = 0.03
    min_edge_gap: int = 10
    min_confidence: float = 70.0  # Для совместимости
    freeze_duration_minutes: int = 15  # Для совместимости
    min_consensus_count: int = 3  # Для совместимости

    # AGGRESSIVE_TREND_CAPTURE режим
    ALLOW_MICRO_TREND: bool = True
    MICRO_TREND_CONFIDENCE_THRESHOLD: float = 0.45

