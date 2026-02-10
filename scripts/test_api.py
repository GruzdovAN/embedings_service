#!/usr/bin/env python3
"""
Скрипт для тестирования API Get Embeddings Service
"""

import requests
import json
import time
import sys
from typing import Dict, List, Any


class EmbeddingServiceTester:
    """Класс для тестирования API сервиса эмбеддингов"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def test_health(self) -> bool:
        """Тест проверки здоровья сервиса"""
        print("🔍 Проверка здоровья сервиса...")
        try:
            response = self.session.get(f"{self.base_url}/health")
            if response.status_code == 200:
                health_data = response.json()
                print(f"✅ Сервис здоров: {health_data['status']}")
                print(f"   Модель загружена: {health_data['model_loaded']}")
                print(f"   Устройство: {health_data['device']}")
                print(f"   GPU доступна: {health_data['gpu_available']}")
                return True
            else:
                print(f"❌ Ошибка здоровья сервиса: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Ошибка подключения: {e}")
            return False
    
    def test_model_info(self) -> bool:
        """Тест получения информации о модели"""
        print("\n📊 Получение информации о модели...")
        try:
            response = self.session.get(f"{self.base_url}/info")
            if response.status_code == 200:
                info_data = response.json()
                print(f"✅ Информация о модели:")
                print(f"   Название: {info_data['model_name']}")
                print(f"   Максимальная длина: {info_data['max_length']}")
                print(f"   Устройство: {info_data['device']}")
                print(f"   Размерность эмбеддинга: {info_data['embedding_dimension']}")
                print(f"   Методы пулинга: {', '.join(info_data['pooling_methods'])}")
                return True
            else:
                print(f"❌ Ошибка получения информации: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False
    
    def test_single_embedding(self) -> bool:
        """Тест генерации одного эмбеддинга"""
        print("\n🎯 Тест генерации одного эмбеддинга...")
        
        test_cases = [
            {
                "text": "paraphrase: В Ярославской области разрешили работу бань, но без посетителей",
                "pooling_method": "cls"
            },
            {
                "text": "categorize_entailment: Женщину доставили в больницу, за ее жизнь сейчас борются врачи.",
                "pooling_method": "mean"
            }
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"   Тест {i}: {test_case['pooling_method']} пулинг")
            try:
                start_time = time.time()
                response = self.session.post(
                    f"{self.base_url}/embed",
                    json=test_case,
                    headers={"Content-Type": "application/json"}
                )
                end_time = time.time()
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"   ✅ Успешно за {end_time - start_time:.3f}с")
                    print(f"      Размерность: {data['dimension']}")
                    print(f"      Первые 5 значений: {data['embedding'][:5]}")
                else:
                    print(f"   ❌ Ошибка: {response.status_code}")
                    print(f"      Ответ: {response.text}")
                    return False
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
                return False
        
        return True
    
    def test_batch_embedding(self) -> bool:
        """Тест пакетной генерации эмбеддингов"""
        print("\n📦 Тест пакетной генерации эмбеддингов...")
        
        test_texts = [
            "paraphrase: В Ярославской области разрешили работу бань, но без посетителей",
            "categorize_entailment: Женщину доставили в больницу, за ее жизнь сейчас борются врачи.",
            "search_query: Сколько программистов нужно, чтобы вкрутить лампочку?",
            "paraphrase: Ярославским баням разрешили работать без посетителей",
            "categorize_entailment: Женщину спасают врачи."
        ]
        
        try:
            start_time = time.time()
            response = self.session.post(
                f"{self.base_url}/embed/batch",
                json={
                    "texts": test_texts,
                    "pooling_method": "cls"
                },
                headers={"Content-Type": "application/json"}
            )
            end_time = time.time()
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Успешно обработано {len(data['embeddings'])} текстов за {end_time - start_time:.3f}с")
                print(f"   Размерность: {data['dimension']}")
                print(f"   Среднее время на текст: {(end_time - start_time) / len(test_texts):.3f}с")
                return True
            else:
                print(f"❌ Ошибка: {response.status_code}")
                print(f"   Ответ: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False
    
    def test_similarity(self) -> bool:
        """Тест вычисления схожести"""
        print("\n🔗 Тест вычисления схожести...")
        
        test_pairs = [
            {
                "text1": "paraphrase: В Ярославской области разрешили работу бань, но без посетителей",
                "text2": "paraphrase: Ярославским баням разрешили работать без посетителей",
                "expected_high": True
            },
            {
                "text1": "categorize_entailment: Женщину доставили в больницу, за ее жизнь сейчас борются врачи.",
                "text2": "categorize_entailment: Женщину спасают врачи.",
                "expected_high": True
            },
            {
                "text1": "search_query: Сколько программистов нужно, чтобы вкрутить лампочку?",
                "text2": "search_document: Чтобы вкрутить лампочку, требуется три программиста: один напишет программу извлечения лампочки, другой — вкручивания лампочки, а третий проведет тестирование.",
                "expected_high": True
            }
        ]
        
        for i, test_pair in enumerate(test_pairs, 1):
            print(f"   Тест {i}:")
            try:
                start_time = time.time()
                response = self.session.post(
                    f"{self.base_url}/similarity",
                    json={
                        "text1": test_pair["text1"],
                        "text2": test_pair["text2"],
                        "pooling_method": "cls"
                    },
                    headers={"Content-Type": "application/json"}
                )
                end_time = time.time()
                
                if response.status_code == 200:
                    data = response.json()
                    similarity = data["similarity"]
                    print(f"   ✅ Схожесть: {similarity:.4f} (за {end_time - start_time:.3f}с)")
                    
                    if test_pair["expected_high"] and similarity > 0.7:
                        print(f"   ✅ Высокая схожесть как ожидалось")
                    elif not test_pair["expected_high"] and similarity < 0.5:
                        print(f"   ✅ Низкая схожесть как ожидалось")
                    else:
                        print(f"   ⚠️  Неожиданный уровень схожести")
                else:
                    print(f"   ❌ Ошибка: {response.status_code}")
                    return False
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
                return False
        
        return True
    
    def test_performance(self) -> bool:
        """Тест производительности"""
        print("\n⚡ Тест производительности...")
        
        # Тест с разными размерами батчей
        batch_sizes = [1, 5, 10, 20]
        
        for batch_size in batch_sizes:
            test_texts = [
                f"paraphrase: Тестовый текст номер {i} для проверки производительности"
                for i in range(batch_size)
            ]
            
            try:
                start_time = time.time()
                response = self.session.post(
                    f"{self.base_url}/embed/batch",
                    json={
                        "texts": test_texts,
                        "pooling_method": "cls"
                    },
                    headers={"Content-Type": "application/json"}
                )
                end_time = time.time()
                
                if response.status_code == 200:
                    total_time = end_time - start_time
                    avg_time = total_time / batch_size
                    throughput = batch_size / total_time
                    
                    print(f"   Батч {batch_size:2d}: {total_time:.3f}с общее, {avg_time:.3f}с/текст, {throughput:.1f} текстов/сек")
                else:
                    print(f"   ❌ Ошибка для батча {batch_size}: {response.status_code}")
                    return False
            except Exception as e:
                print(f"   ❌ Ошибка для батча {batch_size}: {e}")
                return False
        
        return True
    
    def run_all_tests(self) -> bool:
        """Запуск всех тестов"""
        print("🚀 Запуск тестов Get Embeddings Service")
        print("=" * 50)
        
        tests = [
            ("Проверка здоровья", self.test_health),
            ("Информация о модели", self.test_model_info),
            ("Одиночный эмбеддинг", self.test_single_embedding),
            ("Пакетные эмбеддинги", self.test_batch_embedding),
            ("Вычисление схожести", self.test_similarity),
            ("Производительность", self.test_performance)
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            try:
                if test_func():
                    passed += 1
                else:
                    print(f"\n❌ Тест '{test_name}' провален!")
                    return False
            except Exception as e:
                print(f"\n❌ Ошибка в тесте '{test_name}': {e}")
                return False
        
        print("\n" + "=" * 50)
        print(f"🎉 Все тесты пройдены! ({passed}/{total})")
        return True


def main():
    """Основная функция"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Тестирование Get Embeddings Service API")
    parser.add_argument("--url", default="http://localhost:8000", help="URL сервиса")
    parser.add_argument("--test", choices=["health", "info", "single", "batch", "similarity", "performance", "all"], 
                       default="all", help="Какой тест запустить")
    
    args = parser.parse_args()
    
    tester = EmbeddingServiceTester(args.url)
    
    if args.test == "all":
        success = tester.run_all_tests()
    else:
        test_map = {
            "health": tester.test_health,
            "info": tester.test_model_info,
            "single": tester.test_single_embedding,
            "batch": tester.test_batch_embedding,
            "similarity": tester.test_similarity,
            "performance": tester.test_performance
        }
        
        success = test_map[args.test]()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

