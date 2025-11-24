# 🚀 Инструкция по деплою Aurora Trading Bot

## ⚠️ ВАЖНО: Перед деплоем

### 1. Проверьте имя образа в docker-compose.production.yml

В файле `docker-compose.production.yml` на строке 5 указано:
```yaml
image: pavellagerev/aurora-trading-bot:latest
```

**Убедитесь, что это имя совпадает с вашим Docker Hub username!**

Если ваш `DOCKER_USERNAME` в GitHub Secrets отличается от `pavellagerev`, измените строку 5 в `docker-compose.production.yml` на:
```yaml
image: YOUR_USERNAME/aurora-trading-bot:latest
```

### 2. Настройте GitHub Secrets

Обязательно настройте все секреты в GitHub:
- Settings → Secrets and variables → Actions

См. полный список в `DEPLOY_CHECKLIST.md`

### 3. Создайте .env.live на сервере

Перед первым деплоем создайте файл `.env.live` на сервере вручную:
```bash
ssh user@your-server
mkdir -p ~/projects/aurora-trading-bot
cd ~/projects/aurora-trading-bot
nano .env.live
# Добавьте все необходимые переменные окружения
```

## ✅ Статус готовности

Проект **ГОТОВ** к деплою, если:

- ✅ Все файлы на месте (Dockerfile, docker-compose, workflow)
- ✅ Имя образа в docker-compose совпадает с Docker Hub username
- ✅ GitHub Secrets настроены
- ✅ .env.live создан на сервере (или DOT_ENV секрет настроен)
- ✅ Сервер настроен (Docker, SSH)

## 🚀 Запуск деплоя

Просто сделайте push в main ветку:
```bash
git push origin main
```

GitHub Actions автоматически выполнит весь цикл CI/CD!

