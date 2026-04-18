"""
Конфигурация TFAS v1 (Trend-Following AI Strategy).

Содержит все параметры для работы стратегии TFAS v1.
"""
# cSpell:ignore TFAS Таймфрейм


class TFASConfig:
    """Конфигурация для TFAS v1."""

    # Минимальная уверенность AI (0-100)
    min_confidence: int = 70

    # Минимальный Risk/Reward
    min_rr: float = 1.3

    # Максимальная волатильность (3%)
    max_volatility: float = 0.03

    # Риск на сделку (0.5% от капитала)
    risk_per_trade: float = 0.005

    # Максимальное количество сделок в день
    max_trades_per_day: int = 8

    # Минимальный перевес вероятностей (market edge)
    min_edge_gap: int = 10

    # Максимальный дневной убыток (в процентах от капитала)
    max_daily_loss: float = 0.02  # 2%

    # Плечо для фьючерсов
    leverage: float = 1.0

    # Таймфрейм для анализа
    timeframe: str = "1h"

