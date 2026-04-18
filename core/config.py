"""
Lightweight runtime configuration loader.

Provides a simple JSON-backed configuration object with sane defaults.
The loader falls back to in-repo defaults when an overrides file is
missing and performs a shallow merge so that partial configs remain
usable.
"""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
from typing import Any, Dict, MutableMapping


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = BASE_DIR / "config.json"

DEFAULT_CONFIG: Dict[str, Any] = {
    "exchange": {
        "name": "okx",
        "idempotency_prefix": "mon",
        "max_retries": 5,
        "rate_limit_sleep": 0.5,
    },
    "risk": {
        "max_daily_drawdown_pct": 0.03,
        "max_exposure_pct": 0.25,
        "risk_per_trade_pct": 0.01,
        "kelly_fraction": 0.5,
    },
    "trading": {
        "default_sl_atr_mult": 2.5,
        "default_tp_atr_mult": 3.5,
        "aggressive_mode": False,
    },
    "ml": {
        "retrain_min_examples": 500,
        "retrain_frequency_hours": 24,
    },
    "monitoring": {
        "telegram_chat_id": None,
        "alert_threshold_drawdown": 0.05,
    },
}


def _deep_update(base: MutableMapping[str, Any], updates: MutableMapping[str, Any]) -> None:
    """Recursively overlay ``updates`` onto ``base``."""
    for key, value in updates.items():
        if (
            isinstance(value, MutableMapping)
            and key in base
            and isinstance(base[key], MutableMapping)
        ):
            _deep_update(base[key], value)
        else:
            base[key] = value


def load_config(path: str | os.PathLike[str] | None = None) -> Dict[str, Any]:
    """
    Load configuration from JSON file overriding defaults.

    Args:
        path: Optional path to JSON config. When omitted, ``config.json``
            in the repository root is used if it exists.

    Returns:
        A dictionary with merged configuration values.
    """
    cfg = copy.deepcopy(DEFAULT_CONFIG)
    config_path = Path(path) if path is not None else DEFAULT_CONFIG_PATH

    if config_path.exists():
        try:
            file_config = json.loads(config_path.read_text(encoding="utf-8"))
            if isinstance(file_config, MutableMapping):
                _deep_update(cfg, file_config)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in config file {config_path}: {exc}") from exc

    return cfg


CONFIG = load_config()


