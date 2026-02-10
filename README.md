# Get Embeddings Service

Сервис для генерации эмбеддингов на основе модели FRIDA от AI Forever. Принимает текстовые фразы и возвращает нормализованные эмбеддинги.

## Возможности

- 🚀 Быстрая генерация эмбеддингов с помощью модели FRIDA
- 🎯 Поддержка различных типов задач (paraphrase, categorize_entailment, search_query, search_document)
- 🔧 GPU ускорение для повышения производительности
- 📦 Контейнеризация с Docker
- 🌐 REST API интерфейс
- 📊 Метрики и мониторинг

## Архитектура

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Клиент        │───▶│   FastAPI       │───▶│   FRIDA Model   │
│   (HTTP запрос) │    │   (REST API)    │    │   (GPU/CPU)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Требования к системе

### Минимальные требования
- **CPU**: 4 ядра
- **RAM**: 8 GB
- **GPU**: NVIDIA GPU с поддержкой CUDA (рекомендуется)
- **Диск**: 10 GB свободного места

### Рекомендуемые требования
- **CPU**: 8+ ядер
- **RAM**: 16+ GB
- **GPU**: NVIDIA RTX 3080/4080 или лучше
- **Диск**: 20+ GB SSD

### Программное обеспечение
- Ubuntu 20.04+ (рекомендуется Ubuntu 22.04 LTS)
- Docker 20.10+
- Docker Compose 2.0+
- NVIDIA Container Toolkit (для GPU)
- Python 3.8+ (для локальной разработки)

## Установка и настройка

### 1. Установка Docker на Ubuntu

```bash
# Обновляем пакеты
sudo apt update

# Устанавливаем зависимости
sudo apt install apt-transport-https ca-certificates curl gnupg lsb-release

# Добавляем официальный GPG ключ Docker
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Добавляем репозиторий Docker
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Устанавливаем Docker
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Добавляем пользователя в группу docker
sudo usermod -aG docker $USER

# Перезагружаемся или выполняем newgrp docker для применения изменений
newgrp docker
```

### 2. Установка NVIDIA Container Toolkit на Ubuntu (для GPU)

```bash
# Обновляем пакеты
sudo apt update

# Устанавливаем зависимости
sudo apt install -y curl gnupg2 software-properties-common

# Добавляем репозиторий NVIDIA
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

# Обновляем пакеты и устанавливаем nvidia-docker2
sudo apt update
sudo apt install -y nvidia-docker2

# Перезапускаем Docker daemon
sudo systemctl restart docker

# Проверяем установку
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi
```

### 3. Клонирование проекта

```bash
# Клонируем репозиторий
git clone <repository-url>
cd get_embeddings

# Или если проект уже существует
cd /home/art/Yandex.Disk/work/ML/get_embeddings
```

## Развертывание

### Развертывание в Kubernetes (minikube) + доступ извне

Сервис развернут в namespace `mllab` и доступен:

- Внутри кластера: `http://get-embeddings.mllab:8000`
- С хоста (NodePort): `http://<MINIKUBE_IP>:30081`
- Извне через Aezа: `http://213.176.65.227:18080`

Для доступа извне на Aezа настроен `nginx`:

- **IP allowlist**: разрешен только Contabo
  - IPv4: `38.242.154.101`
  - IPv6: `2a02:c207:2295:6810::1`
- **Bearer token** (обязателен)
- **Rate limit**: 5 r/s (burst 20)

Bearer token:

```
560de4e7b147e58fbcf439b3c79c87047b3407e7296ed95dc08a7d2222cac23d
```

Проверка здоровья (из Contabo):

```bash
curl -sS http://213.176.65.227:18080/health \
  -H "Authorization: Bearer 560de4e7b147e58fbcf439b3c79c87047b3407e7296ed95dc08a7d2222cac23d"
```

Пример запроса `/embed`:

```bash
curl -sS http://213.176.65.227:18080/embed \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer 560de4e7b147e58fbcf439b3c79c87047b3407e7296ed95dc08a7d2222cac23d" \
  -d '{"text":"hello","pooling_method":"cls"}'
```

### Быстрый старт для Ubuntu

```bash
# Переходим в директорию проекта
cd /home/art/Yandex.Disk/work/ML/get_embeddings

# Делаем скрипты исполняемыми
chmod +x scripts/*.sh

# Запускаем сервис (автоматический выбор GPU/CPU)
./scripts/start.sh

# Или запускаем с GPU
./scripts/start.sh gpu

# Или запускаем только на CPU
./scripts/start.sh cpu
```

### Альтернативный запуск через Docker Compose

```bash
# Сборка и запуск контейнера
docker-compose up --build

# Запуск в фоновом режиме
docker-compose up -d --build

# Запуск с GPU
docker-compose -f docker-compose.gpu.yml up -d --build

# Запуск только на CPU
docker-compose -f docker-compose.cpu.yml up -d --build
```

### Детальное развертывание

#### 1. Сборка образа

```bash
# Сборка образа с GPU поддержкой
docker build -t get-embeddings-service:latest .

# Проверка собранного образа
docker images | grep get-embeddings-service
```

#### 2. Запуск контейнера

##### С GPU поддержкой:
```bash
docker run -d \
  --name get-embeddings-service \
  --gpus all \
  -p 8000:8000 \
  -v $(pwd)/models:/app/models \
  get-embeddings-service:latest
```

##### Без GPU (только CPU):
```bash
docker run -d \
  --name get-embeddings-service \
  -p 8000:8000 \
  -v $(pwd)/models:/app/models \
  get-embeddings-service:latest
```

#### 3. Использование Docker Compose

```bash
# Запуск с GPU
docker-compose -f docker-compose.gpu.yml up -d

# Запуск без GPU
docker-compose -f docker-compose.cpu.yml up -d

# Просмотр логов
docker-compose logs -f

# Остановка сервисов
docker-compose down
```

## Тестирование

### Быстрое тестирование на Ubuntu

```bash
# Переходим в директорию проекта
cd /home/art/Yandex.Disk/work/ML/get_embeddings

# Запускаем все тесты
python3 scripts/test_api.py

# Запускаем конкретный тест
python3 scripts/test_api.py --test health
python3 scripts/test_api.py --test single
python3 scripts/test_api.py --test batch
python3 scripts/test_api.py --test similarity
python3 scripts/test_api.py --test performance

# Тестируем на другом URL
python3 scripts/test_api.py --url http://your-server:8000
```

### Ручное тестирование

```bash
# Проверка здоровья сервиса
curl http://localhost:8000/health

# Получение информации о модели
curl http://localhost:8000/info

# Генерация эмбеддинга
curl -X POST http://localhost:8000/embed \
  -H "Content-Type: application/json" \
  -d '{"text": "paraphrase: Тестовый текст", "pooling_method": "cls"}'
```

## Использование API

### Основные эндпоинты

#### 1. Генерация эмбеддинга

**POST** `/embed`

```bash
curl -X POST "http://localhost:8000/embed" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "paraphrase: В Ярославской области разрешили работу бань, но без посетителей",
    "pooling_method": "cls"
  }'
```

**Ответ:**
```json
{
  "embedding": [0.1, 0.2, 0.3, ...],
  "dimension": 768,
  "text": "paraphrase: В Ярославской области разрешили работу бань, но без посетителей",
  "pooling_method": "cls"
}
```

#### 2. Пакетная обработка

**POST** `/embed/batch`

```bash
curl -X POST "http://localhost:8000/embed/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "texts": [
      "paraphrase: В Ярославской области разрешили работу бань, но без посетителей",
      "categorize_entailment: Женщину доставили в больницу, за ее жизнь сейчас борются врачи."
    ],
    "pooling_method": "cls"
  }'
```

#### 3. Вычисление схожести

**POST** `/similarity`

```bash
curl -X POST "http://localhost:8000/similarity" \
  -H "Content-Type: application/json" \
  -d '{
    "text1": "paraphrase: В Ярославской области разрешили работу бань, но без посетителей",
    "text2": "paraphrase: Ярославским баням разрешили работать без посетителей",
    "pooling_method": "cls"
  }'
```

#### 4. Информация о модели

**GET** `/info`

```bash
curl "http://localhost:8000/info"
```

#### 5. Проверка здоровья

**GET** `/health`

```bash
curl "http://localhost:8000/health"
```

### Методы пулинга

- `cls` - использование токена [CLS] (по умолчанию)
- `mean` - усреднение по всем токенам

## Остановка сервиса

### Остановка через скрипт (рекомендуется)

```bash
# Переходим в директорию проекта
cd /home/art/Yandex.Disk/work/ML/get_embeddings

# Останавливаем сервис
./scripts/stop.sh

# Останавливаем и очищаем все ресурсы
./scripts/stop.sh clean

# Показать статус контейнеров
./scripts/stop.sh status
```

### Остановка через Docker Compose

```bash
# Остановка сервиса
docker-compose down

# Остановка с GPU
docker-compose -f docker-compose.gpu.yml down

# Остановка с CPU
docker-compose -f docker-compose.cpu.yml down

# Остановка с удалением образов
docker-compose down --rmi all
```

## Мониторинг и логи

### Просмотр логов

```bash
# Логи контейнера
docker logs frida-embedding-service

# Логи в реальном времени
docker logs -f frida-embedding-service

# Логи через docker-compose
docker-compose logs -f
```

### Метрики

Сервис предоставляет метрики Prometheus на эндпоинте `/metrics`:

```bash
curl "http://localhost:8000/metrics"
```

### Мониторинг ресурсов

```bash
# Использование ресурсов контейнера
docker stats frida-embedding-service

# Информация о GPU (если используется)
nvidia-smi
```

## Конфигурация

### Переменные окружения

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `MODEL_NAME` | Название модели | `ai-forever/FRIDA` |
| `MAX_LENGTH` | Максимальная длина текста | `512` |
| `BATCH_SIZE` | Размер батча | `32` |
| `DEVICE` | Устройство (cuda/cpu) | `auto` |
| `POOLING_METHOD` | Метод пулинга | `cls` |
| `HOST` | Хост для API | `0.0.0.0` |
| `PORT` | Порт для API | `8000` |
| `WORKERS` | Количество воркеров | `1` |

### Настройка через docker-compose

```yaml
environment:
  - MODEL_NAME=ai-forever/FRIDA
  - MAX_LENGTH=512
  - BATCH_SIZE=32
  - DEVICE=cuda
  - POOLING_METHOD=cls
```

## Производительность

### Бенчмарки

| Конфигурация | Время обработки (мс) | Пропускная способность (запросов/сек) |
|--------------|---------------------|--------------------------------------|
| CPU (8 ядер) | 150-200 | 5-7 |
| GPU (RTX 3080) | 20-30 | 30-50 |
| GPU (RTX 4080) | 15-25 | 40-60 |

### Оптимизация

1. **Использование GPU**: Убедитесь, что NVIDIA Container Toolkit установлен
2. **Батчинг**: Используйте `/embed/batch` для обработки нескольких текстов
3. **Кэширование**: Модель загружается один раз при старте
4. **Масштабирование**: Используйте несколько реплик для высокой нагрузки

## Устранение неполадок на Ubuntu

### Частые проблемы

#### 1. Ошибка CUDA

```
RuntimeError: CUDA out of memory
```

**Решение:**
- Уменьшите `BATCH_SIZE`
- Используйте CPU: `DEVICE=cpu`
- Освободите память GPU: `nvidia-smi` и завершите другие процессы

#### 2. Модель не загружается

```
OSError: Can't load tokenizer for 'ai-forever/FRIDA'
```

**Решение:**
- Проверьте интернет-соединение
- Убедитесь, что модель доступна в Hugging Face Hub
- Проверьте логи загрузки модели

#### 3. Порт занят

```
Error: Port 8000 is already in use
```

**Решение:**
```bash
# Найти процесс, использующий порт
sudo lsof -i :8000

# Завершить процесс
sudo kill -9 <PID>

# Или использовать другой порт
docker run -p 8001:8000 frida-embedding-service:latest
```

#### 4. Проблемы с GPU на Ubuntu

```bash
# Проверить доступность GPU
nvidia-smi

# Проверить установку драйверов NVIDIA
ubuntu-drivers devices

# Установить рекомендуемые драйверы
sudo ubuntu-drivers autoinstall

# Перезагрузить систему после установки драйверов
sudo reboot

# Проверить Docker GPU поддержку
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi

# Перезапустить Docker daemon
sudo systemctl restart docker

# Проверить статус Docker
sudo systemctl status docker
```

### Логи и отладка

```bash
# Подробные логи
docker logs frida-embedding-service --details

# Проверка состояния контейнера
docker ps -a

# Вход в контейнер для отладки
docker exec -it frida-embedding-service bash
```

## Разработка

### Локальная разработка

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск в режиме разработки
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Тестирование

```bash
# Запуск тестов
python -m pytest tests/

# Тестирование API
python scripts/test_api.py
```

## Безопасность

### Рекомендации

1. **Сетевая безопасность**: Используйте reverse proxy (nginx) для продакшена
2. **Аутентификация**: Добавьте API ключи для защиты эндпоинтов
3. **Ограничения**: Настройте rate limiting для предотвращения злоупотреблений
4. **Мониторинг**: Отслеживайте подозрительную активность

### Пример nginx конфигурации

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        
        # Rate limiting
        limit_req zone=api burst=10 nodelay;
    }
}
```

## Лицензия

Проект использует модель FRIDA от AI Forever. Пожалуйста, ознакомьтесь с лицензионными условиями модели перед использованием в продакшене.

## Поддержка

При возникновении проблем:

1. Проверьте раздел "Устранение неполадок"
2. Изучите логи сервиса
3. Создайте issue в репозитории с подробным описанием проблемы
4. Приложите логи и конфигурацию системы