from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import time
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response

from .models import (
    EmbedRequest, EmbedResponse,
    BatchEmbedRequest, BatchEmbedResponse,
    SimilarityRequest, SimilarityResponse,
    ModelInfo, HealthResponse
)
from .embedding_service import get_embedding_service, EmbeddingService

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Метрики Prometheus
REQUEST_COUNT = Counter('embedding_requests_total', 'Total embedding requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('embedding_request_duration_seconds', 'Request duration', ['method', 'endpoint'])
EMBEDDING_DIMENSION = 768  # Будет обновлено при инициализации


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    # Инициализация при запуске
    logger.info("Запуск FRIDA Embedding Service...")
    
    try:
        # Инициализируем сервис эмбеддингов
        embedding_service = get_embedding_service()
        
        # Обновляем глобальную переменную размерности
        global EMBEDDING_DIMENSION
        EMBEDDING_DIMENSION = embedding_service.embedding_dimension
        
        logger.info(f"Сервис успешно инициализирован. Размерность эмбеддинга: {EMBEDDING_DIMENSION}")
        
    except Exception as e:
        logger.error(f"Ошибка при инициализации сервиса: {e}")
        raise
    
    yield
    
    # Очистка при завершении
    logger.info("Завершение работы FRIDA Embedding Service...")


# Создание FastAPI приложения
app = FastAPI(
    title="FRIDA Embedding Service",
    description="Сервис для генерации эмбеддингов с помощью модели FRIDA от AI Forever",
    version="1.0.0",
    lifespan=lifespan
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_model=dict)
async def root():
    """Корневой эндпоинт"""
    return {
        "message": "FRIDA Embedding Service",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check(embedding_service: EmbeddingService = Depends(get_embedding_service)):
    """Проверка здоровья сервиса"""
    try:
        is_healthy = embedding_service.is_healthy()
        model_info = embedding_service.get_model_info()
        
        return HealthResponse(
            status="healthy" if is_healthy else "unhealthy",
            model_loaded=is_healthy,
            device=model_info["device"],
            gpu_available=model_info["gpu_available"]
        )
    except Exception as e:
        logger.error(f"Ошибка при проверке здоровья: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка сервиса: {str(e)}")


@app.get("/info", response_model=ModelInfo)
async def get_model_info(embedding_service: EmbeddingService = Depends(get_embedding_service)):
    """Получение информации о модели"""
    try:
        model_info = embedding_service.get_model_info()
        
        return ModelInfo(
            model_name=model_info["model_name"],
            max_length=model_info["max_length"],
            device=model_info["device"],
            embedding_dimension=model_info["embedding_dimension"],
            pooling_methods=model_info["pooling_methods"]
        )
    except Exception as e:
        logger.error(f"Ошибка при получении информации о модели: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка сервиса: {str(e)}")


@app.post("/embed", response_model=EmbedResponse)
async def embed_text(
    request: EmbedRequest,
    embedding_service: EmbeddingService = Depends(get_embedding_service)
):
    """Генерация эмбеддинга для одного текста"""
    start_time = time.time()
    
    try:
        # Генерируем эмбеддинг
        embedding = embedding_service.embed_text(
            text=request.text,
            pooling_method=request.pooling_method
        )
        
        # Обновляем метрики
        REQUEST_COUNT.labels(method="POST", endpoint="/embed").inc()
        REQUEST_DURATION.labels(method="POST", endpoint="/embed").observe(time.time() - start_time)
        
        return EmbedResponse(
            embedding=embedding,
            dimension=len(embedding),
            text=request.text,
            pooling_method=request.pooling_method
        )
        
    except Exception as e:
        logger.error(f"Ошибка при генерации эмбеддинга: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка генерации эмбеддинга: {str(e)}")


@app.post("/embed/batch", response_model=BatchEmbedResponse)
async def embed_texts_batch(
    request: BatchEmbedRequest,
    embedding_service: EmbeddingService = Depends(get_embedding_service)
):
    """Пакетная генерация эмбеддингов"""
    start_time = time.time()
    
    try:
        if not request.texts:
            raise HTTPException(status_code=400, detail="Список текстов не может быть пустым")
        
        if len(request.texts) > 100:  # Ограничение на размер батча
            raise HTTPException(status_code=400, detail="Максимальный размер батча: 100 текстов")
        
        # Генерируем эмбеддинги
        embeddings = embedding_service.embed_texts(
            texts=request.texts,
            pooling_method=request.pooling_method
        )
        
        # Обновляем метрики
        REQUEST_COUNT.labels(method="POST", endpoint="/embed/batch").inc()
        REQUEST_DURATION.labels(method="POST", endpoint="/embed/batch").observe(time.time() - start_time)
        
        return BatchEmbedResponse(
            embeddings=embeddings,
            dimension=len(embeddings[0]) if embeddings else 0,
            texts=request.texts,
            pooling_method=request.pooling_method
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка при пакетной генерации эмбеддингов: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка генерации эмбеддингов: {str(e)}")


@app.post("/similarity", response_model=SimilarityResponse)
async def compute_similarity(
    request: SimilarityRequest,
    embedding_service: EmbeddingService = Depends(get_embedding_service)
):
    """Вычисление схожести между двумя текстами"""
    start_time = time.time()
    
    try:
        # Вычисляем схожесть
        similarity = embedding_service.compute_similarity(
            text1=request.text1,
            text2=request.text2,
            pooling_method=request.pooling_method
        )
        
        # Обновляем метрики
        REQUEST_COUNT.labels(method="POST", endpoint="/similarity").inc()
        REQUEST_DURATION.labels(method="POST", endpoint="/similarity").observe(time.time() - start_time)
        
        return SimilarityResponse(
            similarity=similarity,
            text1=request.text1,
            text2=request.text2,
            pooling_method=request.pooling_method
        )
        
    except Exception as e:
        logger.error(f"Ошибка при вычислении схожести: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка вычисления схожести: {str(e)}")


@app.get("/metrics")
async def metrics():
    """Эндпоинт для метрик Prometheus"""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    workers = int(os.getenv("WORKERS", "1"))
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        workers=workers,
        reload=False
    )
