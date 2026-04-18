import os
import sys
import asyncio
from pathlib import Path

# 1. Force Environment Selection BEFORE other imports
os.environ["MODE"] = "live"
os.environ["ENV_FILE"] = ".env.live"

# 2. Создаём директорию и файл базы данных с правильными правами, если их нет
db_dir = Path("db")
db_dir.mkdir(exist_ok=True)
db_path = db_dir / "aurora_x.db"
if not db_path.exists():
    try:
        db_path.touch()
        os.chmod(db_path, 0o666)
    except Exception:
        pass  # Игнорируем ошибки, если не можем создать файл

# Теперь можно импортировать модули проекта
# ConfigLoader подхватит ENV_FILE=.env.live
from config.loader import x_config
from start_aurora import main_loop
from utils.stability import setup_logger
from core.controller import bot_controller

logger, _ = setup_logger()

if __name__ == "__main__":
    print("\n" + "="*60)
    print("💸 STARTING AURORA-X IN LIVE TRADING MODE (REAL MONEY)")
    print("============================================================")
    print("[1/3] ENV: .env.live loaded")
    
    # Force Live Config Overrides just in case
    if "MODES" not in x_config._strategy:
        x_config._strategy["MODES"] = {}
    
    x_config._strategy["MODES"]["USE_SANDBOX"] = False
    x_config._strategy["MODES"]["LIVE_TRADING"] = True
    
    print(f"[2/3] CONFIG: USE_SANDBOX={x_config.use_sandbox}, LIVE_TRADING={x_config.is_live_trading}")
    print("[3/3] MODE: REAL EXECUTION ON BYBIT")
    print("============================================================\n")
    
    # Windows Selector Policy fix
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    try:
        # ВАЖНО: main_loop() уже содержит авто-запуск bot_controller.start_trading()
        # Но мы должны убедиться, что настройки x_config применились до импорта start_aurora
        # (Python кэширует импорты, но так как мы ставим os.environ до импортов, loader.py должен отработать верно)
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        print("\n⛔ Live Trading stopped.")
