# 🚀 Aurora Trading Bot

![YaCut CI/CD](https://github.com/Chashkapluy1/async-yacut/actions/workflows/main.yml/badge.svg)


<div align="center">

![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)
![License](https://img.shields.io/badge/License-Private-red.svg)
![Status](https://img.shields.io/badge/Status-Production%20Ready-success.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)

**Автономный торговый бот для криптовалютных фьючерсов с AI-валидацией сигналов**

[Особенности](#-особенности) • [Быстрый старт](#-быстрый-старт) • [Документация](#-документация) • [CI/CD](#-cicd)

</div>

---

## 📖 О проекте

**Aurora Trading Bot** — это продвинутый торговый бот для автоматической торговли криптовалютными фьючерсами на бирже OKX. Бот использует комплексную систему анализа рынка (TFAS), AI-валидацию сигналов через DeepSeek и адаптивное управление рисками.

### 🎯 Основные возможности

- 🤖 **Автоматическая торговля** на криптовалютных фьючерсах
- 🧠 **AI-валидация** сигналов через DeepSeek-V3
- 📊 **Мульти-таймфреймовый анализ** (1m-1d)
- ⚡ **Адаптивное управление рисками** с динамическим плечом
- 📱 **Telegram интерфейс** для управления и мониторинга
- 🐳 **Docker контейнеризация** для простого деплоя
- 🔄 **CI/CD** с автоматическим деплоем

---

## ✨ Особенности

### 🧠 X-Strategy Pipeline

Комплексная система анализа рынка, объединяющая:

- **Impulse Engine** — анализ скорости цены и всплесков объема
- **Breakout Engine** — детектор пробоев уровней поддержки/сопротивления
- **Reversal Engine** — карта ликвидаций и паттерны разворота
- **TFAS v3** — мульти-таймфреймовый анализ с взвешенным Score

### 🤖 AI-Валидация (DeepSeek)

- **Sniper Mode** — активация при идеальных условиях (Score > 0.82)
- **Economy Mode** — фильтрация шумных сигналов
- **Rate Limiting** — оптимизация использования API

### ⚖️ Управление рисками

- **Adaptive Leverage** — динамическое плечо 5x-20x
- **Position Sizing** — расчет размера позиции на основе риска
- **Global Risk Lock** — защита от больших просадок

### 🔄 Исполнение ордеров

- **Soft-OCO** — программная реализация One-Cancels-the-Other
- **Conditional Orders** — стоп-лосс и тейк-профит на сервере биржи
- **Trailing Stop** — автоматическое перемещение стоп-лосса
- **Resilience** — защита от сетевых сбоев с автоматическими повторами

---

## 🚀 Быстрый старт

### Требования

- Python 3.12+
- Docker и Docker Compose (для production)
- API ключи OKX
- Telegram Bot Token (опционально)
- DeepSeek API Key (опционально)

### Установка

1. **Клонируйте репозиторий:**

```bash
git clone https://github.com/Chashkapluy1/Aurora-trading-bot.git
cd Aurora-trading-bot
```

2. **Установите зависимости:**

```bash
pip install -r requirements.txt
```

3. **Настройте переменные окружения:**

```bash
cp env.example .env.live
# Отредактируйте .env.live и добавьте ваши ключи
```

4. **Запустите бота:**

```bash
# Paper Trading (демо)
python start_paper.py

# Live Trading (реальная торговля)
python start_live.py
```

### Docker (Production)

```bash
# Сборка образа
docker build -t aurora-trading-bot .

# Запуск через Docker Compose
docker compose -f docker-compose.production.yml up -d

# Просмотр логов
docker compose -f docker-compose.production.yml logs -f aurora-bot
```

---

## 📱 Telegram интерфейс

Бот предоставляет удобный интерфейс для управления и мониторинга:

- 🚀 **START X-MODE** — запуск торговых циклов
- 🛑 **STOP** — остановка торговли
- 🔥 **X-Status** — статус системы и открытых позиций
- 💰 **Balance** — баланс кошелька
- 💼 **Open Positions** — список открытых позиций
- 📜 **History & PnL** — история сделок и прибыль/убыток

---

## 🔄 CI/CD

Проект настроен с автоматическим CI/CD через GitHub Actions:

- ✅ **Автоматические тесты** при каждом push
- 🐳 **Сборка Docker образа** и публикация в Docker Hub
- 🚀 **Автоматический деплой** на сервер
- 📱 **Уведомления в Telegram** о статусе деплоя

### Настройка CI/CD

См. [.github/README.md](.github/README.md) для подробных инструкций по настройке секретов и деплоя.

---

## 📁 Структура проекта

```
Aurora-trading-bot/
├── config/              # Конфигурация и настройки
├── core/                # Ядро системы (trader, controller, resilience)
├── logic/               # Торговая логика
│   ├── x_pipeline/      # X-Strategy конвейер
│   ├── impulse_engine/ # Анализ импульсов
│   ├── breakout_engine/ # Детектор пробоев
│   ├── reversal_engine/ # Анализ разворотов
│   └── ai_validator/    # AI-валидация (DeepSeek)
├── risk/                # Управление рисками
├── telegram_bot/        # Telegram интерфейс
├── utils/               # Вспомогательные утилиты
├── start_live.py        # Точка входа для live trading
├── start_paper.py       # Точка входа для paper trading
├── Dockerfile           # Docker образ
└── docker-compose.production.yml  # Production конфигурация
```

---

## 🔧 Конфигурация

Основные настройки находятся в:

- `.env.live` — переменные окружения для live trading
- `.env.paper` — переменные окружения для paper trading
- `config/` — YAML конфигурационные файлы

### Необходимые переменные окружения

```env
# OKX Exchange
OKX_API_KEY=your_api_key
OKX_SECRET_KEY=your_secret_key
OKX_PASSPHRASE=your_passphrase

# Telegram Bot (опционально)
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_ADMIN_CHAT_ID=your_chat_id

# DeepSeek AI (опционально)
DEEPSEEK_API_KEY=your_deepseek_key
```

---

## 📊 Режимы работы

### Paper Trading (Демо)
- Использует демо-счет OKX
- Безопасное тестирование стратегий
- Реальные ордера на демо-сервере

### Live Trading (Реальная торговля)
- Реальная торговля с реальными деньгами
- Требует подтверждения
- Полный контроль через Telegram

---

## 🛠️ Разработка

### Установка для разработки

```bash
# Создайте виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установите зависимости
pip install -r requirements.txt
```

### Запуск тестов

```bash
pytest
```

### Форматирование кода

```bash
black .
isort .
flake8 .
```

---

## 📚 Документация

- [BOT_PASSPORT.md](BOT_PASSPORT.md) — подробный паспорт проекта
- [.github/README.md](.github/README.md) — инструкции по CI/CD

---

## ⚠️ Предупреждение

**ВНИМАНИЕ:** Торговля криптовалютами связана с высокими рисками. Используйте бота на свой страх и риск. Авторы не несут ответственности за возможные финансовые потери.

- Всегда тестируйте стратегии в Paper Trading режиме
- Начните с минимальных сумм
- Используйте стоп-лоссы
- Регулярно мониторьте работу бота

---

## 📝 Лицензия

Проект разработан для личного использования.

---

## 👤 Автор

**Chashkapluy1**

- GitHub: [@Chashkapluy1](https://github.com/Chashkapluy1)
- Проект: [Aurora-trading-bot](https://github.com/Chashkapluy1/Aurora-trading-bot)

---

## 🙏 Благодарности

- [CCXT](https://github.com/ccxt/ccxt) — библиотека для работы с криптовалютными биржами
- [DeepSeek](https://www.deepseek.com/) — AI для валидации сигналов
- [OKX](https://www.okx.com/) — криптовалютная биржа

---

<div align="center">

**Сделано с ❤️ для автоматической торговли**

⭐ Если проект полезен, поставьте звезду!

</div>

