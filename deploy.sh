#!/bin/bash
# Скрипт для быстрого деплоя Aurora Trading Bot

set -e  # Остановить при ошибке

echo "🚀 Aurora Trading Bot - Quick Deploy Script"
echo "============================================"

# Перейти в директорию проекта
cd ~/projects/aurora-trading-bot || {
    echo "❌ Ошибка: Директория проекта не найдена!"
    exit 1
}

echo "📥 Получение последних изменений с GitHub..."
git pull origin main

echo "🔨 Пересборка Docker образа..."
docker-compose build

echo "🔄 Перезапуск контейнера..."
docker-compose down
docker-compose up -d

echo "⏳ Ожидание запуска контейнера (10 секунд)..."
sleep 10

echo "📊 Статус контейнера:"
docker-compose ps

echo "📝 Последние 50 строк логов:"
docker-compose logs --tail=50 aurora-bot

echo ""
echo "✅ Деплой завершен!"
echo "📋 Для просмотра логов в реальном времени: docker-compose logs -f aurora-bot"

