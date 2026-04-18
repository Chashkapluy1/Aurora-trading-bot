import ccxt
import asyncio

async def check():
    exchange = ccxt.bybit()
    markets = await exchange.load_markets()
    symbols = [s for s in markets.keys() if 'USDT' in s and 'linear' in markets[s]['type']]
    print("Top 10 USDT Linear Symbols:")
    print(symbols[:10])
    await exchange.close()

if __name__ == "__main__":
    asyncio.run(check())
