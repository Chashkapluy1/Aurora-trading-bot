# 📋 Команды для быстрого копирования

## 🔧 НА ВАШЕМ ЛОКАЛЬНОМ КОМПЬЮТЕРЕ

### Загрузка на GitHub

```powershell
cd D:\Dev\analitic_BOT
git init
git add .
git commit -m "Initial commit: Aurora Trading Bot"
git remote add origin https://github.com/YOUR_USERNAME/aurora-trading-bot.git
git branch -M main
git push -u origin main
```

### Генерация SSH-ключа

```powershell
ssh-keygen -t ed25519 -C "your_email@example.com"
ssh-copy-id -i $env:USERPROFILE\.ssh\id_ed25519.pub developer@83.69.248.216
```

---

## 🖥️ НА СЕРВЕРЕ (под root)

### Первое подключение

```bash
ssh root@83.69.248.216
# Пароль: ubuntu^vT)h/25
```

### Обновление системы

```bash
apt update && apt upgrade -y
```

### Создание пользователя

```bash
adduser developer
usermod -aG sudo developer
```

---

## 🖥️ НА СЕРВЕРЕ (под developer)

### Установка Docker

```bash
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io
sudo usermod -aG docker developer
exit
# Заново войти: ssh developer@83.69.248.216
docker run hello-world
```

### Установка Docker Compose

```bash
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
docker-compose --version
```

### Установка Git

```bash
sudo apt install -y git
git config --global user.name "Your Name"
git config --global user.email "your_email@example.com"
```

### Настройка файрвола

```bash
sudo ufw allow 22/tcp
sudo ufw enable
sudo ufw status
```

---

## 🚀 ДЕПЛОЙ ПРОЕКТА

### Клонирование и настройка

```bash
mkdir -p ~/projects
cd ~/projects
git clone https://github.com/YOUR_USERNAME/aurora-trading-bot.git
cd aurora-trading-bot
cp env.example .env.live
nano .env.live
mkdir -p logs data
chmod 755 logs data
```

### Запуск бота

```bash
docker-compose build
docker-compose up -d
docker-compose ps
docker-compose logs -f aurora-bot
```

---

## 📊 УПРАВЛЕНИЕ БОТОМ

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

# Логи
docker-compose logs -f aurora-bot
docker-compose logs --tail=100 aurora-bot
```

---

## 🔍 ДИАГНОСТИКА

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

## 🔐 БЕЗОПАСНОСТЬ

```bash
# Защита .env.live
chmod 600 .env.live

# Проверка прав
ls -la .env.live
```

---

## 📦 РЕЗЕРВНОЕ КОПИРОВАНИЕ

```bash
# Резервная копия БД
docker exec aurora-trading-bot cp /app/aurora_x.db /app/data/backup_$(date +%Y%m%d_%H%M%S).db

# Копирование на локальный компьютер
scp developer@83.69.248.216:~/projects/aurora-trading-bot/aurora_x.db ./
```

