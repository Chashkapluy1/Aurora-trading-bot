# 🚀 Полная инструкция по деплою Aurora Trading Bot

## 📋 Содержание
1. [Подготовка проекта для GitHub](#1-подготовка-проекта-для-github)
2. [Настройка сервера](#2-настройка-сервера)
3. [Деплой на сервер](#3-деплой-на-сервер)
4. [Управление ботом](#4-управление-ботом)
5. [Мониторинг и логи](#5-мониторинг-и-логи)

---

## 1. Подготовка проекта для GitHub

### 1.1 Проверка .gitignore

Убедитесь, что `.gitignore` содержит все необходимые исключения (уже создан).

### 1.2 Инициализация Git репозитория

```bash
# На вашем локальном компьютере
cd D:\Dev\analitic_BOT

# Инициализация Git (если еще не сделано)
git init

# Добавление всех файлов
git add .

# Первый коммит
git commit -m "Initial commit: Aurora Trading Bot"
```

### 1.3 Создание репозитория на GitHub

1. Зайдите на [GitHub.com](https://github.com)
2. Нажмите "New repository"
3. Название: `aurora-trading-bot` (или любое другое)
4. Описание: "Aurora X-Strategy Trading Bot for OKX"
5. Выберите **Private** (рекомендуется для торгового бота)
6. НЕ добавляйте README, .gitignore или лицензию (у нас уже есть)
7. Нажмите "Create repository"

### 1.4 Загрузка кода на GitHub

```bash
# Добавьте remote репозиторий (замените YOUR_USERNAME на ваш GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/aurora-trading-bot.git

# Переименуйте ветку в main (если нужно)
git branch -M main

# Загрузите код
git push -u origin main
```

**Введите ваш GitHub username и Personal Access Token** (если требуется).

---

## 2. Настройка сервера

### 2.1 Первое подключение к серверу

```bash
# Подключитесь к серверу
ssh root@83.69.248.216

# Введите пароль: ubuntu^vT)h/25
```

### 2.2 Обновление системы

```bash
# Обновить список пакетов
apt update

# Обновить систему
apt upgrade -y
```

### 2.3 Создание пользователя developer

```bash
# Создать пользователя
adduser developer

# Введите пароль (запомните его!)
# Остальные поля можно оставить пустыми

# Добавить в группу sudo
usermod -aG sudo developer

# Проверить
groups developer
```

### 2.4 Настройка SSH-ключей (на вашем локальном компьютере)

```bash
# Генерация SSH-ключа (если еще нет)
ssh-keygen -t ed25519 -C "your_email@example.com"

# Нажмите Enter для всех вопросов (или установите passphrase)

# Копирование ключа на сервер
ssh-copy-id -i ~/.ssh/id_ed25519.pub developer@83.69.248.216

# Введите пароль пользователя developer

# Проверка подключения
ssh developer@83.69.248.216
```

### 2.5 Установка Docker и Docker Compose

```bash
# Войти под пользователем developer
ssh developer@83.69.248.216

# Установить необходимые пакеты
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common

# Добавить GPG ключ Docker
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Добавить репозиторий Docker
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установить Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io

# Добавить пользователя в группу docker
sudo usermod -aG docker developer

# ВАЖНО: выйдите и заново войдите!
exit
ssh developer@83.69.248.216

# Проверить Docker
docker --version
docker run hello-world

# Установить Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
docker-compose --version
```

### 2.6 Установка Git

```bash
sudo apt install -y git

# Настройка Git
git config --global user.name "Your Name"
git config --global user.email "your_email@example.com"
```

### 2.7 Настройка файрвола

```bash
# Разрешить SSH (ОБЯЗАТЕЛЬНО перед включением!)
sudo ufw allow 22/tcp

# Включить файрвол
sudo ufw enable

# Проверить статус
sudo ufw status
```

---

## 3. Деплой на сервер

### 3.1 Клонирование репозитория на сервер

```bash
# Создать папку для проектов
mkdir -p ~/projects
cd ~/projects

# Клонировать репозиторий
git clone https://github.com/YOUR_USERNAME/aurora-trading-bot.git
cd aurora-trading-bot
```

### 3.2 Создание файла .env.live

```bash
# Скопировать шаблон
cp .env.example .env.live

# Отредактировать файл
nano .env.live
```

**Заполните все значения:**
- `OKX_API_KEY` - ваш API ключ OKX
- `OKX_SECRET_KEY` - ваш секретный ключ OKX
- `OKX_PASSPHRASE` - ваша парольная фраза OKX
- `TELEGRAM_BOT_TOKEN` - токен вашего Telegram бота
- `DEEPSEEK_API_KEY` - ключ DeepSeek API (если используется)

**Сохраните:** `Ctrl+X`, затем `Y`, затем `Enter`

### 3.3 Создание директорий для данных

```bash
# Создать директории для логов и данных
mkdir -p logs data

# Установить права доступа
chmod 755 logs data
```

### 3.4 Сборка и запуск Docker контейнера

```bash
# Построить образ
docker-compose build

# Запустить контейнер в фоновом режиме
docker-compose up -d

# Проверить статус
docker-compose ps

# Просмотреть логи
docker-compose logs -f aurora-bot
```

### 3.5 Проверка работы бота

```bash
# Просмотр логов в реальном времени
docker-compose logs -f aurora-bot

# Проверить, что контейнер работает
docker ps

# Войти в контейнер (для отладки)
docker exec -it aurora-trading-bot bash
```

---

## 4. Управление ботом

### 4.1 Основные команды Docker Compose

```bash
# Остановить бота
docker-compose stop

# Запустить бота
docker-compose start

# Перезапустить бота
docker-compose restart

# Остановить и удалить контейнер
docker-compose down

# Пересобрать и запустить (после изменений кода)
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f aurora-bot

# Просмотр последних 100 строк логов
docker-compose logs --tail=100 aurora-bot
```

### 4.2 Обновление кода

```bash
# На сервере, в папке проекта
cd ~/projects/aurora-trading-bot

# Получить последние изменения с GitHub
git pull origin main

# Пересобрать и перезапустить
docker-compose up -d --build
```

### 4.3 Управление через Telegram

После запуска бота, откройте Telegram и:
1. Найдите вашего бота
2. Отправьте `/start`
3. Используйте меню для управления торговлей

---

## 5. Мониторинг и логи

### 5.1 Просмотр логов

```bash
# Логи Docker контейнера
docker-compose logs -f aurora-bot

# Логи приложения (внутри контейнера)
docker exec -it aurora-trading-bot tail -f /app/logs/x_test.log

# Логи ошибок
docker exec -it aurora-trading-bot tail -f /app/error.log
```

### 5.2 Мониторинг ресурсов

```bash
# Использование ресурсов контейнера
docker stats aurora-trading-bot

# Использование диска
df -h

# Использование памяти
free -h

# Процессы
htop
# или
top
```

### 5.3 Автоматический перезапуск при сбое

Docker Compose уже настроен с `restart: unless-stopped`, поэтому контейнер будет автоматически перезапускаться при сбое.

### 5.4 Настройка автозапуска при перезагрузке сервера

```bash
# Создать systemd сервис (опционально)
sudo nano /etc/systemd/system/aurora-bot.service
```

Добавьте:

```ini
[Unit]
Description=Aurora Trading Bot
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/developer/projects/aurora-trading-bot
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
User=developer
Group=developer

[Install]
WantedBy=multi-user.target
```

Активируйте:

```bash
sudo systemctl enable aurora-bot.service
sudo systemctl start aurora-bot.service
```

---

## 6. Резервное копирование

### 6.1 Резервное копирование базы данных

```bash
# Создать резервную копию БД
docker exec aurora-trading-bot cp /app/aurora_x.db /app/data/backup_$(date +%Y%m%d_%H%M%S).db

# Или скопировать с сервера на локальный компьютер
scp developer@83.69.248.216:~/projects/aurora-trading-bot/aurora_x.db ./
```

### 6.2 Резервное копирование конфигурации

```bash
# Создать архив конфигурации
tar -czf config_backup_$(date +%Y%m%d).tar.gz config/ .env.live

# Скопировать на локальный компьютер
scp developer@83.69.248.216:~/projects/aurora-trading-bot/config_backup_*.tar.gz ./
```

---

## 7. Устранение неполадок

### 7.1 Бот не запускается

```bash
# Проверить логи
docker-compose logs aurora-bot

# Проверить статус контейнера
docker-compose ps

# Проверить .env.live файл
cat .env.live

# Пересобрать контейнер
docker-compose down
docker-compose up -d --build
```

### 7.2 Проблемы с подключением к OKX API

```bash
# Проверить логи ошибок
docker-compose logs aurora-bot | grep -i error

# Проверить переменные окружения в контейнере
docker exec aurora-trading-bot env | grep OKX
```

### 7.3 Проблемы с Telegram ботом

```bash
# Проверить токен бота
docker exec aurora-trading-bot env | grep TELEGRAM

# Проверить логи Telegram
docker-compose logs aurora-bot | grep -i telegram
```

---

## 8. Безопасность

### 8.1 Защита .env.live файла

```bash
# Установить права доступа только для владельца
chmod 600 .env.live

# Проверить права
ls -la .env.live
```

### 8.2 Регулярное обновление системы

```bash
# Обновить систему
sudo apt update && sudo apt upgrade -y

# Перезагрузить сервер (если нужно)
sudo reboot
```

---

## 9. Полезные команды

### 9.1 Быстрое подключение к серверу

На вашем локальном компьютере создайте файл `~/.ssh/config`:

```
Host aurora-server
    HostName 83.69.248.216
    User developer
    IdentityFile ~/.ssh/id_ed25519
    Port 22
```

Теперь подключайтесь просто:
```bash
ssh aurora-server
```

### 9.2 Скрипт для быстрого деплоя

Создайте файл `deploy.sh` на сервере:

```bash
#!/bin/bash
cd ~/projects/aurora-trading-bot
git pull origin main
docker-compose up -d --build
docker-compose logs --tail=50 aurora-bot
```

Сделайте исполняемым:
```bash
chmod +x deploy.sh
```

Использование:
```bash
./deploy.sh
```

---

## ✅ Чеклист деплоя

- [ ] Проект загружен на GitHub
- [ ] Сервер настроен (Docker, Git, пользователь)
- [ ] SSH-ключи настроены
- [ ] Репозиторий склонирован на сервер
- [ ] .env.live файл создан и заполнен
- [ ] Docker контейнер собран и запущен
- [ ] Бот работает (проверены логи)
- [ ] Telegram бот отвечает
- [ ] Настроен автозапуск (опционально)
- [ ] Настроено резервное копирование

---

## 📞 Поддержка

Если возникли проблемы:
1. Проверьте логи: `docker-compose logs -f aurora-bot`
2. Проверьте статус контейнера: `docker-compose ps`
3. Проверьте переменные окружения: `docker exec aurora-trading-bot env`

---

**Удачи с торговлей! 🚀📈**

