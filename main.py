"""
AI Client Report Generator
Основной файл для генерации PDF отчётов по диалогам с клиентами.
"""
import logging
import sys
from pathlib import Path
from datetime import datetime
from utils.ai_processor import process_dialog_with_ai
from utils.pdf_generator import generate_pdf_from_template

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('app.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)


def read_dialog_from_file(file_path: str) -> str:
    """
    Читает транскрибацию диалога из текстового файла.
    
    Args:
        file_path: Путь к файлу с транскрибацией
        
    Returns:
        str: Содержимое файла
        
    Raises:
        FileNotFoundError: Если файл не найден
    """
    logger.info(f"Чтение файла: {file_path}")
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Файл не найден: {file_path}")
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        logger.info(f"Файл успешно прочитан ({len(content)} символов)")
        return content
    except Exception as e:
        logger.error(f"Ошибка при чтении файла: {e}")
        raise


def get_dialog_from_input() -> str:
    """
    Получает транскрибацию диалога через ввод пользователя.
    
    Returns:
        str: Введённый текст
    """
    logger.info("Ожидание ввода транскрибации от пользователя...")
    print("\n" + "="*60)
    print("Введите транскрибацию диалога с клиентом.")
    print("Для завершения ввода нажмите Enter дважды или введите 'END' на новой строке.")
    print("="*60 + "\n")
    
    lines = []
    while True:
        try:
            line = input()
            if line.strip().upper() == 'END':
                break
            lines.append(line)
            # Проверка на двойной Enter (пустая строка после непустой)
            if line == '' and lines and lines[-2] != '':
                # Продолжаем, но можно завершить
                pass
        except EOFError:
            break
    
    text = '\n'.join(lines).strip()
    if not text:
        raise ValueError("Текст диалога не может быть пустым")
    
    logger.info(f"Получен ввод от пользователя ({len(text)} символов)")
    return text


def main():
    """
    Основная функция программы.
    """
    logger.info("="*60)
    logger.info("Запуск AI Client Report Generator")
    logger.info("="*60)
    
    try:
        # Получаем транскрибацию диалога
        dialog_text = None
        
        if len(sys.argv) > 1:
            # Если передан аргумент командной строки - путь к файлу
            file_path = sys.argv[1]
            logger.info(f"Использование файла из аргументов: {file_path}")
            dialog_text = read_dialog_from_file(file_path)
        else:
            # Иначе запрашиваем ввод
            dialog_text = get_dialog_from_input()
        
        if not dialog_text:
            logger.error("Текст диалога пуст")
            print("Ошибка: Текст диалога не может быть пустым.")
            sys.exit(1)
        
        # Обрабатываем диалог через AI
        logger.info("Обработка диалога через AI...")
        print("\n⏳ Обработка диалога через AI...")
        
        try:
            ai_data = process_dialog_with_ai(dialog_text)
            logger.info("Данные от AI получены успешно")
            print("✅ Диалог успешно обработан AI")
        except Exception as e:
            logger.error(f"Ошибка при обработке через AI: {e}")
            print(f"❌ Ошибка при обработке диалога через AI: {e}")
            sys.exit(1)
        
        # Подготавливаем данные для шаблона
        template_data = {
            "client_name": ai_data.get("client_name", "Клиент"),
            "topic": ai_data.get("topic", "Не указано"),
            "main_request": ai_data.get("main_request", "Не указано"),
            "mood": ai_data.get("mood", "Не указано"),
            "next_steps": ai_data.get("next_steps", "Не указано"),
            "key_points": ai_data.get("key_points", "Ключевые моменты не найдены"),
            "date": datetime.now().strftime("%d.%m.%Y %H:%M")
        }
        
        logger.info("Данные для шаблона подготовлены")
        
        # Генерируем PDF
        logger.info("Генерация PDF отчёта...")
        print("⏳ Генерация PDF отчёта...")
        
        try:
            pdf_path = generate_pdf_from_template(template_data)
            logger.info(f"PDF отчёт успешно создан: {pdf_path}")
            print(f"\n✅ Отчёт успешно создан: {pdf_path}")
            print("="*60)
        except Exception as e:
            logger.error(f"Ошибка при генерации PDF: {e}")
            print(f"❌ Ошибка при генерации PDF: {e}")
            sys.exit(1)
        
    except KeyboardInterrupt:
        logger.info("Программа прервана пользователем")
        print("\n\nПрограмма прервана пользователем.")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
        print(f"\n❌ Критическая ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
