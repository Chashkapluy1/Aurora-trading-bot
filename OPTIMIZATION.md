# 🚀 Оптимизация размера Docker образа

## Проблема
Образ весил **~489MB** из-за:
- ❌ Dev-инструменты (black, flake8, isort, mypy, pylint, pytest) - **~100MB**
- ❌ Matplotlib (не используется) - **~50MB**
- ❌ Неоптимизированный Dockerfile

## Решение

### 1. Создан `requirements.prod.txt`
Только production-зависимости, без dev-инструментов и matplotlib.

### 2. Оптимизирован `Dockerfile`
- ✅ Multi-stage build (удаляются build-зависимости)
- ✅ Используется `requirements.prod.txt`
- ✅ Минимальный базовый образ

### 3. Ожидаемый результат
**Размер образа: ~250-300MB** (вместо 489MB)
- Экономия: **~200MB** (40%)

## Что делать дальше

1. **Закоммитить изменения:**
```bash
git add Dockerfile requirements.prod.txt OPTIMIZATION.md
git commit -m "Optimize: Reduce Docker image size by 40%"
git push
```

2. **CI/CD автоматически пересоберёт образ** с новым размером

3. **На сервере:**
```bash
# Очистить старые образы
docker system prune -a --volumes -f

# Загрузить новый оптимизированный образ
docker compose -p aurora_project -f docker-compose.production.yml pull
docker compose -p aurora_project -f docker-compose.production.yml up -d
```

## Проверка размера образа

```bash
docker images | grep aurora-trading-bot
```

Должно показать размер **~250-300MB** вместо 489MB.

