import asyncio
import logging
import os
import sys
from pathlib import Path

# Add project root to path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from logic.x_pipeline.x_strategy import run_x_pipeline
from logic.x_pipeline.data_provider import XDataProvider, MultiTFCandles
from core.trader import OKXTrader
from config.loader import x_config
from utils.stability import setup_logger

# Configure Logger
logger, _ = setup_logger()
logger.setLevel(logging.INFO)

async def test_symbol(symbol: str):
    """
    Тестирует X-Pipeline на одном символе.
    """
    logger.info(f"\n🔎 TESTING {symbol} [X-MODE]...")
    
    try:
        # 1. Init Trader & Provider
        trader = OKXTrader() # production mode (read only for get_klines)
        provider = XDataProvider(trader)
        
        # 2. Fetch Data
        logger.info("   Fetching Multi-TF Data...")
        tf_data = await provider.get_data(symbol)
        
        price = tf_data['latest_price']
        logger.info(f"   Price: {price}")
        
        # 3. Run Pipeline
        logger.info("   Running X-Pipeline...")
        result = await run_x_pipeline(symbol, tf_data)
        
        # 4. Output Results
        scores = {k: v for k, v in result.items() if "_score" in k}
        
        logger.info("-" * 40)
        logger.info(f"📊 SCORES for {symbol}:")
        logger.info(f"   Impulse:  {result['impulse_score']:.2f}")
        logger.info(f"   Breakout: {result['breakout_score']:.2f}")
        logger.info(f"   Reversal: {result['reversal_score']:.2f}")
        logger.info(f"   Trend:    {result['trend_score']:.2f}")
        logger.info(f"   FINAL:    {result['final_score']:.2f}")
        logger.info("-" * 40)
        logger.info(f"💡 DECISION: {result['direction'].upper()}")
        logger.info(f"⚖️ LEVERAGE: x{result['leverage']}")
        logger.info(f"✅ ALLOWED:  {result['trade_allowed']}")
        logger.info(f"📝 REASONS:  {result['reasons']}")
        logger.info("-" * 40)
        
        await trader.close()
        
    except Exception as e:
        logger.error(f"❌ TEST FAILED for {symbol}: {e}")

async def main():
    logger.info("🚀 STARTING X-STRATEGY DIAGNOSTICS")
    
    symbols = x_config.symbols
    if not symbols:
        symbols = ["BTC-USDT-SWAP"] # Fallback
        
    for sym in symbols[:3]: # Test first 3
        await test_symbol(sym)
        
    logger.info("🏁 DIAGNOSTICS COMPLETE")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
