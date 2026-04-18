from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_main_keyboard() -> InlineKeyboardMarkup:
    """
    Главное меню бота Aurora X-Mode.
    """
    keyboard = [
        [
            InlineKeyboardButton(text="🚀 START X-MODE", callback_data="start_aurora"),
            InlineKeyboardButton(text="🛑 STOP", callback_data="stop_aurora")
        ],
        [
            InlineKeyboardButton(text="🔥 X-Status (Live)", callback_data="x_status"),
            InlineKeyboardButton(text="📊 Balance", callback_data="balance")
        ],
        [
            InlineKeyboardButton(text="💼 Open Positions", callback_data="open_positions"),
            InlineKeyboardButton(text="📜 History & PnL", callback_data="closed_history")
        ],
        [
            InlineKeyboardButton(text="🔬 X-Diagnostics (Test)", callback_data="run_test")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
