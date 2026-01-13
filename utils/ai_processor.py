"""
Модуль для обработки диалогов с клиентами через OpenAI API.
"""
import json
import logging
import os
from typing import Dict, Optional
from openai import OpenAI
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logger = logging.getLogger(__name__)


def get_openai_client() -> OpenAI:
    """
    Создаёт и возвращает клиент OpenAI с настройками из .env.
    
    Returns:
        OpenAI: Настроенный клиент OpenAI
    """
    api_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY не найден в переменных окружения. "
            "Проверьте файл .env"
        )
    
    client = OpenAI(
        api_key=api_key,
        base_url=api_base
    )
    
    logger.info(f"OpenAI клиент инициализирован с базовым URL: {api_base}")
    return client


def process_dialog_with_ai(dialog_text: str) -> Dict[str, str]:
    """
    Обрабатывает транскрибацию диалога через OpenAI и возвращает структурированные данные.
    
    Args:
        dialog_text: Текст транскрибации диалога с клиентом
        
    Returns:
        Dict с ключами: client_name, topic, main_request, mood, next_steps, key_points
        
    Raises:
        ValueError: Если ответ от API не может быть распарсен
        Exception: При ошибках API запроса
    """
    logger.info("Начало обработки диалога через AI...")
    
    if not dialog_text or not dialog_text.strip():
        raise ValueError("Текст диалога не может быть пустым")
    
    client = get_openai_client()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    prompt = f"""Проанализируй следующий диалог с клиентом и извлеки ключевую информацию.
Верни ответ ТОЛЬКО в формате JSON без дополнительных комментариев.

Диалог:
{dialog_text}

Извлеки следующую информацию:
- client_name: имя клиента (если упоминается, иначе "Клиент")
- topic: основная тема разговора
- main_request: главный запрос или проблема клиента
- mood: эмоциональное состояние клиента (например: "спокойный", "взволнованный", "недовольный", "довольный")
- next_steps: рекомендуемые следующие шаги
- key_points: ключевые моменты разговора. Опиши подробно два пункта:
  1. Основная проблема клиента и её причина (опиши проблему детально, что именно произошло и почему)
  2. О чём договорились в итоге с клиентом (опиши подробно все соглашения, условия, решения, которые были достигнуты)
  Форматируй как два пронумерованных пункта, каждый пункт с новой строки

Формат ответа (строго JSON):
{{
    "client_name": "...",
    "topic": "...",
    "main_request": "...",
    "mood": "...",
    "next_steps": "...",
    "key_points": "- Пункт 1\\n- Пункт 2\\n- Пункт 3"
}}"""

    try:
        logger.info(f"Отправка запроса к модели {model}...")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "Ты помощник для анализа диалогов с клиентами. Всегда отвечай только валидным JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        response_text = response.choices[0].message.content
        logger.info("Получен ответ от AI")
        
        # Парсим JSON ответ
        try:
            result = json.loads(response_text)
            logger.info("JSON успешно распарсен")
            
            # Проверяем наличие всех необходимых полей
            required_fields = ["client_name", "topic", "main_request", "mood", "next_steps", "key_points"]
            for field in required_fields:
                if field not in result:
                    logger.warning(f"Поле '{field}' отсутствует в ответе, устанавливаю значение по умолчанию")
                    result[field] = "Не указано" if field != "key_points" else "Ключевые моменты не найдены"
            
            logger.info("Обработка диалога завершена успешно")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка парсинга JSON: {e}")
            logger.error(f"Ответ от API: {response_text}")
            raise ValueError(f"Не удалось распарсить JSON ответ от API: {e}")
            
    except Exception as e:
        logger.error(f"Ошибка при запросе к OpenAI API: {e}")
        raise Exception(f"Ошибка при обработке диалога через AI: {e}")
