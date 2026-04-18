import asyncio
import logging
import sys
import os
from config.loader import x_config
from utils.stability import setup_logger
from telegram_bot.bot import run_telegram_bot
from core.controller import bot_controller

logger, error_logger = setup_logger()

async def main_loop():
    """
    Главная точка входа AURORA X-MODE.
    Запускает торговую систему и Telegram бота.
    """
    print("\n" + "="*50)
    print("🚀 STARTING AURORA X-STRATEGY BOT (FINAL v1.0)")
    print(f"🔥 MODE: {'AGGRESSIVE' if x_config.is_ag_mode else 'NORMAL'}")
    print(f"📈 SYMBOLS: {len(x_config.symbols)}")
    
    if x_config.use_sandbox:
        print("🏖️  SANDBOX MODE: ON (Using Bybit Testnet)")
    elif not x_config.is_live_trading:
        print("📝 SIMULATION MODE: ON (Paper Trading)")
    else:
        print("💸 LIVE TRADING MODE: ON (REAL MONEY)")
        
    print("="*50 + "\n")

    # 6. Startup Balance Check (as requested)
    try:
        print("💰 Checking Account Balance...")
        from core.trader import BybitTrader
        temp_trader = BybitTrader(sandbox=x_config.use_sandbox)
        balance = await temp_trader.get_account_balance()
        mode_str = "DEMO" if x_config.use_sandbox else "LIVE"
        print(f"[{mode_str}] Balance: {balance:.2f} USDT")
        await temp_trader.close()
    except Exception as e:
        print(f"⚠️ Could not fetch startup balance: {e}")

    # Автоматический запуск торговли
    print("\n⚡ Auto-starting Trading Engine...")
    start_msg = await bot_controller.start_trading()
    print(f"   -> {start_msg.replace('<b>', '').replace('</b>', '').replace(chr(10), ' ')}")

    print("🤖 Telegram Bot is starting...")
    print("👉 Open Telegram and press /start or use Menu to control the bot.")

    # Запускаем Telegram бота (блокирующий вызов для aiogram polling)
    await run_telegram_bot()

if __name__ == "__main__":
    # Windows Selector Policy fix
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        print("\n⛔ Bot stopped by user.")
