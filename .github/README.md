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
- **Value:** `8333099593:AAFCIuI5yTg6fji92xPPfwz7pszv45LNNdc`

#### TELEGRAM_TO
- **Name:** `TELEGRAM_TO`
- **Value:** `695978460`

#### DOCKER_USERNAME
- **Name:** `DOCKER_USERNAME`
- **Value:** `pavellagerev`

#### DOCKER_PASSWORD
- **Name:** `DOCKER_PASSWORD`
- **Value:** `89064552542Zx` (или Access Token для большей безопасности)

#### HOST
- **Name:** `HOST`
- **Value:** `83.69.248.216`

#### USER
- **Name:** `USER`
- **Value:** `developer`

#### SSH_KEY
- **Name:** `SSH_KEY`
- **Value:** Приватный SSH ключ для подключения к серверу (содержимое файла `~/.ssh/id_ed25519`)

#### SSH_PASSPHRASE
- **Name:** `SSH_PASSPHRASE`
- **Value:** Парольная фраза для SSH ключа (если используется, иначе оставьте пустым)

#### DOT_ENV
- **Name:** `DOT_ENV`
- **Value:** Содержимое файла `.env.live` (все переменные окружения в одну строку или многострочный формат)

### 2. Как получить Telegram Chat ID

1. Найдите бота [@userinfobot](https://t.me/userinfobot) в Telegram
2. Отправьте `/start`
3. Бот вернет ваш Chat ID (например: `123456789`)
4. Используйте это значение для `TELEGRAM_TO`

---

## 🚀 Что делает CI/CD Pipeline

### При каждом push в main:

1. ✅ Запускает тесты (`pytest`)
2. 🐳 Собирает Docker образ
3. 📦 Публикует образ в Docker Hub
4. 🚀 Деплоит на сервер
5. 📱 Отправляет уведомление в Telegram при успешном деплое

### Workflow состоит из 4 jobs:

1. **tests** - запускает тесты Python
2. **build_and_push_to_docker_hub** - собирает и публикует Docker образ
3. **deploy** - деплоит на сервер через SSH
4. **send_message** - отправляет уведомление в Telegram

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

## 🐳 Docker Build и Deploy

Workflow автоматически:
- Собирает Docker образ при push в ветку `main`
- Публикует образ в Docker Hub: `pavellagerev/aurora-trading-bot:latest`
- Деплоит на сервер используя `docker-compose.production.yml`

### На сервере должен быть:
- Установлен Docker и Docker Compose
- Настроен SSH доступ
- Клонирован репозиторий в `~/projects/Aurora-trading-bot`
- Создан файл `.env.live` (или он будет создан автоматически из секрета `DOT_ENV`)

---

## 📝 Примечания

- Все проверки настроены с `continue-on-error: true` - это означает, что они не блокируют деплой при ошибках
- Для строгих проверок уберите `continue-on-error: true`
- Уведомления отправляются только при push в `main` ветку

