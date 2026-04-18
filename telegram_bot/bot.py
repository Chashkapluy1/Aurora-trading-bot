"""
Запуск Telegram-бота для управления AURORA.

Использует aiogram 3.x для создания бота и обработки команд.
"""

import asyncio
import logging
import os
import sys
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramNetworkError

# Добавляем корневую директорию проекта в путь
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from telegram_bot.handlers import router
from utils.stability import setup_logger

logger, error_logger = setup_logger()

# Настройка логирования для aiogram
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


async def run_telegram_bot():
    """
    Запускает Telegram-бота для управления AURORA.
    """
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    
    logger.info(f"[Telegram] Token check: {'Found' if token else 'Not Found'}")
    
    if not token or not token.strip():
        error_logger.error("[Telegram] ERROR: TELEGRAM_BOT_TOKEN missing!")
        return
    
    # Retry loop for connection
    bot = None
    max_retries = 5
    retry_delay = 5

    try:
        bot = Bot(
            token=token,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML)
        )
        
        dp = Dispatcher()
        dp.include_router(router)
        
        # Connection Check Loop
        connected = False
        for i in range(max_retries):
            try:
                bot_info = await bot.get_me()
                logger.info(f"[Telegram] Bot Connected: @{bot_info.username}")
                connected = True
                break
            except TelegramNetworkError as e:
                logger.warning(f"[Telegram] Connection failed ({i+1}/{max_retries}): {e}. Retrying in {retry_delay}s...")
                await asyncio.sleep(retry_delay)
            except Exception as e:
                logger.error(f"[Telegram] Unexpected init error: {e}")
                await asyncio.sleep(retry_delay)

        if not connected:
            error_logger.error("[Telegram] Failed to connect after retries. Check internet or proxy settings.")
            return

        await dp.start_polling(
            bot,
            allowed_updates=["message", "callback_query", "edited_message"],
            drop_pending_updates=True
        )
        
    except Exception as e:
        error_logger.error(f"[Telegram] Critical Error: {e}", exc_info=True)
    finally:
        if bot:
            await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(run_telegram_bot())
    except KeyboardInterrupt:
        logger.info("[Telegram] Stopped")
