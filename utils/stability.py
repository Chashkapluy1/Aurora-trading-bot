"""
System Stability & Logging Module.
Provides structured logging configuration.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from typing import Tuple, Optional
from pathlib import Path

# Constants
BASE_DIR = Path(__file__).resolve().parent.parent
ERROR_LOG_FILE = BASE_DIR / "error.log"

# Singleton Instances
_info_logger_instance: Optional[logging.Logger] = None
_error_logger_instance: Optional[logging.Logger] = None


def setup_logger() -> Tuple[logging.Logger, logging.Logger]:
    """
    Configures and returns the main loggers.
    
    Returns:
        Tuple[logging.Logger, logging.Logger]: (InfoLogger, ErrorLogger)
    """
    global _info_logger_instance, _error_logger_instance

    if _info_logger_instance and _error_logger_instance:
        return _info_logger_instance, _error_logger_instance

    # 1. Info Logger (Console Output)
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)]
    )
    
    info_logger = logging.getLogger("NexusBot")
    info_logger.setLevel(logging.INFO)

    # Silence noisy third-party libraries
    noisy_libs = [
        "httpx", "telegram", "httpcore", "ccxt", 
        "urllib3", "asyncio", "aiosqlite"
    ]
    for lib in noisy_libs:
        logging.getLogger(lib).setLevel(logging.WARNING)

    # 2. Error Logger (File Output)
    error_logger = logging.getLogger("NexusError")
    error_logger.setLevel(logging.ERROR)
    error_logger.propagate = False

    if not error_logger.handlers:
        try:
            handler = RotatingFileHandler(
                filename=ERROR_LOG_FILE,
                maxBytes=5 * 1024 * 1024,  # 5 MB
                backupCount=3,
                encoding="utf-8",
            )
            formatter = logging.Formatter(
                "%(asctime)s - %(levelname)s - %(name)s - %(filename)s:%(lineno)d - %(message)s\n"
                "--- TRACEBACK ---\n%(exc_info)s\n--- END TRACEBACK ---\n"
            )
            handler.setFormatter(formatter)
            error_logger.addHandler(handler)
        except Exception as e:
            # Fallback to console if file access fails
            print(f"Failed to setup error logger file handler: {e}")

    _info_logger_instance = info_logger
    _error_logger_instance = error_logger

    return info_logger, error_logger
