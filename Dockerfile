# Multi-stage Dockerfile для Aurora Trading Bot
# Этап 1: Сборка зависимостей
FROM python:3.12-slim as builder

# Установка build-зависимостей (минимальный набор)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

WORKDIR /app

# Копирование и установка зависимостей
COPY requirements.prod.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --user -r requirements.prod.txt && \
    pip cache purge

# Этап 2: Финальный образ
FROM python:3.12-slim

# Копирование установленных пакетов из builder
COPY --from=builder /root/.local /root/.local

# Убедимся, что скрипты используют локальные пакеты
ENV PATH=/root/.local/bin:$PATH

WORKDIR /app

# Копирование только необходимого кода (исключаем ненужные файлы)
COPY . .
# Удаление ненужных файлов для уменьшения размера
RUN rm -rf venv __pycache__ .git .github/docs *.md DEPLOY*.md README*.md || true

# Создание директорий для логов и данных
RUN mkdir -p logs data

# Установка переменных окружения
ENV PYTHONUNBUFFERED=1
ENV MODE=live
ENV ENV_FILE=.env.live

# Точка входа
CMD ["python3", "start_live.py"]

