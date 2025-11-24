# 🆔 ПАСПОРТ ПРОЕКТА AURORA v3.1 (X-Strategy Edition Final)

## 📋 Основная информация

*   **Название:** AURORA v3 (X-Strategy Edition)
*   **Версия:** 3.1.0 (Final Release)
*   **Тип:** Автономный торговый бот для криптовалютных фьючерсов (OKX)
*   **Основная стратегия:** TFAS (Total Fusion Analysis System)
*   **Язык программирования:** Python 3.12+
*   **Режимы работы:** Paper Trading (Демо), Live Trading (Боевой)
*   **Интерфейс:** Telegram Bot (@SuperBtcSignal_Bot)

---

## 🧠 Архитектура и Логика (X-Strategy)

### 1. 🌊 X-Pipeline (Конвейер анализа)
Центральный компонент, объединяющий все аналитические модули.

*   **Impulse Engine:** Анализ скорости цены, всплесков объема, давления в стакане.
*   **Breakout Engine:** Поиск уровней поддержки/сопротивления, детектор пробоев, фильтр ложных пробоев.
*   **Reversal Engine:** Карта ликвидаций, паттерны капитуляции, смена моментума.
*   **TFAS v3:** Мульти-таймфреймовый анализ (1m-1d), взвешенный Score. Порог входа: Score >= 0.63.

### 2. 🤖 DeepSeek Validator (AI)
Гибридная система валидации сигналов с использованием LLM DeepSeek-V3.

*   **Sniper Mode:** Вызывается ТОЛЬКО при идеальных технических условиях (Score > 0.82, Impulse, Breakout, Volatility).
*   **Economy Mode:** Активируется только если цена прошла >1.2% от консолидации.
*   **Функция:** Фильтрует "шумные" сигналы, подтверждает контекст сделки.
*   **Rate Limit:** 1 запрос в 30 сек на символ.

### 3. ⚙️ Исполнение (Execution)
Полностью переработанное ядро исполнения ордеров для OKX API V5.

*   **Soft-OCO:** Программная реализация One-Cancels-the-Other. Автоматически отменяет TP при срабатывании SL и наоборот.
*   **Типы ордеров:**
    *   Вход: Market Order (с проверкой проскальзывания).
    *   Стоп-лосс: Conditional Order (на сервере биржи).
    *   Тейк-профит: Conditional Order (на сервере биржи).
    *   Trailing Stop: Move Order Stop (на сервере биржи).
*   **Resilience:** Все сетевые вызовы обернуты в `retry_async` с экспоненциальной задержкой. Полная защита от падений сети.

### 4. ⚖️ Риск-менеджмент
*   **Adaptive Leverage:** Плечо 5x-20x в зависимости от волатильности (ATR).
*   **Position Sizing:** Расчет лота на основе риска на сделку (2%) и депозита.
*   **Global Risk Lock:** Блокировка торгов при достижении дневной просадки (10%).

---

## 💻 Технический Стек

*   **Core:** Python 3.12, `asyncio` (Event Loop).
*   **Exchange:** `ccxt` (OKX V5 API).
*   **Data:** `pandas`, `numpy` (Vectorized analysis).
*   **DB:** `aiosqlite` (Async SQLite).
*   **Bot:** `aiogram 3.x`.
*   **AI:** DeepSeek API (via `aiohttp`).

---

## 🚀 Запуск и Управление

### 1. Конфигурация
Файлы `.env` (Live) и `.env.paper` (Demo).
Ключи: `OKX_API_KEY`, `OKX_SECRET_KEY`, `OKX_PASSPHRASE`, `DEEPSEEK_API_KEY`.

### 2. Команды запуска
*   **Paper (Demo):** `python start_paper.py`
*   **Live (Real):** `python start_live.py` (Требует подтверждения)
*   **Telegram Only:** `python start_aurora.py` (Торговля запускается через меню)

### 3. Telegram Меню
*   **🚀 START X-MODE:** Запуск циклов анализа.
*   **🛑 STOP:** Мягкая остановка.
*   **🔥 X-Status:** Статус системы, Equity, PnL открытых позиций.
*   **💰 Balance:** Баланс кошелька (USDT).
*   **💼 Open Positions:** Детальный список позиций.
*   **📜 History & PnL:** История последних 20 сделок.

---

## ✅ Текущий Статус (Checklist)

- [x] **Core Resilience:** Исправлен `time.sleep` в async-коде.
- [x] **Notify:** Исправлен `async` без `await`.
- [x] **Trader:** Полная поддержка OKX V5 (String params).
- [x] **Soft-OCO:** Мониторинг и очистка ордеров работает.
- [x] **DeepSeek:** Интеграция завершена, контроллер настроен.
- [x] **UI:** Кнопки Telegram не пропадают, работают корректно.
- [x] **DB:** Перевод на асинхронный `DBManager`.

**Статус проекта: ГОТОВ К ТОРГОВЛЕ (PRODUCTION READY)**
