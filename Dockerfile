# Dockerfile для Aurora Trading Bot
FROM python:3.11-slim

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Создание рабочей директории
WORKDIR /app

# Копирование requirements.txt и установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Копирование всего кода проекта
COPY . .

# Создание директорий для логов и данных
RUN mkdir -p logs data

# Установка переменных окружения по умолчанию
ENV PYTHONUNBUFFERED=1
ENV MODE=live
ENV ENV_FILE=.env.live

# Точка входа - запуск live trading
CMD ["python3", "start_live.py"]

