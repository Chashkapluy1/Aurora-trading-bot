"""
Сервисы для получения данных из AURORA.

Интегрируется с базой данных и торговыми модулями проекта.
"""

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional
import json

# Добавляем корневую директорию проекта в путь
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from core.db_manager import DBManager
from utils.stability import setup_logger
from core.controller import bot_controller

logger, error_logger = setup_logger()

# Инициализируем подключение к БД
try:
    db = DBManager()  # Использует путь по умолчанию (db/aurora_x.db или aurora_x.db)
except Exception as e:
    error_logger.error(f"[Telegram Services] Ошибка инициализации БД: {e}")
    db = None


async def get_demo_balance() -> str:
    """
    Получает текущий баланс с биржи (Demo/Live).
    Использует активный trader из bot_controller.
    """
    try:
        if not bot_controller.trader:
            return "⚠️ Trading system not started. Press START."
            
        balance = await bot_controller.trader.get_account_balance()
        # ccxt client has .sandbox attribute
        is_sandbox = getattr(bot_controller.trader.client, 'sandbox', False)
        mode_label = "DEMO" if is_sandbox else "LIVE"
        return f"💰 <b>[{mode_label}] Balance:</b> {balance:.2f} USDT"
        
    except Exception as e:
        error_logger.error(f"Balance fetch error: {e}")
        return f"❌ Error fetching balance: {e}"


async def get_positions() -> str:
    """
    Получает текущие открытые позиции из базы данных.
    
    Returns:
        Строка с информацией о позициях
    """
    try:
        if db is None:
            return "❌ База данных не доступна"
        
        rows = await db.get_active_trades()
        
        if not rows:
            return "💼 <b>Позиции:</b>\n\nНет открытых позиций"
        
        result = "💼 <b>Открытые позиции:</b>\n\n"
        for row in rows:
            # row is a dict-like object (aiosqlite.Row -> dict)
            symbol = row['symbol']
            side = row['side']
            entry = row['entry_price']
            qty = row['quantity']
            status = row['status']
            # regime might not be in trades table directly unless saved in strategy_info
            # checking schema: strategy_info is TEXT json
            
            side_emoji = "🟢" if side.lower() == "buy" else "🔴"
            result += (
                f"{side_emoji} <b>{symbol}</b> {side.upper()}\n"
                f"   Вход: {entry:.4f}\n"
                f"   Размер: {qty}\n"
                f"   Status: {status}\n\n"
            )
        
        return result
        
    except Exception as e:
        error_logger.error(f"[Telegram Services] Ошибка получения позиций: {e}")
        return f"❌ Ошибка получения позиций: {e}"


async def get_history(limit: int = 10) -> str:
    """
    Получает историю последних сделок из базы данных с PnL.
    """
    try:
        if db is None:
            return "❌ База данных не доступна"
        
        rows = await db.get_recent_history(limit)
        
        if not rows:
            return "📜 <b>История сделок:</b>\n\nНет закрытых сделок"
        
        result = f"📜 <b>Последние {len(rows)} закрытых сделок:</b>\n\n"
        total_pnl = 0.0
        
        for row in rows:
            symbol = row['symbol']
            side = row['side']
            entry = row['entry_price']
            exit_price = row['exit_price']
            pnl = row['pnl']
            exit_time = row['exit_time']
            
            side_emoji = "🟢" if side.lower() == "buy" else "🔴"
            
            # PnL logic
            pnl_val = float(pnl) if pnl else 0.0
            total_pnl += pnl_val
            pnl_str = f"+{pnl_val:.2f}" if pnl_val >= 0 else f"{pnl_val:.2f}"
            pnl_emoji = "✅" if pnl_val >= 0 else "❌"
            
            # Format time
            time_str = str(exit_time)[:16] if exit_time else 'N/A'
            
            result += (
                f"{pnl_emoji} {side_emoji} <b>{symbol}</b>\n"
                f"   PnL: <b>{pnl_str} USDT</b>\n"
                f"   Entry: {entry:.4f} -> Exit: {exit_price or 'N/A'}\n"
                f"   Time: {time_str}\n\n"
            )
        
        result += f"------------------------\n"
        result += f"💰 <b>Total PnL (last {limit}):</b> {total_pnl:.2f} USDT"
        
        return result
        
    except Exception as e:
        error_logger.error(f"[Telegram Services] Ошибка получения истории: {e}")
        return f"❌ Ошибка получения истории: {e}"
