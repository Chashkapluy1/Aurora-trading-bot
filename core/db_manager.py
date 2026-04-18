import aiosqlite
import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional

# Logger setup
logger = logging.getLogger("DBManager")

class DBManagerError(Exception):
    """Base exception for DB operations."""
    pass

class DBManager:
    """
    Async SQLite Database Manager for AURORA-X.
    
    Handles persistence for:
    - Trades (execution history)
    - Cycles (bot decision logs)
    - Signals (raw signals)
    """

    def __init__(self, db_path: str = None):
        # Используем путь в директории db, если она доступна, иначе текущую директорию
        if db_path is None:
            from pathlib import Path
            db_dir = Path("db")
            if db_dir.exists() and db_dir.is_dir():
                self.db_path = str(db_dir / "aurora_x.db")
            else:
                self.db_path = "aurora_x.db"
        else:
            self.db_path = db_path
        self._init_done = False

    async def _init_db(self) -> None:
        """Initializes database tables and indexes."""
        try:
            # Создаём директорию для базы данных, если нужно
            from pathlib import Path
            db_file = Path(self.db_path)
            if db_file.parent != Path('.'):
                db_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Устанавливаем правильные права на файл, если он существует
            if db_file.exists():
                try:
                    import os
                    os.chmod(self.db_path, 0o666)
                except Exception:
                    pass  # Игнорируем ошибки прав доступа
            
            async with aiosqlite.connect(self.db_path) as db:
                # 1. Trades Table
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS trades (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        symbol TEXT,
                        side TEXT,
                        entry_price REAL,
                        exit_price REAL,
                        quantity REAL,
                        leverage INTEGER,
                        pnl REAL,
                        status TEXT,
                        entry_time TIMESTAMP,
                        exit_time TIMESTAMP,
                        strategy_info TEXT
                    )
                """)
                await db.execute(
                    "CREATE INDEX IF NOT EXISTS idx_trades_status ON trades(status)"
                )
                await db.execute(
                    "CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol)"
                )
                
                # 2. Cycles Table (Bot Logs)
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS cycles (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TIMESTAMP,
                        symbol TEXT,
                        final_score REAL,
                        decision TEXT,
                        meta_data TEXT
                    )
                """)
                await db.execute(
                    "CREATE INDEX IF NOT EXISTS idx_cycles_timestamp ON cycles(timestamp)"
                )
                
                # 3. Signals Table (Raw data)
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS signals (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TIMESTAMP,
                        symbol TEXT,
                        source TEXT,
                        score REAL,
                        details TEXT
                    )
                """)
                await db.commit()
            self._init_done = True
            logger.info(f"Database initialized at {self.db_path}")

        except Exception as e:
            logger.critical(f"DB Init Error: {e}")
            # Попытка создать директорию, если проблема с путём
            from pathlib import Path
            db_file = Path(self.db_path)
            if db_file.parent != Path('.'):
                db_file.parent.mkdir(parents=True, exist_ok=True)
                logger.info(f"Created directory for DB: {db_file.parent}")
            
            # Попытка исправить права доступа
            try:
                import os
                if db_file.exists():
                    os.chmod(self.db_path, 0o666)
                    logger.info(f"Fixed permissions for DB file: {self.db_path}")
                else:
                    # Создаём пустой файл с правильными правами
                    db_file.touch()
                    os.chmod(self.db_path, 0o666)
                    logger.info(f"Created DB file with correct permissions: {self.db_path}")
            except Exception as perm_err:
                logger.warning(f"Could not fix DB permissions: {perm_err}")
            
            # Повторная попытка подключения после исправления прав
            try:
                async with aiosqlite.connect(self.db_path) as db:
                    await db.execute("SELECT 1")
                logger.info("DB connection successful after permission fix")
                # Перезапускаем инициализацию
                await self._init_db()
                return
            except Exception as retry_err:
                logger.critical(f"DB Init retry failed: {retry_err}")
                raise DBManagerError(f"DB Init failed: {e}")

    async def _ensure_init(self) -> None:
        """Ensures DB is initialized before operations."""
        if not self._init_done:
            await self._init_db()

    async def save_trade(self, trade_data: Dict[str, Any]) -> int:
        """
        Saves a new trade entry.
        
        Args:
            trade_data: Dict containing symbol, side, entry_price, quantity, etc.
            
        Returns:
            int: The ID of the inserted row.
        """
        try:
            await self._ensure_init()
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute("""
                    INSERT INTO trades (
                        symbol, side, entry_price, quantity, leverage, 
                        status, entry_time, strategy_info
                    )
                    VALUES (?, ?, ?, ?, ?, 'OPEN', ?, ?)
                """, (
                    trade_data['symbol'],
                    trade_data['side'],
                    trade_data['entry_price'],
                    trade_data['quantity'],
                    trade_data['leverage'],
                    datetime.now(),
                    json.dumps(trade_data.get('strategy_info', {}))
                ))
                await db.commit()
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"DB Save Trade Error: {e}")
            raise DBManagerError(f"Save trade failed: {e}")

    async def close_trade(self, trade_id: int, exit_price: float, pnl: float) -> None:
        """
        Marks a trade as CLOSED and updates exit info.
        """
        try:
            await self._ensure_init()
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    UPDATE trades 
                    SET exit_price = ?, pnl = ?, status = 'CLOSED', exit_time = ?
                    WHERE id = ?
                """, (exit_price, pnl, datetime.now(), trade_id))
                await db.commit()
        except Exception as e:
            logger.error(f"DB Close Trade Error: {e}")
            raise DBManagerError(f"Close trade failed: {e}")

    async def log_cycle(
        self, 
        symbol: str, 
        decision: str, 
        score: float, 
        meta: Dict[str, Any]
    ) -> None:
        """
        Logs a strategy execution cycle.
        """
        try:
            await self._ensure_init()
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    INSERT INTO cycles (
                        timestamp, symbol, final_score, decision, meta_data
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    datetime.now(),
                    symbol,
                    score,
                    decision,
                    json.dumps(meta)
                ))
                await db.commit()
        except Exception as e:
            logger.error(f"DB Log Cycle Error: {e}")
            # Raising exception here to be consistent, though often logging shouldn't break logic
            raise DBManagerError(f"Log cycle failed: {e}")

    async def get_active_trades(self) -> List[Dict[str, Any]]:
        """Returns all currently OPEN trades."""
        try:
            await self._ensure_init()
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute("SELECT * FROM trades WHERE status = 'OPEN'") as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"DB Get Trades Error: {e}")
            raise DBManagerError(f"Get trades failed: {e}")

    async def get_recent_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Returns recently CLOSED trades."""
        try:
            await self._ensure_init()
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute(
                    "SELECT * FROM trades WHERE status = 'CLOSED' ORDER BY exit_time DESC LIMIT ?",
                    (limit,)
                ) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"DB Get History Error: {e}")
            raise DBManagerError(f"Get history failed: {e}")

    async def cleanup_old_data(self, days_to_keep: int = 30) -> Dict[str, int]:
        """
        Удаляет старые данные из базы данных.
        
        Args:
            days_to_keep: Количество дней для хранения данных
            
        Returns:
            Dict с количеством удалённых записей по таблицам
        """
        try:
            await self._ensure_init()
            from datetime import timedelta
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            
            deleted = {"cycles": 0, "signals": 0, "trades": 0}
            
            async with aiosqlite.connect(self.db_path) as db:
                # Удаление старых cycles
                cursor = await db.execute(
                    "DELETE FROM cycles WHERE timestamp < ?",
                    (cutoff_date,)
                )
                deleted["cycles"] = cursor.rowcount
                
                # Удаление старых signals
                cursor = await db.execute(
                    "DELETE FROM signals WHERE timestamp < ?",
                    (cutoff_date,)
                )
                deleted["signals"] = cursor.rowcount
                
                # Удаление старых закрытых trades
                cursor = await db.execute(
                    "DELETE FROM trades WHERE status = 'CLOSED' AND exit_time < ?",
                    (cutoff_date,)
                )
                deleted["trades"] = cursor.rowcount
                
                await db.commit()
                
                # VACUUM для уменьшения размера файла
                if sum(deleted.values()) > 0:
                    logger.info(f"Cleaning up {sum(deleted.values())} old records, running VACUUM...")
                    await db.execute("VACUUM")
                    await db.commit()
                    logger.info(f"Cleanup complete: {deleted}")
            
            return deleted
        except Exception as e:
            logger.error(f"DB Cleanup Error: {e}")
            raise DBManagerError(f"Cleanup failed: {e}")