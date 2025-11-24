# GitHub Actions CI/CD

## 📋 Описание

В проекте настроены два GitHub Actions workflow:

1. **CI/CD Pipeline** (`.github/workflows/ci.yml`) - проверка кода, тесты, уведомления
2. **Docker Build** (`.github/workflows/docker-build.yml`) - автоматическая сборка Docker образа

---

## 🔧 Настройка CI/CD

### 1. Настройка секретов в GitHub

1. Зайдите в ваш репозиторий на GitHub
2. Перейдите в **Settings** → **Secrets and variables** → **Actions**
3. Нажмите **"New repository secret"**
4. Добавьте следующие секреты:

#### TELEGRAM_TOKEN
- **Name:** `TELEGRAM_TOKEN`
- **Value:** Токен вашего Telegram бота (от @BotFather)

#### TELEGRAM_TO
- **Name:** `TELEGRAM_TO`
- **Value:** Ваш Telegram Chat ID (можно получить у @userinfobot)

### 2. Как получить Telegram Chat ID

1. Найдите бота [@userinfobot](https://t.me/userinfobot) в Telegram
2. Отправьте `/start`
3. Бот вернет ваш Chat ID (например: `123456789`)
4. Используйте это значение для `TELEGRAM_TO`

---

## 🚀 Что делает CI/CD Pipeline

### При каждом push в main/develop:

1. ✅ Проверяет код линтером `flake8`
2. ✅ Проверяет форматирование с `black`
3. ✅ Проверяет импорты с `isort`
4. ✅ Запускает тесты с `pytest`
5. ✅ Проверяет типы с `mypy` (опционально)
6. 📱 Отправляет уведомление в Telegram при успешной проверке

### При создании тега (v*):

1. 🐳 Автоматически собирает Docker образ
2. 📦 Публикует образ в GitHub Container Registry (ghcr.io)

---

## 📱 Пример уведомления в Telegram

```
✅ CI-проверки для проекта **Aurora Trading Bot** успешно пройдены!

📦 Репозиторий: username/aurora-trading-bot
👤 Инициатор: username
📝 Коммит: "Add Docker support"
🔗 Посмотреть коммит: https://github.com/...
🌿 Ветка: main
```

---

## 🔍 Просмотр результатов

1. Зайдите в репозиторий на GitHub
2. Перейдите во вкладку **Actions**
3. Выберите нужный workflow run
4. Просмотрите результаты каждого шага

---

## ⚙️ Настройка проверок

Вы можете настроить строгость проверок, отредактировав `.github/workflows/ci.yml`:

- Убрать `continue-on-error: true` для строгих проверок
- Изменить параметры `flake8` (max-line-length, max-complexity)
- Добавить дополнительные проверки

---

## 🐳 Docker Build

Workflow автоматически собирает Docker образ при:
- Push в ветку `main`
- Создании тега (например: `v1.0.0`)

Образ будет доступен в GitHub Container Registry:
```
ghcr.io/username/aurora-trading-bot:main
ghcr.io/username/aurora-trading-bot:v1.0.0
```

---

## 📝 Примечания

- Все проверки настроены с `continue-on-error: true` - это означает, что они не блокируют деплой при ошибках
- Для строгих проверок уберите `continue-on-error: true`
- Уведомления отправляются только при push в `main` ветку

