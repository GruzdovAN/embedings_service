#!/bin/bash

# Скрипт для остановки FRIDA Embedding Service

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

# Остановка сервиса
stop_service() {
    log "Остановка Get Embeddings Service..."
    
    # Останавливаем все контейнеры проекта
    if docker-compose down 2>/dev/null; then
        success "Сервис остановлен (docker-compose)"
    elif docker-compose -f docker-compose.gpu.yml down 2>/dev/null; then
        success "Сервис остановлен (docker-compose.gpu.yml)"
    elif docker-compose -f docker-compose.cpu.yml down 2>/dev/null; then
        success "Сервис остановлен (docker-compose.cpu.yml)"
    else
        warning "Не удалось остановить через docker-compose"
    fi
    
    # Останавливаем контейнеры по имени
    local containers=("get-embeddings-service" "get-embeddings-service-gpu" "get-embeddings-service-cpu")
    
    for container in "${containers[@]}"; do
        if docker ps -q -f name="$container" | grep -q .; then
            log "Остановка контейнера: $container"
            docker stop "$container" 2>/dev/null || true
            docker rm "$container" 2>/dev/null || true
        fi
    done
    
    success "Все контейнеры остановлены"
}

# Очистка ресурсов
cleanup() {
    local force=${1:-false}
    
    if [ "$force" = "true" ]; then
        log "Принудительная очистка ресурсов..."
        
        # Удаляем образы
        if docker images -q get-embeddings-service:latest | grep -q .; then
            log "Удаление образа get-embeddings-service:latest"
            docker rmi get-embeddings-service:latest 2>/dev/null || true
        fi
        
        # Удаляем неиспользуемые образы
        log "Удаление неиспользуемых образов..."
        docker image prune -f 2>/dev/null || true
        
        # Удаляем неиспользуемые контейнеры
        log "Удаление неиспользуемых контейнеров..."
        docker container prune -f 2>/dev/null || true
        
        success "Очистка завершена"
    fi
}

# Показать статус
show_status() {
    log "Статус контейнеров:"
    docker ps -a --filter "name=get-embeddings-service" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    
    echo ""
    log "Использование ресурсов:"
    docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}" $(docker ps -q --filter "name=get-embeddings-service") 2>/dev/null || echo "Нет запущенных контейнеров"
}

# Основная функция
main() {
    local cleanup_flag=${1:-"false"}
    
    log "Остановка FRIDA Embedding Service"
    
    stop_service
    cleanup "$cleanup_flag"
    show_status
    
    success "FRIDA Embedding Service остановлен!"
}

# Обработка аргументов командной строки
case "${1:-}" in
    "clean"|"--clean")
        main "true"
        ;;
    "status"|"--status")
        show_status
        ;;
    "help"|"-h"|"--help")
        echo "Использование: $0 [clean|status|help]"
        echo ""
        echo "Опции:"
        echo "  clean   - Остановить и очистить все ресурсы"
        echo "  status  - Показать статус контейнеров"
        echo "  help    - Показать эту справку"
        echo ""
        echo "Примеры:"
        echo "  $0        # Остановить сервис"
        echo "  $0 clean  # Остановить и очистить"
        echo "  $0 status # Показать статус"
        ;;
    "")
        main "false"
        ;;
    *)
        error "Неизвестный аргумент: $1"
        echo "Используйте '$0 help' для справки"
        exit 1
        ;;
esac
