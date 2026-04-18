"""
Notification System.
"""
from utils.stability import setup_logger
logger, error_logger = setup_logger()

def send_notification(msg: str):
    logger.info(f"[NOTIFY] {msg}")
