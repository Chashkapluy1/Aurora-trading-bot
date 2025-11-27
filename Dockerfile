# ============================
#   STAGE 1 — BUILDER
# ============================

FROM python:3.12-slim AS builder

WORKDIR /app

# Чтобы Python не создавал .pyc и буферизацию
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Установка системных зависимостей
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc curl && \
    rm -rf /var/lib/apt/lists/*

# Копируем только requirements
COPY requirements.txt .

# Обновляем pip
RUN pip install --upgrade pip setuptools wheel

# Ставим зависимости в /install (изолированная директория)
RUN pip install --prefix=/install -r requirements.txt


# ============================
#   STAGE 2 — FINAL IMAGE
# ============================

FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Копируем зависимости из builder
COPY --from=builder /install /usr/local

# Копируем ВСЁ приложение
COPY . .

# Переменная окружения для AURORA
ENV ENV_FILE=.env.live
ENV MODE=live

# Команда запуска — твой боевой движок
CMD ["python3", "start_live.py"]
