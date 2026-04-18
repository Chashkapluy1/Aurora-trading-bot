import asyncio
import logging
from typing import List, Optional
from core.trader import BybitTrader
from core.order_executor import OrderExecutor
from core.db_manager import DBManager
from risk.adaptive_risk_engine import AdaptiveRiskEngine
from logic.x_pipeline.x_worker import XWorker
from config.loader import x_config
from utils.stability import setup_logger

logger, error_logger = setup_logger()

class BotController:
    """
    Управляет жизненным циклом торговых процессов.
    Позволяет запускать и останавливать торговлю из Telegram.
    """
    def __init__(self):
        self.is_running = False
        self.tasks: List[asyncio.Task] = []
        self.trader: Optional[BybitTrader] = None
        self.worker: Optional[XWorker] = None
        self.db_manager: Optional[DBManager] = None
        
    async def start_trading(self):
        """Запускает торговые циклы."""
        if self.is_running:
            return "⚠️ Bot is already running!"
            
        try:
            logger.info("INIT: Starting trading systems...")
            
            # 1. Init Core
            self.trader = BybitTrader(sandbox=x_config.use_sandbox)
            self.db_manager = DBManager()
            executor = OrderExecutor(self.trader, self.db_manager)
            self.worker = XWorker(self.trader, executor, self.db_manager)
            
            # 2. Launch Tasks
            self.tasks = []
            for symbol in x_config.symbols:
                task = asyncio.create_task(self._cycle_loop(symbol))
                self.tasks.append(task)
                logger.info(f"▶️  Launched X-Loop for {symbol}")
            
            # 3. Launch automatic database cleanup task
            cleanup_task = asyncio.create_task(self._periodic_cleanup())
            self.tasks.append(cleanup_task)
            logger.info("▶️  Launched automatic DB cleanup task")
                
            self.is_running = True
            return f"🚀 <b>AURORA-X STARTED</b>\nMode: {'Paper/Demo' if x_config.use_sandbox else 'LIVE'}\nSymbols: {len(x_config.symbols)}"
            
        except Exception as e:
            error_logger.critical(f"Start failed: {e}", exc_info=True)
            return f"❌ Start failed: {e}"

    async def stop_trading(self):
        """Останавливает торговлю."""
        if not self.is_running:
            return "💤 Bot is already stopped."
            
        logger.info("STOP: Stopping trading systems...")
        
        # Cancel all tasks
        for task in self.tasks:
            task.cancel()
            
        # Wait for cancellation
        if self.tasks:
            await asyncio.gather(*self.tasks, return_exceptions=True)
            
        # Close resources
        if self.trader:
            await self.trader.close()
            
        self.tasks = []
        self.is_running = False
        return "🛑 <b>AURORA-X STOPPED</b>\nAll cycles terminated."

    async def _cycle_loop(self, symbol: str):
        """Внутренний цикл для одной монеты."""
        while True:
            try:
                if self.worker:
                    await self.worker.process_cycle(symbol)
            except asyncio.CancelledError:
                break
            except Exception as e:
                error_logger.error(f"Cycle crash {symbol}: {e}")
            
            # Delay
            delay = x_config.loop_delay
            if x_config.is_ag_mode:
                delay = max(1, delay // 2)
            await asyncio.sleep(delay)

    async def _periodic_cleanup(self):
        """
        Периодическая автоматическая очистка базы данных.
        Удаляет старые данные (cycles, signals) старше 7 дней.
        Запускается каждые 24 часа.
        """
        import time
        from datetime import timedelta
        
        # Ждём 1 час после старта перед первой очисткой
        await asyncio.sleep(3600)
        
        while True:
            try:
                if self.db_manager:
                    logger.info("🧹 Starting automatic database cleanup...")
                    deleted = await self.db_manager.cleanup_old_data(days_to_keep=7)
                    total_deleted = sum(deleted.values())
                    if total_deleted > 0:
                        logger.info(
                            f"✅ Auto-cleanup completed: {deleted}, "
                            f"total records deleted: {total_deleted}"
                        )
                    else:
                        logger.info("ℹ️  Auto-cleanup: no old data to delete")
                else:
                    logger.warning("⚠️  Auto-cleanup skipped: db_manager not initialized")
            except asyncio.CancelledError:
                break
            except Exception as e:
                error_logger.error(f"Auto-cleanup error: {e}", exc_info=True)
            
            # Ждём 24 часа до следующей очистки
            await asyncio.sleep(24 * 3600)

# Global Singleton
bot_controller = BotController()

