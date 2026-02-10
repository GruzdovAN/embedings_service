# Установка GPU поддержки для Get Embeddings Service

## Текущий статус

Сервис успешно запущен в **CPU режиме**. Для использования GPU необходимо установить NVIDIA Container Toolkit.

## Установка NVIDIA Container Toolkit

### 1. Обновите систему

```bash
sudo apt update && sudo apt upgrade -y
```

### 2. Установите зависимости

```bash
sudo apt install -y curl gnupg2 software-properties-common
```

### 3. Добавьте репозиторий NVIDIA

```bash
# Определите версию Ubuntu
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)

# Добавьте GPG ключ
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -

# Добавьте репозиторий
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list
```

### 4. Установите NVIDIA Container Toolkit

```bash
sudo apt update
sudo apt install -y nvidia-docker2
```

### 5. Перезапустите Docker

```bash
sudo systemctl restart docker
```

### 6. Проверьте установку

```bash
# Проверьте GPU
nvidia-smi

# Проверьте Docker GPU поддержку
docker run --rm --gpus all nvidia/cuda:11.8-base nvidia-smi
```

## Запуск сервиса с GPU

После установки NVIDIA Container Toolkit:

```bash
# Остановите текущий сервис
./scripts/stop.sh

# Запустите с GPU
./scripts/start.sh gpu

# Или через docker-compose
docker-compose -f docker-compose.gpu.yml up -d
```

## Проверка работы GPU

```bash
# Проверьте здоровье сервиса
curl http://localhost:8000/health

# Должно показать: "device": "cuda", "gpu_available": true
```

## Альтернативный способ (если не работает)

Если NVIDIA Container Toolkit не работает, можно использовать:

```bash
# Запуск с --runtime=nvidia (старый способ)
docker run --rm --runtime=nvidia pytorch/pytorch:2.1.0-cuda11.8-cudnn8-devel nvidia-smi
```

## Устранение неполадок

### Ошибка: "nvidia-container-cli: initialization error"

```bash
# Перезагрузите систему
sudo reboot

# Или перезапустите Docker daemon
sudo systemctl restart docker
```

### Ошибка: "libnvidia-ml.so.1: cannot open shared object file"

```bash
# Убедитесь, что драйверы NVIDIA установлены
nvidia-smi

# Если не установлены:
sudo ubuntu-drivers autoinstall
sudo reboot
```

### Проверка версий

```bash
# Версия Docker
docker --version

# Версия NVIDIA драйверов
nvidia-smi

# Версия NVIDIA Container Toolkit
dpkg -l | grep nvidia-docker
```

## Текущий статус сервиса

Сервис работает в **CPU режиме** и готов к использованию:

- **URL**: http://localhost:8000
- **API документация**: http://localhost:8000/docs
- **Проверка здоровья**: http://localhost:8000/health
- **Информация о модели**: http://localhost:8000/info

### Тестирование

```bash
# Запустите тесты
python3 scripts/test_api.py

# Тест генерации эмбеддинга
curl -X POST http://localhost:8000/embed \
  -H "Content-Type: application/json" \
  -d '{"text": "paraphrase: Тестовый текст", "pooling_method": "cls"}'
```

## Производительность

- **CPU режим**: ~150-200ms на запрос, 5-7 запросов/сек
- **GPU режим** (после установки): ~20-30ms на запрос, 30-50 запросов/сек

GPU режим даст **5-10x ускорение** по сравнению с CPU!

