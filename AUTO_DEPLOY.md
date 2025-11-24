# 🚀 Автоматический деплой (CI/CD)

## Как это работает

После каждого пуша в ветку `main` на GitHub автоматически выполняется:

### 1. Тестирование
- ✅ Установка зависимостей
- ✅ Запуск тестов (pytest)

### 2. Сборка Docker образа
- ✅ Сборка оптимизированного образа
- ✅ Публикация в Docker Hub

### 3. Автоматический деплой на сервер

#### Шаг 1: Сохранение секретов
```bash
# .env.live сохраняется в ~/.env.live.backup
```

#### Шаг 2: Остановка старых контейнеров
```bash
docker compose down
docker rm -f (все контейнеры aurora)
```

#### Шаг 3: Удаление старых образов
```bash
docker rmi -f (все образы aurora-trading-bot)
```

#### Шаг 4: Очистка Docker
```bash
docker system prune -a --volumes -f
```

#### Шаг 5: Обновление кода
```bash
git fetch origin
git reset --hard origin/main
git clean -fd
```

#### Шаг 6: Восстановление секретов
```bash
# .env.live восстанавливается из бэкапа
```

#### Шаг 7: Загрузка нового образа
```bash
docker compose pull
```

#### Шаг 8: Запуск контейнера
```bash
docker compose up -d
```

#### Шаг 9: Проверка статуса
```bash
docker compose ps
```

## Что сохраняется

✅ **Сохраняется:**
- `.env.live` (секреты)
- `data/` (данные проекта)
- `logs/` (логи)
- `*.db` (базы данных)

❌ **Удаляется:**
- Старые Docker образы
- Старые контейнеры
- Build cache
- Неиспользуемые volumes

## Требования

### GitHub Secrets (настроены в Settings → Secrets)

1. **DOCKER_USERNAME** - ваш Docker Hub username
2. **DOCKER_PASSWORD** - ваш Docker Hub password/token
3. **HOST** - IP сервера (83.69.248.216)
4. **USER** - пользователь SSH (developer)
5. **SSH_KEY** - приватный SSH ключ
6. **SSH_PASSPHRASE** - парольная фраза SSH ключа (если есть)
7. **DOT_ENV** - содержимое .env.live (для первого деплоя)
8. **TELEGRAM_TOKEN** - токен Telegram бота
9. **TELEGRAM_TO** - ваш Telegram ID

### На сервере

- ✅ Установлен Docker и Docker Compose
- ✅ Настроен SSH доступ
- ✅ Клонирован репозиторий в `~/projects/Aurora-trading-bot`
- ✅ Настроен SSH ключ для GitHub (для git pull)

## Проверка работы

### После пуша в main:

1. **GitHub Actions:**
   - Откройте вкладку "Actions" в репозитории
   - Увидите запущенный workflow
   - Все шаги должны быть зелёными ✅

2. **Telegram уведомление:**
   - При успешном деплое придёт сообщение:
   ```
   ✅ Деплой проекта Aurora Trading Bot успешно выполнен!
   
   Инициатор: ваш_username
   Коммит: "ваше сообщение коммита"
   ```

3. **На сервере:**
   ```bash
   ssh developer@83.69.248.216
   cd ~/projects/Aurora-trading-bot
   docker compose -p aurora_project -f docker-compose.production.yml ps
   ```
   
   Должно показать:
   ```
   NAME                  STATUS
   aurora-trading-bot    Up
   ```

## Ручной запуск

Если нужно запустить деплой вручную:

1. **В GitHub:**
   - Откройте вкладку "Actions"
   - Выберите workflow "Aurora Trading Bot CI/CD"
   - Нажмите "Run workflow"
   - Выберите ветку `main`
   - Нажмите "Run workflow"

2. **На сервере (если нужно):**
   ```bash
   cd ~/projects/Aurora-trading-bot
   git pull
   docker compose -p aurora_project -f docker-compose.production.yml pull
   docker compose -p aurora_project -f docker-compose.production.yml up -d
   ```

## Логи деплоя

Просмотр логов контейнера:
```bash
docker compose -p aurora_project -f docker-compose.production.yml logs -f aurora-bot
```

Просмотр логов последнего деплоя:
```bash
# В GitHub Actions → выберите последний workflow run
```

## Устранение проблем

### Контейнер не запускается

```bash
# Проверить логи
docker compose -p aurora_project -f docker-compose.production.yml logs aurora-bot

# Проверить статус
docker compose -p aurora_project -f docker-compose.production.yml ps

# Перезапустить
docker compose -p aurora_project -f docker-compose.production.yml restart
```

### .env.live потерян

```bash
# Проверить бэкап
ls -la ~/.env.live.backup

# Восстановить вручную
cp ~/.env.live.backup ~/projects/Aurora-trading-bot/.env.live
chmod 600 ~/projects/Aurora-trading-bot/.env.live
```

### Нехватка места на диске

```bash
# Проверить использование
df -h

# Очистить Docker
docker system prune -a --volumes -f
```

## Безопасность

- ✅ `.env.live` никогда не коммитится в Git
- ✅ Секреты хранятся только в GitHub Secrets
- ✅ SSH ключи защищены парольной фразой
- ✅ Права доступа к `.env.live`: `600` (только владелец)

