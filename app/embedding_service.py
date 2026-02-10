import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, T5EncoderModel
import logging
from typing import List, Tuple, Optional
import os

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Сервис для генерации эмбеддингов с помощью модели FRIDA"""
    
    def __init__(self, model_name: str = "ai-forever/FRIDA", max_length: int = 512, device: Optional[str] = None):
        """
        Инициализация сервиса эмбеддингов
        
        Args:
            model_name: Название модели
            max_length: Максимальная длина текста
            device: Устройство (cuda/cpu/auto)
        """
        self.model_name = model_name
        self.max_length = max_length
        
        # Определяем устройство
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        
        logger.info(f"Инициализация EmbeddingService с моделью {model_name} на устройстве {self.device}")
        
        # Загружаем модель и токенизатор
        self._load_model()
        
    def _load_model(self):
        """Загрузка модели и токенизатора"""
        try:
            logger.info("Загрузка токенизатора...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            
            logger.info("Загрузка модели...")
            self.model = T5EncoderModel.from_pretrained(self.model_name)
            self.model.to(self.device)
            self.model.eval()
            
            # Получаем размерность эмбеддинга
            self.embedding_dimension = self.model.config.d_model
            
            logger.info(f"Модель успешно загружена. Размерность эмбеддинга: {self.embedding_dimension}")
            
        except Exception as e:
            logger.error(f"Ошибка при загрузке модели: {e}")
            raise
    
    def pool(self, hidden_state: torch.Tensor, mask: torch.Tensor, pooling_method: str = "cls") -> torch.Tensor:
        """
        Применение пулинга к скрытым состояниям
        
        Args:
            hidden_state: Скрытые состояния модели [batch_size, seq_len, hidden_dim]
            mask: Маска внимания [batch_size, seq_len]
            pooling_method: Метод пулинга ("cls" или "mean")
            
        Returns:
            Пулленные эмбеддинги [batch_size, hidden_dim]
        """
        if pooling_method == "mean":
            # Усреднение по всем токенам с учетом маски
            s = torch.sum(hidden_state * mask.unsqueeze(-1).float(), dim=1)
            d = mask.sum(axis=1, keepdim=True).float()
            return s / d
        elif pooling_method == "cls":
            # Использование токена [CLS] (первый токен)
            return hidden_state[:, 0]
        else:
            raise ValueError(f"Неподдерживаемый метод пулинга: {pooling_method}")
    
    def embed_text(self, text: str, pooling_method: str = "cls") -> List[float]:
        """
        Генерация эмбеддинга для одного текста
        
        Args:
            text: Входной текст
            pooling_method: Метод пулинга
            
        Returns:
            Нормализованный эмбеддинг
        """
        return self.embed_texts([text], pooling_method)[0]
    
    def embed_texts(self, texts: List[str], pooling_method: str = "cls") -> List[List[float]]:
        """
        Генерация эмбеддингов для списка текстов
        
        Args:
            texts: Список входных текстов
            pooling_method: Метод пулинга
            
        Returns:
            Список нормализованных эмбеддингов
        """
        if not texts:
            return []
        
        # Токенизация
        tokenized_inputs = self.tokenizer(
            texts, 
            max_length=self.max_length, 
            padding=True, 
            truncation=True, 
            return_tensors="pt"
        )
        
        # Перенос на устройство
        tokenized_inputs = {k: v.to(self.device) for k, v in tokenized_inputs.items()}
        
        # Генерация эмбеддингов
        with torch.no_grad():
            outputs = self.model(**tokenized_inputs)
            
            # Применение пулинга
            embeddings = self.pool(
                outputs.last_hidden_state, 
                tokenized_inputs["attention_mask"],
                pooling_method=pooling_method
            )
            
            # Нормализация
            embeddings = F.normalize(embeddings, p=2, dim=1)
        
        # Конвертация в список
        return embeddings.cpu().numpy().tolist()
    
    def compute_similarity(self, text1: str, text2: str, pooling_method: str = "cls") -> float:
        """
        Вычисление схожести между двумя текстами
        
        Args:
            text1: Первый текст
            text2: Второй текст
            pooling_method: Метод пулинга
            
        Returns:
            Косинусная схожесть (0-1)
        """
        embeddings = self.embed_texts([text1, text2], pooling_method)
        
        # Вычисление косинусной схожести
        emb1 = torch.tensor(embeddings[0])
        emb2 = torch.tensor(embeddings[1])
        
        similarity = F.cosine_similarity(emb1.unsqueeze(0), emb2.unsqueeze(0), dim=1)
        return similarity.item()
    
    def get_model_info(self) -> dict:
        """
        Получение информации о модели
        
        Returns:
            Словарь с информацией о модели
        """
        return {
            "model_name": self.model_name,
            "max_length": self.max_length,
            "device": self.device,
            "embedding_dimension": self.embedding_dimension,
            "pooling_methods": ["cls", "mean"],
            "gpu_available": torch.cuda.is_available(),
            "cuda_device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0
        }
    
    def is_healthy(self) -> bool:
        """
        Проверка здоровья сервиса
        
        Returns:
            True если сервис работает корректно
        """
        try:
            # Проверяем, что модель загружена
            if not hasattr(self, 'model') or self.model is None:
                return False
            
            # Проверяем, что модель на правильном устройстве
            if next(self.model.parameters()).device.type != self.device:
                return False
            
            return True
        except Exception as e:
            logger.error(f"Ошибка при проверке здоровья сервиса: {e}")
            return False


# Глобальный экземпляр сервиса
_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service() -> EmbeddingService:
    """Получение глобального экземпляра сервиса эмбеддингов"""
    global _embedding_service
    
    if _embedding_service is None:
        model_name = os.getenv("MODEL_NAME", "ai-forever/FRIDA")
        max_length = int(os.getenv("MAX_LENGTH", "512"))
        device = os.getenv("DEVICE", "auto")
        
        _embedding_service = EmbeddingService(
            model_name=model_name,
            max_length=max_length,
            device=device
        )
    
    return _embedding_service
