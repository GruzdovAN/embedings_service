# Используем официальный образ PyTorch с CUDA поддержкой
FROM pytorch/pytorch:2.1.0-cuda11.8-cudnn8-devel

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    git \
    curl \
    wget \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем файлы зависимостей
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходный код приложения
COPY app/ ./app/
COPY scripts/ ./scripts/

# Создаем директорию для моделей
RUN mkdir -p /app/models

# Устанавливаем переменные окружения
ENV PYTHONPATH=/app
ENV MODEL_NAME=ai-forever/FRIDA
ENV MAX_LENGTH=512
ENV BATCH_SIZE=32
ENV DEVICE=auto
ENV POOLING_METHOD=cls
ENV HOST=0.0.0.0
ENV PORT=8000
ENV WORKERS=1

# Открываем порт
EXPOSE 8000

# Создаем пользователя для безопасности
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Команда запуска
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]