"""
Intelligent Position Sizing Module.
Calculates trade size based on risk management rules.
"""

import math
from config.loader import x_config
from utils.stability import setup_logger

logger, _ = setup_logger()


def calculate_smart_position_size(
    symbol: str,
    price: float,
    equity: float,
    leverage: int,
    min_qty: float = 0.0,
    size_precision: int = 0
) -> float:
    """
    Calculates position size (in coins) based on risk.
    Applies rounding based on minQty or precision.
    
    Args:
        symbol: Trading pair symbol.
        price: Current market price.
        equity: Account equity in USDT.
        leverage: Leverage to use.
        min_qty: Minimum quantity step (e.g. 0.001 for BTC).
        size_precision: Decimal precision if min_qty is not available.
        
    Returns:
        float: Calculated quantity in base asset (coins). 
               Returns 0.0 if invalid or too small.
    """
    try:
        if price <= 0:
            logger.error(f"Invalid price {price} for sizing.")
            return 0.0

        # Get Base Risk %
        risk_pct = x_config.risk_settings.get("RISK_PER_TRADE_PCT", 0.02)
        
        # Adjust risk for AG Mode
        if x_config.is_ag_mode:
            risk_pct *= 1.2
            
        # Calculate Margin
        margin_usdt = equity * risk_pct
        
        # Hard Cap: Max 20% of equity per trade (Safety Guard)
        max_margin = equity * 0.2 
        if margin_usdt > max_margin:
            margin_usdt = max_margin

        # Total Position Value (Notional)
        position_value_usdt = margin_usdt * leverage
        
        # Raw Size in Coins
        size_coins = position_value_usdt / price
        
        # Rounding Logic
        if min_qty > 0:
            # Round down to nearest step
            steps = math.floor(size_coins / min_qty)
            size_coins = steps * min_qty
        elif size_precision > 0:
            size_coins = round(size_coins, size_precision)
        else:
            # Default fallback
            size_coins = round(size_coins, 6)

        # Minimum Notional Check (e.g. OKX min 5$ usually)
        notional_value = size_coins * price
        if notional_value < 5.0: 
            logger.warning(
                f"Position value {notional_value:.2f}$ too small for {symbol}"
            )
            return 0.0
            
        return float(size_coins)
        
    except Exception as e:
        logger.error(f"Sizing error for {symbol}: {e}")
        # Raising exception is safer than silent failure in critical logic
        raise
