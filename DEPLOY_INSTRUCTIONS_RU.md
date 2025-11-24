# 🚀 ПОЛНАЯ ИНСТРУКЦИЯ ПО ДЕПЛОЮ AURORA TRADING BOT

## 📋 Ваши данные сервера

- **IP-адрес:** 83.69.248.216
- **Логин root:** root
- **Пароль root:** ubuntu^vT)h/25
- **Порт SSH:** 22

---

## ЧАСТЬ 1: ПОДГОТОВКА ПРОЕКТА ДЛЯ GITHUB

### 1.1 Инициализация Git на вашем компьютере

Откройте PowerShell или CMD в папке проекта:

```powershell
cd D:\Dev\analitic_BOT

# Проверить статус Git
git status

# Если Git еще не инициализирован
git init

# Добавить все файлы
git add .

# Создать первый коммит
git commit -m "Initial commit: Aurora Trading Bot with Docker support"
```

### 1.2 Создание репозитория на GitHub

1. Зайдите на [github.com](https://github.com) и войдите в аккаунт
2. Нажмите **"+"** → **"New repository"**
3. Заполните:
   - **Repository name:** `aurora-trading-bot`
   - **Description:** `Aurora X-Strategy Trading Bot for OKX`
   - **Visibility:** Выберите **Private** (рекомендуется!)
   - **НЕ** ставьте галочки на README, .gitignore, license
4. Нажмите **"Create repository"**

### 1.3 Загрузка кода на GitHub

```powershell
# Добавить remote (замените YOUR_USERNAME на ваш GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/aurora-trading-bot.git

# Переименовать ветку в main
git branch -M main

# Загрузить код
git push -u origin main
```

**Если попросит авторизацию:**
- Username: ваш GitHub username
- Password: используйте **Personal Access Token** (не пароль!)
  - Создать токен: GitHub → Settings → Developer settings → Personal access tokens → Generate new token
  - Выберите scope: `repo`

---

## ЧАСТЬ 2: ПЕРВОЕ ПОДКЛЮЧЕНИЕ К СЕРВЕРУ

### 2.1 Подключение через SSH

На Windows (PowerShell или CMD):

```powershell
ssh root@83.69.248.216
```

**Введите пароль:** `ubuntu^vT)h/25`

При первом подключении появится предупреждение:
```
The authenticity of host '83.69.248.216' can't be established.
Are you sure you want to continue connecting (yes/no)?
```
Введите: **yes**

### 2.2 Обновление системы

```bash
# Обновить список пакетов
apt update

# Обновить систему
apt upgrade -y
```

---

## ЧАСТЬ 3: СОЗДАНИЕ ПОЛЬЗОВАТЕЛЯ DEVELOPER

### 3.1 Создание пользователя

```bash
# Создать пользователя
adduser developer

# Система спросит:
# New password: [ВВЕДИТЕ ПАРОЛЬ - ЗАПОМНИТЕ ЕГО!]
# Retype new password: [ПОВТОРИТЕ ПАРОЛЬ]
# Full Name []: [Нажмите Enter]
# Room Number []: [Нажмите Enter]
# Work Phone []: [Нажмите Enter]
# Home Phone []: [Нажмите Enter]
# Other []: [Нажмите Enter]
# Is the information correct? [Y/n]: [Введите y]
```

### 3.2 Предоставление sudo прав

```bash
# Добавить в группу sudo
usermod -aG sudo developer

# Проверить
groups developer
# Должно показать: developer : developer sudo
```

### 3.3 Проверка sudo

```bash
# Переключиться на developer
su - developer

# Проверить sudo
sudo whoami
# Должно показать: root

# Вернуться на root
exit
```

---

## ЧАСТЬ 4: НАСТРОЙКА SSH-КЛЮЧЕЙ

### 4.1 Генерация ключей (на вашем локальном компьютере!)

Откройте PowerShell на вашем компьютере:

```powershell
# Генерация SSH-ключа
ssh-keygen -t ed25519 -C "your_email@example.com"

# Ответьте на вопросы:
# Enter file in which to save the key: [Нажмите Enter]
# Enter passphrase: [Нажмите Enter или установите пароль]
# Enter same passphrase again: [Повторите]
```

### 4.2 Копирование ключа на сервер

```powershell
# Копировать публичный ключ на сервер
ssh-copy-id -i $env:USERPROFILE\.ssh\id_ed25519.pub developer@83.69.248.216

# Введите пароль пользователя developer
```

### 4.3 Проверка подключения

```powershell
# Подключиться без пароля
ssh developer@83.69.248.216
```

Если не попросил пароль - отлично! Ключи работают.

---

## ЧАСТЬ 5: УСТАНОВКА DOCKER

### 5.1 Подключение к серверу

```powershell
ssh developer@83.69.248.216
```

### 5.2 Установка Docker

```bash
# Установить необходимые пакеты
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common

# Добавить GPG ключ Docker
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Добавить репозиторий Docker
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установить Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io

# Проверить установку
docker --version
sudo docker run hello-world
```

### 5.3 Настройка Docker для пользователя

```bash
# Добавить пользователя в группу docker
sudo usermod -aG docker developer

# ВАЖНО: выйдите и заново войдите!
exit
```

```powershell
# На вашем компьютере - подключиться заново
ssh developer@83.69.248.216
```

```bash
# Проверить, что docker работает без sudo
docker run hello-world
```

### 5.4 Установка Docker Compose

```bash
# Загрузить последнюю версию
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# Сделать исполняемым
sudo chmod +x /usr/local/bin/docker-compose

# Проверить
docker-compose --version
```

### 5.5 Включить Docker при загрузке

```bash
sudo systemctl enable docker
```

---

## ЧАСТЬ 6: УСТАНОВКА GIT

```bash
# Установить Git
sudo apt install -y git

# Настроить Git
git config --global user.name "Your Name"
git config --global user.email "your_email@example.com"
```

---

## ЧАСТЬ 7: НАСТРОЙКА ФАЙРВОЛА

```bash
# ВАЖНО: сначала разрешить SSH!
sudo ufw allow 22/tcp

# Включить файрвол
sudo ufw enable

# Проверить статус
sudo ufw status
```

---

## ЧАСТЬ 8: КЛОНИРОВАНИЕ И ЗАПУСК ПРОЕКТА

### 8.1 Клонирование репозитория

```bash
# Создать папку для проектов
mkdir -p ~/projects
cd ~/projects

# Клонировать репозиторий (замените YOUR_USERNAME)
git clone https://github.com/YOUR_USERNAME/aurora-trading-bot.git
cd aurora-trading-bot
```

### 8.2 Создание .env.live файла

```bash
# Скопировать шаблон
cp env.example .env.live

# Отредактировать файл
nano .env.live
```

**Заполните все значения:**

```env
OKX_API_KEY=ваш_okx_api_key
OKX_SECRET_KEY=ваш_okx_secret_key
OKX_PASSPHRASE=ваша_okx_passphrase
TELEGRAM_BOT_TOKEN=ваш_telegram_bot_token
DEEPSEEK_API_KEY=ваш_deepseek_key (если используется)
MODE=live
USE_SANDBOX=false
```

**Сохранить:** `Ctrl+X`, затем `Y`, затем `Enter`

### 8.3 Создание директорий

```bash
# Создать директории для логов и данных
mkdir -p logs data

# Установить права
chmod 755 logs data
```

### 8.4 Запуск бота

```bash
# Построить Docker образ
docker-compose build

# Запустить контейнер в фоновом режиме
docker-compose up -d

# Проверить статус
docker-compose ps

# Просмотреть логи
docker-compose logs -f aurora-bot
```

---

## ЧАСТЬ 9: ПРОВЕРКА РАБОТЫ

### 9.1 Проверка контейнера

```bash
# Статус контейнера
docker-compose ps

# Должно показать: aurora-trading-bot | Up
```

### 9.2 Проверка логов

```bash
# Просмотр логов в реальном времени
docker-compose logs -f aurora-bot

# Должны увидеть сообщения о запуске бота
```

### 9.3 Проверка Telegram бота

1. Откройте Telegram
2. Найдите вашего бота
3. Отправьте `/start`
4. Бот должен ответить

---

## ЧАСТЬ 10: УПРАВЛЕНИЕ БОТОМ

### Основные команды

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

# Последние 100 строк логов
docker-compose logs --tail=100 aurora-bot
```

### Обновление кода

```bash
# На сервере, в папке проекта
cd ~/projects/aurora-trading-bot

# Получить последние изменения
git pull origin main

# Пересобрать и перезапустить
docker-compose up -d --build
```

---

## ЧАСТЬ 11: НАСТРОЙКА АВТОЗАПУСКА (ОПЦИОНАЛЬНО)

### 11.1 Создание systemd сервиса

```bash
# Создать файл сервиса
sudo nano /etc/systemd/system/aurora-bot.service
```

Добавьте следующее:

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

Сохраните: `Ctrl+X`, `Y`, `Enter`

### 11.2 Активация сервиса

```bash
# Перезагрузить systemd
sudo systemctl daemon-reload

# Включить автозапуск
sudo systemctl enable aurora-bot.service

# Запустить сервис
sudo systemctl start aurora-bot.service

# Проверить статус
sudo systemctl status aurora-bot.service
```

---

## ЧАСТЬ 12: УДОБНАЯ КОНФИГУРАЦИЯ SSH

На вашем локальном компьютере создайте файл `C:\Users\ВашеИмя\.ssh\config`:

```
Host aurora-server
    HostName 83.69.248.216
    User developer
    IdentityFile C:\Users\ВашеИмя\.ssh\id_ed25519
    Port 22
```

Теперь подключайтесь просто:
```powershell
ssh aurora-server
```

---

## ✅ ЧЕКЛИСТ ДЕПЛОЯ

- [ ] Проект загружен на GitHub
- [ ] Подключились к серверу через SSH
- [ ] Обновили систему
- [ ] Создали пользователя developer
- [ ] Настроили SSH-ключи
- [ ] Установили Docker и Docker Compose
- [ ] Добавили пользователя в группу docker
- [ ] Установили Git
- [ ] Настроили файрвол
- [ ] Клонировали репозиторий
- [ ] Создали .env.live файл
- [ ] Запустили Docker контейнер
- [ ] Проверили работу бота
- [ ] Настроили автозапуск (опционально)

---

## 🆘 УСТРАНЕНИЕ ПРОБЛЕМ

### Бот не запускается

```bash
# Проверить логи
docker-compose logs aurora-bot

# Проверить .env.live
cat .env.live

# Пересобрать
docker-compose down
docker-compose up -d --build
```

### Проблемы с правами доступа

```bash
# Установить права на .env.live
chmod 600 .env.live

# Установить права на директории
chmod 755 logs data
```

### Проблемы с Docker

```bash
# Проверить статус Docker
sudo systemctl status docker

# Перезапустить Docker
sudo systemctl restart docker

# Проверить, что пользователь в группе docker
groups developer
```

---

## 📞 ДОПОЛНИТЕЛЬНАЯ ИНФОРМАЦИЯ

- Полная инструкция: [DEPLOY.md](DEPLOY.md)
- Быстрый старт: [QUICK_START.md](QUICK_START.md)
- Основной README: [README.md](README.md)

---

**Готово! Ваш бот должен работать на сервере! 🚀**

