from pydantic import BaseModel, Field
from typing import List, Optional, Literal
import torch


class EmbedRequest(BaseModel):
    """Запрос на генерацию эмбеддинга"""
    text: str = Field(..., description="Текст для генерации эмбеддинга")
    pooling_method: Literal["cls", "mean"] = Field(
        default="cls", 
        description="Метод пулинга: cls (токен [CLS]) или mean (усреднение)"
    )


class EmbedResponse(BaseModel):
    """Ответ с эмбеддингом"""
    embedding: List[float] = Field(..., description="Вектор эмбеддинга")
    dimension: int = Field(..., description="Размерность эмбеддинга")
    text: str = Field(..., description="Исходный текст")
    pooling_method: str = Field(..., description="Использованный метод пулинга")


class BatchEmbedRequest(BaseModel):
    """Запрос на пакетную генерацию эмбеддингов"""
    texts: List[str] = Field(..., description="Список текстов для генерации эмбеддингов")
    pooling_method: Literal["cls", "mean"] = Field(
        default="cls", 
        description="Метод пулинга: cls (токен [CLS]) или mean (усреднение)"
    )


class BatchEmbedResponse(BaseModel):
    """Ответ с пакетом эмбеддингов"""
    embeddings: List[List[float]] = Field(..., description="Список векторов эмбеддингов")
    dimension: int = Field(..., description="Размерность эмбеддингов")
    texts: List[str] = Field(..., description="Исходные тексты")
    pooling_method: str = Field(..., description="Использованный метод пулинга")


class SimilarityRequest(BaseModel):
    """Запрос на вычисление схожести между двумя текстами"""
    text1: str = Field(..., description="Первый текст")
    text2: str = Field(..., description="Второй текст")
    pooling_method: Literal["cls", "mean"] = Field(
        default="cls", 
        description="Метод пулинга: cls (токен [CLS]) или mean (усреднение)"
    )


class SimilarityResponse(BaseModel):
    """Ответ со схожестью текстов"""
    similarity: float = Field(..., description="Косинусная схожесть между текстами (0-1)")
    text1: str = Field(..., description="Первый текст")
    text2: str = Field(..., description="Второй текст")
    pooling_method: str = Field(..., description="Использованный метод пулинга")


class ModelInfo(BaseModel):
    """Информация о модели"""
    model_name: str = Field(..., description="Название модели")
    max_length: int = Field(..., description="Максимальная длина текста")
    device: str = Field(..., description="Устройство (cuda/cpu)")
    embedding_dimension: int = Field(..., description="Размерность эмбеддинга")
    pooling_methods: List[str] = Field(..., description="Доступные методы пулинга")


class HealthResponse(BaseModel):
    """Ответ проверки здоровья сервиса"""
    status: str = Field(..., description="Статус сервиса")
    model_loaded: bool = Field(..., description="Загружена ли модель")
    device: str = Field(..., description="Устройство")
    gpu_available: bool = Field(..., description="Доступна ли GPU")
