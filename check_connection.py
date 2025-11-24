import asyncio
import os
import ccxt.async_support as ccxt
from dotenv import load_dotenv

# Load keys from .env.paper
print("[DEBUG] Loading .env.paper...")
load_dotenv(".env.paper", override=True)

# Debug print keys existence
k1 = os.getenv("API_KEY")
k2 = os.getenv("OKX_API_KEY")
s1 = os.getenv("SECRET_KEY")
s2 = os.getenv("OKX_SECRET_KEY")
p1 = os.getenv("PASSPHRASE")
p2 = os.getenv("OKX_PASSPHRASE")

print(f"   API_KEY found? {bool(k1)} / OKX_API_KEY found? {bool(k2)}")
print(f"   SECRET_KEY found? {bool(s1)} / OKX_SECRET_KEY found? {bool(s2)}")
print(f"   PASSPHRASE found? {bool(p1)} / OKX_PASSPHRASE found? {bool(p2)}")

API_KEY = k1 or k2
SECRET_KEY = s1 or s2
PASSPHRASE = p1 or p2

if not API_KEY or not SECRET_KEY or not PASSPHRASE:
    print("\n[ERROR] One or more keys are MISSING in .env.paper")
    print("Please ensure file content format:")
    print("OKX_API_KEY=...")
    print("OKX_SECRET_KEY=...")
    print("OKX_PASSPHRASE=...")
    exit()

# Clean whitespaces
API_KEY = str(API_KEY).strip()
SECRET_KEY = str(SECRET_KEY).strip()
PASSPHRASE = str(PASSPHRASE).strip()

print(f"\n[KEY CHECK] Testing Keys: {API_KEY[:4]}...{API_KEY[-4:]}")

async def test_connection(sandbox_mode):
    mode_name = "SANDBOX (DEMO)" if sandbox_mode else "LIVE (REAL)"
    print(f"\n[TEST] Testing connection to {mode_name}...")
    
    exchange = ccxt.okx({
        'apiKey': API_KEY,
        'secret': SECRET_KEY,
        'password': PASSPHRASE,
    })
    
    if sandbox_mode:
        exchange.set_sandbox_mode(True)
    
    try:
        # Try simple public request first
        print("   Requesting Ticker (Public)... ", end="")
        await exchange.fetch_ticker('BTC/USDT:USDT')
        print("OK")
        
        # Try PRIVATE request (Auth check)
        print("   Requesting Balance (Private/Auth)... ", end="")
        bal = await exchange.fetch_balance()
        print("SUCCESS!")
        print(f"   Balance found: {bal['USDT']['free']} USDT")
        return True
    except ccxt.AuthenticationError as e:
        print(f"AUTH ERROR: Invalid Sign or Keys. ({e})")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    finally:
        await exchange.close()

async def main():
    # 1. Try Demo
    demo_success = await test_connection(sandbox_mode=True)
    
    if demo_success:
        print("\n[RESULT] Эти ключи от DEMO счета! Все должно работать.")
    else:
        # 2. If Demo fails, Try Live
        print("\n[WARN] Demo failed. Checking if these are LIVE keys...")
        live_success = await test_connection(sandbox_mode=False)
        
        if live_success:
            print("\n[RESULT] Внимание! Ваши ключи от РЕАЛЬНОГО (LIVE) счета.")
            print("   Они НЕ будут работать в режиме start_paper.py с настройкой Sandbox.")
            print("   Вам нужно либо использовать start_live.py, либо отключить Sandbox.")
        else:
            print("\n[RESULT] Ключи не работают нигде. Проверьте Passphrase или создайте новые.")

if __name__ == "__main__":
    asyncio.run(main())
