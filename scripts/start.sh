#!/bin/bash

# Скрипт для запуска FRIDA Embedding Service

set -e

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Функция для вывода сообщений
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" >&2
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Проверка наличия Docker
check_docker() {
    if ! command -v docker &> /dev/null; then
        error "Docker не установлен. Пожалуйста, установите Docker."
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        error "Docker daemon не запущен. Пожалуйста, запустите Docker."
        exit 1
    fi
    
    success "Docker доступен"
}

# Проверка наличия NVIDIA runtime
check_nvidia() {
    if docker run --rm --runtime=nvidia pytorch/pytorch:2.1.0-cuda11.8-cudnn8-devel python -c "import torch; exit(0 if torch.cuda.is_available() else 1)" &> /dev/null; then
        success "NVIDIA runtime доступен"
        return 0
    else
        warning "NVIDIA runtime недоступен. Будет использован CPU режим."
        return 1
    fi
}

# Создание необходимых директорий
create_directories() {
    log "Создание необходимых директорий..."
    mkdir -p models logs
    success "Директории созданы"
}

# Сборка образа
build_image() {
    log "Сборка Docker образа..."
    docker build -t get-embeddings-service:latest .
    success "Образ собран"
}

# Запуск сервиса
start_service() {
    local mode=$1
    
    case $mode in
        "gpu")
            log "Запуск сервиса с GPU поддержкой..."
            docker-compose -f docker-compose.gpu.yml up -d
            ;;
        "cpu")
            log "Запуск сервиса в CPU режиме..."
            docker-compose -f docker-compose.cpu.yml up -d
            ;;
        "auto")
            log "Запуск сервиса в автоматическом режиме (GPU по умолчанию)..."
            docker-compose up -d
            ;;
        *)
            error "Неизвестный режим: $mode"
            exit 1
            ;;
    esac
    
    success "Сервис запущен"
}

# Проверка статуса сервиса
check_status() {
    log "Проверка статуса сервиса..."
    
    # Ждем запуска сервиса
    local max_attempts=30
    local attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if curl -s http://localhost:8000/health > /dev/null; then
            success "Сервис доступен"
            return 0
        fi
        
        attempt=$((attempt + 1))
        log "Попытка $attempt/$max_attempts - ожидание запуска сервиса..."
        sleep 2
    done
    
    error "Сервис не запустился в течение 60 секунд"
    return 1
}

# Показать информацию о сервисе
show_info() {
    log "Информация о сервисе:"
    echo "  - API документация: http://localhost:8000/docs"
    echo "  - Проверка здоровья: http://localhost:8000/health"
    echo "  - Информация о модели: http://localhost:8000/info"
    echo "  - Метрики: http://localhost:8000/metrics"
    echo ""
    echo "Примеры использования:"
    echo "  curl -X POST http://localhost:8000/embed \\"
    echo "    -H 'Content-Type: application/json' \\"
    echo "    -d '{\"text\": \"paraphrase: Тестовый текст\", \"pooling_method\": \"cls\"}'"
}

# Основная функция
main() {
    local mode=${1:-"auto"}
    
    log "Запуск Get Embeddings Service в режиме: $mode"
    
    # Проверки
    check_docker
    create_directories
    
    # Проверка GPU (для gpu и auto режимов)
    if [ "$mode" = "gpu" ] || [ "$mode" = "auto" ]; then
        if check_nvidia; then
            log "GPU доступен, будет использован GPU режим"
        else
            if [ "$mode" = "gpu" ]; then
                error "GPU режим недоступен. Используйте CPU режим."
                exit 1
            else
                warning "GPU недоступен, будет использован CPU режим"
            fi
        fi
    fi
    
    # Сборка и запуск
    build_image
    start_service $mode
    
    # Проверка статуса
    if check_status; then
        show_info
        success "Get Embeddings Service успешно запущен!"
    else
        error "Не удалось запустить сервис"
        exit 1
    fi
}

# Обработка аргументов командной строки
case "${1:-}" in
    "gpu")
        main "gpu"
        ;;
    "cpu")
        main "cpu"
        ;;
    "auto"|"")
        main "auto"
        ;;
    "help"|"-h"|"--help")
        echo "Использование: $0 [gpu|cpu|auto]"
        echo ""
        echo "Режимы:"
        echo "  gpu   - Запуск с GPU поддержкой"
        echo "  cpu   - Запуск только на CPU"
        echo "  auto  - Автоматический выбор (по умолчанию)"
        echo ""
        echo "Примеры:"
        echo "  $0        # Автоматический режим"
        echo "  $0 gpu    # GPU режим"
        echo "  $0 cpu    # CPU режим"
        ;;
    *)
        error "Неизвестный аргумент: $1"
        echo "Используйте '$0 help' для справки"
        exit 1
        ;;
esac
