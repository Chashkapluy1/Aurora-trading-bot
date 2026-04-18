"""
Central Configuration Loader.
Aggregates settings from YAML files and Environment variables.
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# Define Base Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dynamic Environment Loading
mode = os.getenv("MODE", "live")
if mode == "paper":
    env_file = ".env.paper"
    print(f" [LOADER] MODE=paper detected. Loading {env_file}")
else:
    env_file = os.getenv("ENV_FILE", ".env")
    
load_dotenv(BASE_DIR / env_file, override=True)


class APIKeys:
    """Data holder for API keys."""
    okx_api_key: str = ""
    okx_secret_key: str = ""
    okx_passphrase: str = ""
    bybit_api_key: str = ""
    bybit_secret_key: str = ""
    deepseek_api_key: str = ""


class ConfigLoader:
    """
    Configuration Aggregator.
    Loads x_strategy.yaml, trading_mode.yaml, symbols.yaml.
    """
    def __init__(self):
        self._strategy = self._load_yaml("x_strategy.yaml")
        self._trading = self._load_yaml("trading_mode.yaml")
        self._symbols = self._load_yaml("symbols.yaml")
        
        # Unified dictionary
        self._config = {**self._strategy, **self._trading, **self._symbols}
        
        # Load Keys
        self.api_keys = APIKeys()
        
        self.api_keys.okx_api_key = (
            os.getenv("OKX_API_KEY") or os.getenv("API_KEY") or "dummy_key"
        ).strip()
        self.api_keys.okx_secret_key = (
            os.getenv("OKX_SECRET_KEY") or os.getenv("SECRET_KEY") or "dummy_secret"
        ).strip()
        self.api_keys.okx_passphrase = (
            os.getenv("OKX_PASSPHRASE") or os.getenv("PASSPHRASE") or "dummy_pass"
        ).strip()
        
        self.api_keys.bybit_api_key = (
            os.getenv("BYBIT_API_KEY") or "dummy_key"
        ).strip()
        self.api_keys.bybit_secret_key = (
            os.getenv("BYBIT_SECRET_KEY") or "dummy_secret"
        ).strip()
        
        self.api_keys.deepseek_api_key = (
            os.getenv("DEEPSEEK_API_KEY", "").strip()
        )
        
        self.is_demo_mode = (mode == "paper")

    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """Safely loads a YAML file."""
        path = BASE_DIR / "config" / filename
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return yaml.safe_load(f) or {}
            except Exception as e:
                print(f"Error loading {filename}: {e}")
                return {}
        return {}

    # --- Typed Property Accessors ---

    @property
    def thresholds(self) -> Dict[str, float]:
        return self._strategy.get("SCORING", {}).get("THRESHOLDS", {})

    @property
    def weights(self) -> Dict[str, float]:
        return self._strategy.get("WEIGHTS", {})

    @property
    def engine_settings(self) -> Dict[str, Any]:
        return self._strategy.get("ENGINE_SETTINGS", {})

    @property
    def risk_settings(self) -> Dict[str, Any]:
        return self._strategy.get("RISK", {})
        
    @property
    def execution(self) -> Dict[str, Any]:
        return self._strategy.get("EXECUTION", {})

    @property
    def min_score(self) -> float:
        return self._strategy.get("SCORING", {}).get("MIN_FINAL_SCORE", 0.65)

    @property
    def modes(self) -> Dict[str, bool]:
        strat_modes = self._strategy.get("MODES", {})
        return strat_modes if strat_modes else self._trading.get("MODES", {})

    @property
    def is_x_mode(self) -> bool:
        return True 

    @property
    def is_ag_mode(self) -> bool:
        return self.modes.get("AG_MODE", False)

    @property
    def is_live_trading(self) -> bool:
        return self.modes.get("LIVE_TRADING", False)

    @is_live_trading.setter
    def is_live_trading(self, value: bool):
        if "MODES" not in self._strategy:
            self._strategy["MODES"] = {}
        self._strategy["MODES"]["LIVE_TRADING"] = value

    @property
    def use_sandbox(self) -> bool:
        return self.is_demo_mode or self.modes.get("USE_SANDBOX", False)
    
    @property
    def symbols(self) -> List[str]:
        return self._strategy.get("SYMBOLS") or self._symbols.get("SYMBOLS", [])
    
    @property
    def timeframe(self) -> str:
        return self._symbols.get("TIMEFRAME", "1m")

    @property
    def loop_delay(self) -> int:
        return self._symbols.get("LOOP_DELAY", 2)

    @property
    def DEEPSEEK_TRIGGER_MOVE(self) -> float:
        return self._strategy.get("FILTERS", {}).get("DEEPSEEK_TRIGGER_MOVE", 0.012)
    
    def get(self, key: str, default: Any = None) -> Any:
        return self._config.get(key, default)

# Global Singleton Instance
x_config = ConfigLoader()
