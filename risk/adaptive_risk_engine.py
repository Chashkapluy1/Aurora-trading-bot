from typing import Dict
from config.loader import x_config
from utils.stability import setup_logger
import time

logger, _ = setup_logger()

class AdaptiveRiskEngine:
    """
    Центральный риск-менеджер.
    Следит за просадками и разрешает/запрещает торговлю.
    """
    def __init__(self):
        self.daily_loss = 0.0
        self.max_daily_loss_pct = x_config.risk_settings.get("MAX_DAILY_LOSS_PCT", 0.10)
        self.start_equity = 0.0 
        self.last_reset_time = time.time()
        
        # Loss tracking
        self.consecutive_losses = 0
        self.max_consecutive_losses = 5 # Stop after 5 losses in a row
        
        # Global Lock
        self.risk_lock = False

    def update_daily_stats(self, pnl: float):
        """Обновляет статистику дня."""
        # Reset stats if new day (simple 24h check for now or relying on external reset)
        # Let's do simple check: if 24h passed
        if time.time() - self.last_reset_time > 86400:
            self.daily_loss = 0.0
            self.consecutive_losses = 0
            self.risk_lock = False # Unlock daily
            self.last_reset_time = time.time()

        self.daily_loss -= pnl 
        
        if pnl < 0:
            self.consecutive_losses += 1
        else:
            self.consecutive_losses = 0
            
        # Check Lock conditions
        if self.consecutive_losses >= self.max_consecutive_losses:
            logger.warning(f"RISK LOCK: {self.consecutive_losses} consecutive losses.")
            self.risk_lock = True

    def can_trade(self, current_equity: float) -> bool:
        """
        Проверяет, можно ли торговать.
        """
        if self.risk_lock:
            return False

        if self.start_equity == 0:
            self.start_equity = current_equity
            
        # Проверка дневной просадки
        current_drawdown = (self.start_equity - current_equity) / self.start_equity
        
        if current_drawdown > self.max_daily_loss_pct:
            logger.warning(f"RISK STOP: Daily Drawdown {current_drawdown*100:.2f}% > {self.max_daily_loss_pct*100}%")
            self.risk_lock = True
            return False
            
        return True
