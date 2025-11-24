# ⚡ Быстрый старт - Aurora Trading Bot

## 🚀 Деплой на сервер за 5 минут

### Шаг 1: Подготовка на локальном компьютере

```bash
# 1. Инициализация Git (если еще не сделано)
cd D:\Dev\analitic_BOT
git init
git add .
git commit -m "Initial commit"

# 2. Создать репозиторий на GitHub и загрузить код
# Замените YOUR_USERNAME на ваш GitHub username
git remote add origin https://github.com/YOUR_USERNAME/aurora-trading-bot.git
git branch -M main
git push -u origin main
```

### Шаг 2: Подключение к серверу

```bash
# Подключиться к серверу
ssh root@83.69.248.216
# Пароль: ubuntu^vT)h/25
```

### Шаг 3: Настройка сервера (выполнить один раз)

```bash
# Обновить систему
apt update && apt upgrade -y

# Создать пользователя
adduser developer
# Введите пароль (запомните!)

# Добавить в sudo
usermod -aG sudo developer

# Установить Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Установить Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Добавить пользователя в группу docker
usermod -aG docker developer

# Выйти и заново войти под developer
exit
ssh developer@83.69.248.216
```

### Шаг 4: Клонирование и запуск

```bash
# Клонировать репозиторий
mkdir -p ~/projects
cd ~/projects
git clone https://github.com/YOUR_USERNAME/aurora-trading-bot.git
cd aurora-trading-bot

# Создать .env.live
cp env.example .env.live
nano .env.live
# Заполните все ключи: OKX_API_KEY, OKX_SECRET_KEY, OKX_PASSPHRASE, TELEGRAM_BOT_TOKEN

# Создать директории
mkdir -p logs data

# Запустить бота
docker-compose up -d

# Просмотреть логи
docker-compose logs -f aurora-bot
```

### Шаг 5: Проверка работы

1. Откройте Telegram
2. Найдите вашего бота
3. Отправьте `/start`
4. Проверьте статус через команды бота

---

## 📋 Управление ботом

```bash
# Остановить
docker-compose stop

# Запустить
docker-compose start

# Перезапустить
docker-compose restart

# Обновить код
git pull origin main
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f aurora-bot
```

---

## 🔧 Настройка SSH-ключей (опционально, но рекомендуется)

На вашем локальном компьютере:

```bash
# Генерация ключа
ssh-keygen -t ed25519 -C "your_email@example.com"

# Копирование на сервер
ssh-copy-id developer@83.69.248.216
```

Теперь можно подключаться без пароля!

---

## 📞 Проблемы?

1. Проверьте логи: `docker-compose logs aurora-bot`
2. Проверьте статус: `docker-compose ps`
3. Проверьте .env.live: `cat .env.live`

Полная инструкция: [DEPLOY.md](DEPLOY.md)

