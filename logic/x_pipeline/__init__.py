"""
AURORA X-STRATEGY Pipeline

Полная реализация X-Pipeline для боевого режима.
"""

from logic.x_pipeline.x_strategy import run_x_pipeline
from logic.x_pipeline.filters import is_trash_market

__all__ = ["run_x_pipeline", "is_trash_market"]

