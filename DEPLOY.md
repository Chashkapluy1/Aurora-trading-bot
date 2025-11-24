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

## ЧАСТЬ 2: НАСТРОЙКА GITHUB ACTIONS (ОПЦИОНАЛЬНО, НО РЕКОМЕНДУЕТСЯ)

### 2.1 Получить Telegram Chat ID

1. Откройте Telegram
2. Найдите бота [@userinfobot](https://t.me/userinfobot)
3. Отправьте `/start`
4. Бот вернет ваш Chat ID (например: `123456789`)
5. **Запомните это число!**

### 2.2 Добавить секреты в GitHub

1. Зайдите в ваш репозиторий на GitHub
2. Перейдите: **Settings** → **Secrets and variables** → **Actions**
3. Нажмите **"New repository secret"**

#### Добавить TELEGRAM_TOKEN:
- **Name:** `TELEGRAM_TOKEN`
- **Value:** Токен вашего Telegram бота (от @BotFather)
- Нажмите **"Add secret"**

#### Добавить TELEGRAM_TO:
- **Name:** `TELEGRAM_TO`
- **Value:** Ваш Chat ID (из шага 2.1)
- Нажмите **"Add secret"**

### 2.3 Что будет происходить

**При каждом push в main/develop:**
- ✅ Автоматически проверяется код
- ✅ Запускаются тесты
- ✅ Проверяется форматирование
- 📱 При успехе - отправляется уведомление в Telegram

**При создании тега (v1.0.0, v2.0.0 и т.д.):**
- 🐳 Автоматически собирается Docker образ
- 📦 Образ публикуется в GitHub Container Registry

---


**Шаг 2: После успешного входа измените пароль**

Когда вы войдете в систему, вы увидите приглашение командной строки:
```
ubuntu@9457:~$
```

**Измените пароль для пользователя ubuntu:**
```bash
passwd
```

**Установить пароль для root (опционально, не обязательно):**
```bash
sudo passwd root
```

### 3.4 Обновление системы

```bash
# Обновить список пакетов
sudo apt update

# Обновить систему
sudo apt upgrade -y
```

**⚠️ Если во время обновления появится вопрос о конфигурационном файле:**

Если система спросит:
```
Configuration file '/etc/cloud/cloud.cfg'
==> Modified (by you or by a script) since installation.
==> Package distributor has shipped an updated version.
What would you like to do about it?
*** cloud.cfg (Y/I/N/O/D/Z) [default=N] ?
```

**Рекомендуется:** Нажмите **`N`** (или просто Enter) - оставить текущую версию.

Это безопасно и не повлияет на работу сервера.

---

## ЧАСТЬ 4: СОЗДАНИЕ ПОЛЬЗОВАТЕЛЯ DEVELOPER

### 4.1 Создание пользователя

```bash
# Создать пользователя (ВАЖНО: используйте sudo!)
sudo adduser developer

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

### 4.2 Предоставление sudo прав

```bash
# Добавить в группу sudo
usermod -aG sudo developer

# Проверить
groups developer
# Должно показать: developer : developer sudo
```

### 4.3 Проверка sudo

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

## ЧАСТЬ 5: НАСТРОЙКА SSH-КЛЮЧЕЙ

### 5.1 Генерация ключей (на вашем ЛОКАЛЬНОМ компьютере!)

**⚠️ ВАЖНО:** Ключи создаются на вашем компьютере (Windows), а не на сервере!

Откройте PowerShell на вашем локальном компьютере:

```powershell
# Генерация SSH-ключа
ssh-keygen -t ed25519 -C "your_email@example.com"

# Ответьте на вопросы:
# Enter file in which to save the key: [Нажмите Enter - будет создан в C:\Users\ВашеИмя\.ssh\id_ed25519]
# Enter passphrase: [Нажмите Enter или установите пароль]
# Enter same passphrase again: [Повторите]
```

### 5.2 Копирование ключа на сервер

**Способ 1: Через ssh-copy-id (если установлен в Windows)**

```powershell
# В PowerShell на вашем компьютере
ssh-copy-id -i $env:USERPROFILE\.ssh\id_ed25519.pub developer@83.69.248.216

# Введите пароль пользователя developer
```

**Способ 2: Вручную (если ssh-copy-id не работает)**

```powershell
# В PowerShell на вашем компьютере
# 1. Просмотреть публичный ключ
cat $env:USERPROFILE\.ssh\id_ed25519.pub

# 2. Скопировать весь вывод (от ssh-ed25519 до email)
# 3. На сервере выполнить:
```

Затем на сервере (подключившись как `developer`):

```bash
# Создать директорию .ssh (если не существует)
mkdir -p ~/.ssh
chmod 700 ~/.ssh

# Добавить публичный ключ в authorized_keys
nano ~/.ssh/authorized_keys
# Вставьте скопированный публичный ключ (Ctrl+Shift+V)
# Сохраните: Ctrl+X, затем Y, затем Enter

# Установить правильные права
chmod 600 ~/.ssh/authorized_keys
```

### 5.3 Проверка подключения

На вашем локальном компьютере в PowerShell:

```powershell
# Подключиться без пароля
ssh developer@83.69.248.216
```

Если не попросил пароль - отлично! Ключи работают.

### 5.4 Удобная конфигурация SSH (опционально)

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

## ЧАСТЬ 6: УСТАНОВКА DOCKER

### 6.1 Подключение к серверу

```powershell
ssh developer@83.69.248.216
```

### 6.2 Установка Docker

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

### 6.3 Настройка Docker для пользователя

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

### 6.4 Проверка Docker Compose

Docker Compose уже установлен как плагин! Проверьте:

```bash
# Проверить версию (новый синтаксис)
docker compose version

# Или старый синтаксис (если нужен)
docker-compose --version
```

**Примечание:** В новых версиях Docker используется команда `docker compose` (без дефиса), но старый синтаксис `docker-compose` тоже работает.

### 6.5 Включить Docker при загрузке

```bash
sudo systemctl enable docker
```

---

## ЧАСТЬ 7: УСТАНОВКА GIT

```bash
# Установить Git
sudo apt install -y git

# Настроить Git
git config --global user.name "Your Name"
git config --global user.email "your_email@example.com"
```

---

## ЧАСТЬ 8: НАСТРОЙКА ФАЙРВОЛА

```bash
# ВАЖНО: сначала разрешить SSH!
sudo ufw allow 22/tcp

# Включить файрвол
sudo ufw enable

# Проверить статус
sudo ufw status
```

---

## ЧАСТЬ 9: КЛОНИРОВАНИЕ И ЗАПУСК ПРОЕКТА

### 9.1 Клонирование репозитория

**⚠️ ВАЖНО:** GitHub не поддерживает аутентификацию по паролю. Нужен Personal Access Token.

**Способ 1: Использовать Personal Access Token (рекомендуется)**

1. **Создайте токен на GitHub:**
   - Зайдите на [github.com](https://github.com) → Settings → Developer settings → Personal access tokens → Tokens (classic)
   - Нажмите "Generate new token (classic)"
   - Выберите scope: `repo` (полный доступ к репозиториям)
   - Скопируйте токен (он показывается только один раз!)

2. **Клонируйте репозиторий:**
   ```bash
   # Создать папку для проектов
   mkdir -p ~/projects
   cd ~/projects
   
   # Клонировать (используйте токен вместо пароля)
   git clone https://github.com/Chashkapluy1/Aurora-trading-bot.git
   # Username: Chashkapluy1
   # Password: [ВСТАВЬТЕ ВАШ PERSONAL ACCESS TOKEN]
   cd Aurora-trading-bot
   ```

**Способ 2: Использовать SSH (если настроен SSH-ключ на GitHub)**

```bash
# Клонировать через SSH
git clone git@github.com:Chashkapluy1/Aurora-trading-bot.git
cd Aurora-trading-bot
```

### 9.2 Создание .env.live файла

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

### 9.3 Создание директорий

```bash
# Создать директории для логов и данных
mkdir -p logs data

# Установить права
chmod 755 logs data

# Защитить .env.live
chmod 600 .env.live
```

### 9.4 Запуск бота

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

## ЧАСТЬ 10: ПРОВЕРКА РАБОТЫ

### 10.1 Проверка контейнера

```bash
# Статус контейнера
docker-compose ps

# Должно показать: aurora-trading-bot | Up
```

### 10.2 Проверка логов

```bash
# Просмотр логов в реальном времени
docker-compose logs -f aurora-bot

# Должны увидеть сообщения о запуске бота
```

### 10.3 Проверка Telegram бота

1. Откройте Telegram
2. Найдите вашего бота
3. Отправьте `/start`
4. Бот должен ответить

---

## ЧАСТЬ 11: УПРАВЛЕНИЕ БОТОМ

### 11.1 Основные команды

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

### 11.2 Обновление кода

```bash
# На сервере, в папке проекта
cd ~/projects/aurora-trading-bot

# Получить последние изменения
git pull origin main

# Пересобрать и перезапустить
docker-compose up -d --build
```

### 11.3 Диагностика

```bash
# Статус контейнера
docker-compose ps

# Логи ошибок
docker-compose logs aurora-bot | grep -i error

# Использование ресурсов
docker stats aurora-trading-bot

# Проверка переменных окружения
docker exec aurora-trading-bot env | grep OKX
```

---

## ЧАСТЬ 12: НАСТРОЙКА АВТОЗАПУСКА (ОПЦИОНАЛЬНО)

### 12.1 Создание systemd сервиса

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

### 12.2 Активация сервиса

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

## ✅ ЧЕКЛИСТ ДЕПЛОЯ

- [ ] Проект загружен на GitHub
- [ ] GitHub Actions секреты настроены (опционально)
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

### Проблемы с SSH подключением

**Ошибка: "Permission denied (publickey, password)"**

1. **Проверьте пароль:**
   - Пароль: `ubuntu^vT)h/25` (все символы важны!)
   - Убедитесь, что Caps Lock выключен
   - Попробуйте скопировать пароль и вставить через **Правую кнопку мыши**

2. **Используйте PowerShell вместо Git Bash:**
   ```powershell
   # Откройте PowerShell (не Git Bash!)
   ssh root@83.69.248.216
   ```

3. **Альтернатива: Веб-консоль хостинга**
   - Зайдите в личный кабинет Hoster.ru
   - Найдите ваш VDS
   - Используйте кнопку **"Web-Консоль"** для подключения через браузер
   - Это обходит проблемы с SSH клиентом

4. **Проверьте, что сервер включен:**
   - В личном кабинете Hoster.ru статус должен быть **"Включен"**

5. **Если ничего не помогает:**
   - Свяжитесь с поддержкой Hoster.ru
   - Попросите сбросить пароль root или предоставить новый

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

### Проблемы с подключением к OKX

```bash
# Проверить переменные окружения
docker exec aurora-trading-bot env | grep OKX

# Проверить логи подключения
docker-compose logs aurora-bot | grep -i okx
```

---

## 📋 ПОЛЕЗНЫЕ КОМАНДЫ ДЛЯ БЫСТРОГО КОПИРОВАНИЯ

### На локальном компьютере

```powershell
# Загрузка на GitHub
cd D:\Dev\analitic_BOT
git add .
git commit -m "Update"
git push origin main

# Генерация SSH-ключа
ssh-keygen -t ed25519 -C "your_email@example.com"
ssh-copy-id -i $env:USERPROFILE\.ssh\id_ed25519.pub developer@83.69.248.216
```

### На сервере

```bash
# Подключение
ssh developer@83.69.248.216

# Обновление проекта
cd ~/projects/aurora-trading-bot
git pull origin main
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f aurora-bot

# Остановка/запуск
docker-compose stop
docker-compose start
docker-compose restart
```

---

## 📞 ДОПОЛНИТЕЛЬНАЯ ИНФОРМАЦИЯ

- **Основной README:** [README.md](README.md)
- **Техническая документация:** [BOT_PASSPORT.md](BOT_PASSPORT.md)

---

**Готово! Ваш бот должен работать на сервере! 🚀**
