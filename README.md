# Nexus Enterprise Trading Bot v3.2

Автономный торговый бот для криптовалютных бирж с использованием искусственного интеллекта, машинного обучения и reinforcement learning.

## 🚀 Основные возможности

- **Автономная торговля** - Полностью автоматизированная торговля на криптобирже OKX
- **AI-анализ** - Интеграция с DeepSeek AI для анализа рынка
- **ML-фильтрация** - CatBoost модель для фильтрации сигналов
- **Reinforcement Learning** - Адаптивное обучение и оптимизация стратегий
- **Множество стратегий** - 6+ торговых стратегий с динамической загрузкой
- **Управление рисками** - Продвинутый риск-менеджмент и контроль просадки
- **Telegram интерфейс** - Удобное управление через Telegram бота
- **Paper Trading** - Демо-режим для тестирования без риска

## 📋 Предварительные требования

1. **Python 3.9+** (рекомендуется 3.10+)
2. **Redis** (для кэширования данных)
3. **API ключи:**
   - DeepSeek AI API ключ
   - Telegram Bot Token
   - OKX Exchange API ключи (для торговли)

## 🔄 CI/CD Pipeline

Проект настроен с GitHub Actions для автоматической проверки кода:
- ✅ Линтинг (flake8, black, isort)
- ✅ Тесты (pytest)
- ✅ Проверка типов (mypy)
- 📱 Уведомления в Telegram

**Настройка:** Добавьте секреты `TELEGRAM_TOKEN` и `TELEGRAM_TO` в GitHub Settings → Secrets

Подробнее: [.github/README.md](.github/README.md)

---

## 🐳 Быстрый старт с Docker (Рекомендуется)

### Деплой на сервер

Полная инструкция по деплою на сервер через Docker находится в файле **[DEPLOY.md](DEPLOY.md)**

**Краткая версия:**

```bash
# 1. Клонировать репозиторий
git clone https://github.com/YOUR_USERNAME/aurora-trading-bot.git
cd aurora-trading-bot

# 2. Создать .env.live файл (скопировать из env.example)
cp env.example .env.live
nano .env.live  # Заполнить все ключи

# 3. Запустить через Docker Compose
docker-compose up -d

# 4. Просмотреть логи
docker-compose logs -f aurora-bot
```

---

## 🛠️ Установка (Локальная разработка)

### Шаг 1: Клонирование и настройка окружения

```bash
# Активация виртуального окружения
# Windows PowerShell
.\venv\Scripts\Activate.ps1

# Windows CMD
venv\Scripts\activate.bat

# Linux/Mac
source venv/bin/activate
```

### Шаг 2: Установка зависимостей

```bash
pip install -r requirements.txt
```

### Шаг 3: Настройка переменных окружения

Создайте файлы `.env.paper` (для демо-режима) и `.env.live` (для реальной торговли):

```env
# DeepSeek AI API
DEEPSEEK_API_KEY=your_deepseek_api_key_here

# Telegram Bot
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_ADMIN_CHAT_ID=your_telegram_chat_id_here

# OKX Exchange API
OKX_API_KEY=your_okx_api_key_here
OKX_API_SECRET=your_okx_api_secret_here
OKX_PASSPHRASE=your_okx_passphrase_here

# Опциональные API ключи
NEWS_API_KEY=your_news_api_key_here
CRYPTO_PANIC_API_KEY=your_crypto_panic_key_here

# Redis
REDIS_URL=redis://localhost:6379/0

# Настройки
LOG_LEVEL=INFO
LIVE_TRADING_ENABLED=False  # True для реальной торговли
```

### Шаг 4: Запуск Redis

```bash
# Windows (Chocolatey)
redis-server

# Linux/Mac
redis-server

# Или Docker
docker run -d -p 6379:6379 redis:latest
```

## 🎯 Запуск

### Вариант 1: Paper Trading (Демо-режим)

**Рекомендуется для начала!**

```bash
# Windows PowerShell (из корня проекта)
python start_aurora.py

# Реальная торговля
python start_aurora.py --live

# С указанием файла окружения
python start_aurora.py --env .env.paper
python start_aurora.py --env .env.live --live
```

### Вариант 2: Telegram-бот для мониторинга

**Отдельный процесс для просмотра статистики и уведомлений**

```bash
# Настройка токена бота
# 1. Откройте config/telegram_config.py
# 2. Вставьте токен от @BotFather в TELEGRAM_BOT_TOKEN
# 3. Опционально: укажите TELEGRAM_CHAT_ID для уведомлений

# Запуск Telegram-бота
python telegram/tg_bot.py
```

**Примечание:** Telegram-бот работает независимо от торгового бота и не блокирует торговлю.

## 📱 Telegram Bot Команды

### Aurora v3 Telegram Bot (telegram/tg_bot.py)

- `/start` - Проверка связи с ботом
- `/status` - Баланс, режим, активная монета, режим рынка
- `/positions` - Текущие открытые позиции из базы данных
- `/profit` - Суммарный PnL за сегодня
- `/last` - Последние 5 сделок из базы данных

### Уведомления

Бот автоматически отправляет уведомления при:
- Открытии сделки
- Закрытии сделки
- Ошибках (опционально)

**Настройка уведомлений:** Укажите `TELEGRAM_CHAT_ID` в `config/telegram_config.py`

## 🏗️ Архитектура проекта

```
analitic_BOT/
├── artificial_intelligence/    # AI и ML модули
│   ├── deepseek_module.py     # DeepSeek AI интеграция
│   ├── ml_predictor.py         # ML предсказания
│   └── adaptive_learning/      # Адаптивное обучение
├── core/                       # Ядро системы
│   ├── constants.py            # Константы
│   ├── exceptions.py          # Исключения
│   └── config.py              # Конфигурация
├── data/                       # Данные и БД
│   ├── database_manager.py    # Менеджер БД
│   └── cache_manager.py       # Redis кэш
├── logic/                      # Бизнес-логика
│   ├── main_bot.py           # Telegram бот
│   ├── analysis_engine.py    # Аналитический движок
│   ├── strategy_manager.py    # Менеджер стратегий
│   ├── handlers.py           # Обработчики команд
│   ├── rl/                   # Reinforcement Learning
│   └── utils/                # Утилиты
├── strategies/                # Торговые стратегии
│   ├── strat_trend_following.py
│   ├── strat_correlation.py
│   ├── strat_mean_reversion.py
│   ├── strat_breakout.py
│   ├── strat_news.py
│   └── pump_detector.py
├── tools/                     # Инструменты
│   ├── execution.py          # Исполнение ордеров
│   ├── trader_module.py      # Модуль торговли
│   ├── start_paper.py        # Запуск демо-режима
│   └── start_live.py         # Запуск реального режима
├── settings/                  # Настройки
│   ├── config.py            # Основные настройки
│   ├── phases.py            # Торговые фазы
│   └── trading_profile.py   # Профили торговли
└── worker.py                 # Автономный воркер
```

## 🎨 Основные компоненты

### 1. Analysis Engine
Комплексный анализ рынка с использованием:
- Технических индикаторов (EMA, RSI, ATR, Fibonacci)
- Анализа корреляций с BTC
- Обнаружения аномалий
- Анализа Open Interest
- Определения режима рынка

### 2. Trading Strategies
- **Trend Following** - Следование за трендом
- **Correlation** - Анализ относительной силы
- **Mean Reversion** - Возврат к среднему
- **Breakout** - Обнаружение пробоев
- **News** - Анализ новостного сентимента
- **Pump Detector** - Обнаружение пампов

### 3. Machine Learning
- CatBoost модель для фильтрации сигналов
- Автоматическое переобучение
- Feature engineering
- Обратная связь от сделок

### 4. Artificial Intelligence
- Интеграция с DeepSeek AI
- Генерация торговых решений
- Объяснение решений
- Адаптация к контексту рынка

### 5. Reinforcement Learning
- Multi-armed bandit для выбора стратегий
- Оффлайн обучение политик
- A/B тестирование
- Адаптация весов стратегий

### 6. Execution Engine
Продвинутое исполнение ордеров:
- IMMEDIATE - Немедленное исполнение
- POV - Percentage of Volume
- TWAP - Time Weighted Average Price
- IS - Implementation Shortfall

### 7. Risk Management
- Расчет размера позиции
- Управление просадкой
- Ограничение экспозиции
- Диверсификация портфеля
- Kelly Criterion (опционально)

## 📊 Мониторинг

- Health checks
- Performance metrics
- Error logging
- Telegram alerts
- Drift monitoring
- SRE metrics

## 🔒 Безопасность

- Разделение ключей для демо и реальной торговли
- Шифрование чувствительных данных
- Ротация API ключей
- Circuit breaker для защиты от ошибок
- Валидация всех входных данных

## 📈 Торговые фазы

### Learning Phase
Агрессивная фаза обучения для быстрого накопления данных.

### High Return Low Risk Phase
Фаза высокой доходности с низким риском.

## 🛑 Остановка воркера

1. **Через Telegram:** `/stop` (только для админа)
2. **Через файл:** Создайте файл `STOP_WORKER` в корне проекта
3. **Через терминал:** `Ctrl+C`

## 🐛 Решение проблем

### Ошибка подключения к Redis
```
Ошибка: Connection refused
```
**Решение:** Убедитесь, что Redis запущен на `localhost:6379`

### Ошибка API ключей
```
ValueError: Ключи OKX не найдены в .env файле
```
**Решение:** Проверьте файлы `.env.paper` или `.env.live`

### Ошибка импорта модулей
```
ModuleNotFoundError: No module named '...'
```
**Решение:**
1. Убедитесь, что виртуальное окружение активировано
2. Установите зависимости: `pip install -r requirements.txt`

### Ошибка Telegram Bot API
```
telegram.error.InvalidToken
```
**Решение:** Проверьте правильность `TELEGRAM_BOT_TOKEN` в `.env` файле

## 📚 Дополнительная документация

- **PROJECT_PASSPORT.md** - Полный паспорт проекта со всеми функциями
- **REFACTORING_*.md** - Отчеты о рефакторинге
- Docstrings в коде (Google style)

## 📝 Важные файлы

- База данных: `oracle_nexus.db` (создается автоматически)
- Модель ML: `catboost_model.joblib` (создается при обучении)
- Логи ошибок: `error.log`
- Конфигурация фаз: `settings/phases.py`

## 🔧 Технологический стек

- Python 3.9+
- CCXT - Универсальный API для криптобирж
- Telegram Bot API
- DeepSeek AI
- CatBoost
- Redis
- SQLite
- Pandas / Pandas TA
- Matplotlib

## ⚠️ Предупреждения

1. **Всегда тестируйте в демо-режиме перед реальной торговлей**
2. **Используйте `.env.paper` для тестирования**
3. **Используйте `.env.live` только для реальной торговли**
4. **Начните с минимальных сумм**
5. **Мониторьте производительность регулярно**

## 📞 Поддержка

Для вопросов и проблем проверьте:
- Логи в `error.log`
- Документацию в `PROJECT_PASSPORT.md`
- Docstrings в коде

## 📄 Лицензия

Проект для личного использования.

---

**Версия:** 3.2  
**Последнее обновление:** 2024
