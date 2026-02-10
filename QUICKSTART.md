# Быстрый старт Get Embeddings Service на Ubuntu

## Предварительные требования

- Ubuntu 20.04+ (рекомендуется Ubuntu 22.04 LTS)
- NVIDIA GPU (опционально, для ускорения)
- 8+ GB RAM
- 10+ GB свободного места

## Установка зависимостей

### 1. Установка Docker

```bash
# Обновляем систему
sudo apt update && sudo apt upgrade -y

# Устанавливаем Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Добавляем пользователя в группу docker
sudo usermod -aG docker $USER
newgrp docker

# Проверяем установку
docker --version
```

### 2. Установка NVIDIA Container Toolkit (для GPU)

```bash
# Устанавливаем драйверы NVIDIA
sudo ubuntu-drivers autoinstall
sudo reboot

# После перезагрузки устанавливаем NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt update
sudo apt install -y nvidia-docker2
sudo systemctl restart docker

# Проверяем GPU поддержку
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi
```

## Запуск сервиса

### 1. Переход в директорию проекта

```bash
cd /home/art/Yandex.Disk/work/ML/get_embeddings
```

### 2. Запуск сервиса

```bash
# Делаем скрипты исполняемыми
chmod +x scripts/*.sh

# Запускаем сервис (автоматический выбор GPU/CPU)
./scripts/start.sh

# Или явно указываем режим:
# ./scripts/start.sh gpu    # С GPU
# ./scripts/start.sh cpu    # Только CPU
```

### 3. Проверка работы

```bash
# Проверяем здоровье сервиса
curl http://localhost:8000/health

# Запускаем тесты
python3 scripts/test_api.py
```

## Использование API

### Генерация эмбеддинга

```bash
curl -X POST http://localhost:8000/embed \
  -H "Content-Type: application/json" \
  -d '{
    "text": "paraphrase: В Ярославской области разрешили работу бань, но без посетителей",
    "pooling_method": "cls"
  }'
```

### Пакетная обработка

```bash
curl -X POST http://localhost:8000/embed/batch \
  -H "Content-Type: application/json" \
  -d '{
    "texts": [
      "paraphrase: В Ярославской области разрешили работу бань, но без посетителей",
      "categorize_entailment: Женщину доставили в больницу, за ее жизнь сейчас борются врачи."
    ],
    "pooling_method": "cls"
  }'
```

### Вычисление схожести

```bash
curl -X POST http://localhost:8000/similarity \
  -H "Content-Type: application/json" \
  -d '{
    "text1": "paraphrase: В Ярославской области разрешили работу бань, но без посетителей",
    "text2": "paraphrase: Ярославским баням разрешили работать без посетителей",
    "pooling_method": "cls"
  }'
```

## Остановка сервиса

```bash
# Остановка сервиса
./scripts/stop.sh

# Остановка с очисткой ресурсов
./scripts/stop.sh clean

# Просмотр статуса
./scripts/stop.sh status
```

## Полезные ссылки

- API документация: http://localhost:8000/docs
- Проверка здоровья: http://localhost:8000/health
- Информация о модели: http://localhost:8000/info
- Метрики: http://localhost:8000/metrics

## Устранение неполадок

### Сервис не запускается

```bash
# Проверяем логи
docker logs get-embeddings-service

# Проверяем статус Docker
sudo systemctl status docker

# Перезапускаем Docker
sudo systemctl restart docker
```

### Проблемы с GPU

```bash
# Проверяем GPU
nvidia-smi

# Проверяем Docker GPU поддержку
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi

# Переустанавливаем NVIDIA Container Toolkit
sudo apt remove nvidia-docker2
sudo apt install nvidia-docker2
sudo systemctl restart docker
```

### Порт занят

```bash
# Находим процесс, использующий порт 8000
sudo lsof -i :8000

# Завершаем процесс
sudo kill -9 <PID>

# Или используем другой порт
docker run -p 8001:8000 get-embeddings-service:latest
```

## Дополнительная информация

- Полная документация: [README.md](README.md)
- Исходный код: [app/](app/)
- Скрипты: [scripts/](scripts/)
- Конфигурация Docker: [docker-compose*.yml](docker-compose*.yml)
