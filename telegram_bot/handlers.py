from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from aiogram.exceptions import TelegramBadRequest
from core.db_manager import DBManager
from core.controller import bot_controller
from config.loader import x_config
from utils.stability import setup_logger
import sys
import asyncio
import logging
import json

router = Router()
logger, _ = setup_logger()
db = DBManager()  # Использует путь по умолчанию (db/aurora_x.db или aurora_x.db)

async def safe_answer(callback: CallbackQuery, text: str = None):
    """
    Safely answers a callback query, ignoring 'query is too old' errors.
    """
    try:
        await callback.answer(text)
    except TelegramBadRequest as e:
        if "query is too old" in str(e):
            logger.debug(f"Ignored old callback: {e}")
        else:
            logger.warning(f"Callback answer failed: {e}")
    except Exception as e:
        logger.error(f"Unexpected callback error: {e}")

@router.message(Command("start"))
async def cmd_start(message: Message):
    from telegram_bot.keyboards import get_main_keyboard
    
    status_icon = "🟢 Running" if bot_controller.is_running else "🔴 Stopped"
    
    await message.answer(
        f"🤖 <b>AURORA X-STRATEGY BOT</b>\n\n"
        f"Mode: {'🔥 AGGRESSIVE' if x_config.is_ag_mode else '🛡 NORMAL'}\n"
        f"Env: {'🏖️ SANDBOX' if x_config.use_sandbox else '💸 LIVE'}\n"
        f"Status: {status_icon}",
        reply_markup=get_main_keyboard()
    )

@router.callback_query(F.data == "start_aurora")
async def cb_start_aurora(callback: CallbackQuery):
    from telegram_bot.keyboards import get_main_keyboard
    await safe_answer(callback, "Starting...")
    msg = await callback.message.answer("⏳ Initializing systems...")
    
    result = await bot_controller.start_trading()
    await msg.edit_text(result)
    # Send new message with menu to ensure it persists
    await callback.message.answer("✅ System Online", reply_markup=get_main_keyboard())

@router.callback_query(F.data == "stop_aurora")
async def cb_stop_aurora(callback: CallbackQuery):
    from telegram_bot.keyboards import get_main_keyboard
    await safe_answer(callback, "Stopping...")
    result = await bot_controller.stop_trading()
    await callback.message.answer(result, reply_markup=get_main_keyboard())

@router.message(Command("xstatus"))
async def cmd_xstatus(message: Message):
    from telegram_bot.keyboards import get_main_keyboard
    await show_status(message, reply_markup=get_main_keyboard())

@router.callback_query(F.data == "x_status")
async def cb_xstatus(callback: CallbackQuery):
    from telegram_bot.keyboards import get_main_keyboard
    await show_status(callback.message, reply_markup=get_main_keyboard())
    await safe_answer(callback)

@router.callback_query(F.data == "balance")
async def cb_balance(callback: CallbackQuery):
    from telegram_bot.services import get_demo_balance
    from telegram_bot.keyboards import get_main_keyboard
    
    msg = await get_demo_balance()
    await callback.message.answer(msg, reply_markup=get_main_keyboard())
    await safe_answer(callback)

@router.callback_query(F.data == "open_positions")
async def cb_open_positions(callback: CallbackQuery):
    from telegram_bot.services import get_positions
    from telegram_bot.keyboards import get_main_keyboard
    
    msg = await get_positions()
    await callback.message.answer(msg, reply_markup=get_main_keyboard())
    await safe_answer(callback)

@router.callback_query(F.data == "closed_history")
async def cb_closed_history(callback: CallbackQuery):
    from telegram_bot.services import get_history
    from telegram_bot.keyboards import get_main_keyboard
    
    msg = await get_history(limit=20)
    await callback.message.answer(msg, reply_markup=get_main_keyboard())
    await safe_answer(callback)

@router.message(Command("balance"))
async def cmd_balance(message: Message):
    from telegram_bot.services import get_demo_balance
    from telegram_bot.keyboards import get_main_keyboard
    
    msg = await get_demo_balance()
    await message.answer(msg, reply_markup=get_main_keyboard())

@router.callback_query(F.data == "run_test")
async def cb_run_test(callback: CallbackQuery):
    from telegram_bot.keyboards import get_main_keyboard
    await safe_answer(callback, "Starting X-Diagnostics...")
    msg = await callback.message.answer("⏳ Running X-Strategy Test...")
    
    try:
        proc = await asyncio.create_subprocess_exec(
            sys.executable, "diagnostics/x_strategy_test.py",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await proc.communicate()
        
        if stdout:
            output = stdout.decode()
            if len(output) > 3000:
                output = output[-3000:]
            await msg.edit_text(f"<pre>{output}</pre>")
        else:
            await msg.edit_text(f"Error/No Output:\n{stderr.decode()}")
            
    except Exception as e:
        logger.error(f"Diagnostics launch error: {e}")
        await msg.edit_text("❌ Failed to launch diagnostics.")
    
    # Ensure menu is visible after test
    await callback.message.answer("Diagnostic Complete", reply_markup=get_main_keyboard())

async def show_status(message: Message, reply_markup=None):
    """Выводит полный статус бота."""
    if reply_markup is None:
        from telegram_bot.keyboards import get_main_keyboard
        reply_markup = get_main_keyboard()

    try:
        trades = await db.get_active_trades()
        
        text = "<b>🔥 AURORA-X STATUS (Live)</b>\n\n"
        
        # Equity info
        equity_str = "N/A"
        if bot_controller.trader:
            try:
                bal = await bot_controller.trader.get_account_balance()
                equity_str = f"{bal:.2f} USDT"
            except Exception as e:
                logger.warning(f"Status UI Balance Error: {e}")
        text += f"<b>🏦 Equity:</b> {equity_str}\n"
        text += f"<b>⚙️ State:</b> {'🟢 RUNNING' if bot_controller.is_running else '🔴 STOPPED'}\n\n"
        
        if trades:
            text += "<b>📂 Active Positions:</b>\n"
            for t in trades:
                symbol = t['symbol']
                # Try to get live PnL
                pnl_str = "N/A"
                if bot_controller.trader:
                    try:
                        pos = await bot_controller.trader.get_position(symbol)
                        if pos:
                            pnl = pos['unrealized_pnl']
                            pnl_str = f"{pnl:.2f} USDT"
                    except Exception as e:
                        logger.warning(f"Status UI Position Error: {e}")
                
                # Parse Algo Orders
                algo_info = ""
                try:
                    st_info = json.loads(t['strategy_info'])
                    algos = st_info.get('algo_orders', {})
                    if algos:
                        sl = algos.get('sl', 'None')
                        tp = algos.get('tp', 'None')
                        tr = algos.get('trailing', 'None')
                        algo_info = f"SL: {sl}\nTP: {tp}\nTrail: {tr}"
                except Exception as e:
                    logger.error(f"Algo parsing error: {e}")
                    algo_info = "Algo parsing error"

                text += (
                    f"🔹 <b>{symbol}</b> {t['side'].upper()} x{t['leverage']}\n"
                    f"Entry: {t['entry_price']}\n"
                    f"Qty: {t['quantity']}\n"
                    f"PnL: {pnl_str}\n"
                    f"Algos:\n{algo_info}\n"
                    f"------------------\n"
                )
        else:
            text += "💤 No active positions.\n"
            
        text += f"\nMode: {'AG (Aggressive)' if x_config.is_ag_mode else 'Normal'}"
        risk_pct = x_config.risk_settings.get('RISK_PER_TRADE_PCT', 0)
        text += f"\nRisk: {risk_pct*100}%"
        
        await message.answer(text, reply_markup=reply_markup)
    except Exception as e:
        logger.error(f"Status error: {e}")
        await message.answer("⚠️ Error fetching status.", reply_markup=reply_markup)
