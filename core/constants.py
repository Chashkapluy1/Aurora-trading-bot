"""
Константы для торгового бота.

Централизованное хранение всех магических чисел и строковых констант.
"""

from datetime import timedelta

# ============================================================================
# Временные интервалы (в секундах)
# ============================================================================

# Интервалы для периодических задач
RETRAIN_INTERVAL_SEC: int = 24 * 3600  # 24 часа
ADAPTIVE_DIGEST_INTERVAL_SEC: int = 720 * 60  # 12 часов
RETRAIN_ON_SAMPLES_INTERVAL_SEC: int = 900  # 15 минут
SRE_MONITOR_INTERVAL_SEC: int = 1800  # 30 минут
WEEKLY_OPTIMIZE_INTERVAL_SEC: int = 7 * 24 * 3600  # 7 дней
MISTAKE_LEARNING_INTERVAL_SEC: int = 24 * 3600  # 24 часа
PERFORMANCE_REPORT_INTERVAL_SEC: int = 24 * 3600  # 24 часа
DRIFT_MONITOR_INTERVAL_SEC: int = 6 * 3600  # 6 часов
HEALTH_MONITOR_INTERVAL_SEC: int = 3600  # 1 час
EQUITY_WATCHER_INTERVAL_SEC: int = 300  # 5 минут
TIME_DRIFT_MONITOR_INTERVAL_SEC: int = 3600  # 1 час
RL_OFFLINE_EVAL_INTERVAL_SEC: int = 6 * 3600  # 6 часов
HEALTH_BATCH_ALERTS_INTERVAL_SEC: int = 1800  # 30 минут
TCA_REPORT_INTERVAL_SEC: int = 24 * 3600  # 24 часа
PANIC_POLICY_MONITOR_INTERVAL_SEC: int = 600  # 10 минут
ROTATION_WATCHDOG_INTERVAL_SEC: int = 10  # 10 секунд

# Таймауты
COOLDOWN_PAUSE_SEC: int = 60
CRITICAL_ERROR_PAUSE_SEC: int = 900  # 15 минут
WORKER_SLEEP_DEFAULT_SEC: int = 300  # 5 минут

# ============================================================================
# Параметры базы данных
# ============================================================================

DB_TIMEOUT_SEC: int = 10
DB_MAX_RETRIES: int = 5
DB_RETRY_BASE_DELAY_SEC: float = 0.1
DB_RETRY_MAX_DELAY_SEC: float = 1.0
DB_BUSY_TIMEOUT_MS: int = 5000

# ============================================================================
# Параметры биржи
# ============================================================================

EXCHANGE_RETRY_MAX_ATTEMPTS: int = 3
EXCHANGE_RETRY_MIN_WAIT_SEC: int = 2
EXCHANGE_RETRY_MAX_WAIT_SEC: int = 10
EXCHANGE_HTTP_TIMEOUT_SEC: int = 10
EXCHANGE_RATE_LIMIT_SLEEP_SEC: float = 0.5

# Торговые параметры
DEFAULT_LEVERAGE: int = 3
DEFAULT_TD_MODE: str = "cross"
DEFAULT_MGN_MODE: str = "cross"
DEFAULT_POS_SIDE: str = "net"  # net для фьючерсов (long/short в одной позиции)
PRICE_TOLERANCE: float = 0.001  # 0.1%

# ============================================================================
# Параметры риск-менеджмента
# ============================================================================

DEFAULT_RISK_PER_TRADE_PCT: float = 0.01  # 1%
MAX_RISK_PER_TRADE_PCT: float = 0.05  # 5%
MIN_REWARD_RISK_RATIO: float = 1.5
MAX_DAILY_DRAWDOWN_PCT: float = 0.03  # 3%
MAX_EXPOSURE_PCT: float = 0.25  # 25%

# ============================================================================
# Параметры ML
# ============================================================================

ML_RETRAIN_MIN_EXAMPLES: int = 500
ML_RETRAIN_FREQUENCY_HOURS: int = 24
ML_DECAY_FACTOR: float = 0.9

# ============================================================================
# Параметры проскальзывания
# ============================================================================

DEFAULT_SLIPPAGE_PCT: float = 0.001  # 0.1%
MAX_EXPECTED_SLIPPAGE_BPS: int = 50  # 50 базисных пунктов

# ============================================================================
# Параметры анализа
# ============================================================================

RSI_OVERSOLD: int = 30
RSI_OVERBOUGHT: int = 70
ATR_LENGTH: int = 14
FIBONACCI_LEVELS: list[float] = [0.236, 0.382, 0.5, 0.618, 0.786]
FIBONACCI_LOOKBACK_PERIOD: int = 100  # Количество свечей для расчета уровней Фибоначчи

# Параметры графиков
CHART_FIGSIZE_WIDTH: int = 12
CHART_FIGSIZE_HEIGHT: int = 8
CHART_HEIGHT_RATIO_MAIN: int = 3  # Соотношение высоты основного графика
CHART_HEIGHT_RATIO_SUB: int = 1  # Соотношение высоты дополнительного графика
CHART_LOOKBACK_PERIOD: int = 200  # Количество свечей для отображения на графике

# ============================================================================
# Параметры AI (DeepSeek)
# ============================================================================

AI_ANALYSIS_TEMPERATURE: float = 0.7
AI_EXPLANATION_TEMPERATURE: float = 0.5
AI_EXPLANATION_MAX_TOKENS: int = 2000
AI_CONNECT_TIMEOUT_SEC: float = 30.0
AI_REQUEST_TIMEOUT_SEC: float = 120.0

# Circuit Breaker для AI API
AI_CIRCUIT_BREAKER_FAILURE_THRESHOLD: int = 5
AI_CIRCUIT_BREAKER_SUCCESS_THRESHOLD: int = 2
AI_CIRCUIT_BREAKER_TIMEOUT_SEC: int = 300  # 5 минут

# Множитель для экспоненциальной задержки при повторах
EXCHANGE_RETRY_MULTIPLIER: float = 2.0

# ============================================================================
# Параметры кэширования
# ============================================================================

CACHE_DEFAULT_TTL_SEC: int = 60
CACHE_OHLCV_TTL_SEC: int = 60
CACHE_MARKET_DATA_TTL_SEC: int = 300  # 5 минут

# ============================================================================
# Параметры логирования
# ============================================================================

LOG_MAX_BYTES: int = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT: int = 5

# ============================================================================
# Строковые константы
# ============================================================================

SYSTEM_USER_NAME: str = "System Worker"
SYSTEM_USER_USERNAME: str = "NexusWorker"
DEFAULT_COIN: str = "USDT"
DEFAULT_IDEMPOTENCY_PREFIX: str = "mon"

# ============================================================================
# Параметры Telegram бота
# ============================================================================

# Таймауты HTTPX клиента (в секундах)
TELEGRAM_CONNECT_TIMEOUT_SEC: float = 60.0
TELEGRAM_READ_TIMEOUT_SEC: float = 120.0
TELEGRAM_WRITE_TIMEOUT_SEC: float = 60.0
TELEGRAM_CONNECTION_POOL_SIZE: int = 16
TELEGRAM_HTTP_VERSION: str = "1.1"

# Параметры polling
TELEGRAM_POLL_INTERVAL_SEC: float = 1.0
TELEGRAM_POLL_TIMEOUT_SEC: int = 30
TELEGRAM_BOOTSTRAP_RETRIES: int = -1  # Бесконечные попытки
TELEGRAM_DELETE_WEBHOOK_TIMEOUT_SEC: int = 60  # Увеличено для стабильности
TELEGRAM_API_CHECK_TIMEOUT_SEC: int = 60  # Увеличено для стабильности

# Группы обработчиков
TELEGRAM_LOG_HANDLER_GROUP: int = -1

# Разделитель для логов
LOG_SEPARATOR_LENGTH: int = 70

# Параметры обработки ошибок
MAX_ERROR_TEXT_LENGTH: int = 500

# Статусы сделок
TRADE_STATUS_OPEN: str = "open"
TRADE_STATUS_CLOSED: str = "closed"
TRADE_STATUS_BREAKEVEN: str = "breakeven"
TRADE_STATUS_TRAILING: str = "trailing"

# Решения AI
AI_DECISION_BUY: str = "BUY"
AI_DECISION_SELL: str = "SELL"
AI_DECISION_WAIT: str = "WAIT"

# Контексты рынка
MARKET_CONTEXT_TREND: str = "trend"
MARKET_CONTEXT_RANGE: str = "range"
MARKET_CONTEXT_FLAT: str = "flat"
MARKET_CONTEXT_VOLATILE: str = "volatile"
MARKET_CONTEXT_UNKNOWN: str = "unknown"

# Планы исполнения
EXECUTION_PLAN_IMMEDIATE: str = "IMMEDIATE"
EXECUTION_PLAN_POV: str = "POV"
EXECUTION_PLAN_TWAP: str = "TWAP"
EXECUTION_PLAN_IS: str = "IS"

# ============================================================================
# Параметры Open Interest (OI) анализа
# ============================================================================

OI_SHORT_WINDOW: int = 5  # Короткое окно для расчета тренда OI
OI_LONG_WINDOW: int = 20  # Длинное окно для расчета тренда OI
OI_AVG_WINDOW: int = 20  # Окно для расчета среднего OI
OI_ACCUMULATION_THRESHOLD: float = 1.12  # Порог для определения накопления (12% выше среднего)
OI_LIQUIDATION_THRESHOLD: float = 0.9  # Порог для определения ликвидации (10% ниже среднего)

# ============================================================================
# Параметры RL (Reinforcement Learning)
# ============================================================================

RL_POLICY_BLEND_ALPHA_DEFAULT: float = 0.5  # Коэффициент смешивания для RL политики

# Параметры исполнения ордеров
EXECUTION_DEPTH_FACTOR_IS: float = 0.1  # Фактор глубины для IS
EXECUTION_DEPTH_FACTOR_POV: float = 0.2  # Фактор глубины для POV
EXECUTION_DEPTH_FACTOR_TWAP: float = 0.15  # Фактор глубины для TWAP
EXECUTION_DEPTH_LOOKUP: int = 20  # Количество уровней стакана для анализа
EXECUTION_ORDER_BOOK_LIMIT: int = 50  # Лимит уровней стакана для получения
EXECUTION_QTY_DEPTH_RATIO_IMMEDIATE: float = 0.05  # Порог для немедленного исполнения
EXECUTION_QTY_DEPTH_RATIO_POV: float = 0.1  # Порог для POV исполнения
EXECUTION_SLEEP_DEFAULT_SEC: float = 1.0  # Дефолтный интервал между слайсами
EXECUTION_SLEEP_IS_SEC: float = 0.5  # Интервал для IS
EXECUTION_SLEEP_POV_SEC: float = 2.0  # Интервал для POV
EXECUTION_SLEEP_TWAP_SEC: float = 5.0  # Интервал для TWAP
EXECUTION_SLICE_MAX_IS: int = 10  # Максимум слайсов для IS
EXECUTION_SLICE_MAX_POV: int = 20  # Максимум слайсов для POV
EXECUTION_SLICE_MAX_TWAP: int = 30  # Максимум слайсов для TWAP
EXECUTION_SLICE_MIN: int = 1  # Минимум слайсов
EXECUTION_SLICE_MIN_POV: int = 3  # Минимум слайсов для POV
EXECUTION_SLICE_MIN_TWAP: int = 5  # Минимум слайсов для TWAP
EXECUTION_VOLATILITY_THRESHOLD_HIGH: float = 0.03  # Высокий порог волатильности (3%)
EXECUTION_VOLATILITY_THRESHOLD_LOW: float = 0.01  # Низкий порог волатильности (1%)

# ============================================================================
# Интервалы времени для timedelta
# ============================================================================

ONE_MINUTE: timedelta = timedelta(minutes=1)
FIVE_MINUTES: timedelta = timedelta(minutes=5)
FIFTEEN_MINUTES: timedelta = timedelta(minutes=15)
ONE_HOUR: timedelta = timedelta(hours=1)
SIX_HOURS: timedelta = timedelta(hours=6)
TWELVE_HOURS: timedelta = timedelta(hours=12)
ONE_DAY: timedelta = timedelta(days=1)
ONE_WEEK: timedelta = timedelta(weeks=1)

