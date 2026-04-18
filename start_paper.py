import os
import sys
import asyncio

# 1. Force Environment Selection BEFORE other imports
os.environ["MODE"] = "paper"
os.environ["ENV_FILE"] = ".env.paper"

# Теперь можно импортировать модули проекта
from config.loader import x_config
from start_aurora import main_loop
from utils.stability import setup_logger

logger, _ = setup_logger()

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🧪 STARTING AURORA-X IN PAPER TRADING MODE (DEMO)")
    print("============================================================")
    print("[1/3] ENV: .env.paper loaded")

    # 2. Force Config Overrides for Demo
    # ВОЗВРАЩАЕМ РЕЖИМ DEMO TRADING ПО ТРЕБОВАНИЮ
    if "MODES" not in x_config._strategy:
        x_config._strategy["MODES"] = {}
        
    x_config._strategy["MODES"]["USE_SANDBOX"] = True
    x_config._strategy["MODES"]["LIVE_TRADING"] = True
    
    print("[2/3] CONFIG: USE_SANDBOX=True, LIVE_TRADING=True")
    print("[3/3] MODE: REAL ORDERS ON OKX DEMO SERVER")
    print("============================================================\n")

    # Windows Selector Policy fix
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        print("\n⛔ Paper Trading stopped.")

