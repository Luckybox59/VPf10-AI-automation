"""
Модуль для генерации PDF отчётов из HTML шаблонов.
"""
import os
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration

# Настройка логирования
logger = logging.getLogger(__name__)


def ensure_reports_directory() -> Path:
    """
    Создаёт папку reports, если её нет.
    
    Returns:
        Path: Путь к папке reports
    """
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)
    return reports_dir


def generate_pdf_from_template(
    template_data: Dict[str, str],
    template_name: str = "report_template.html"
) -> str:
    """
    Генерирует PDF отчёт из HTML шаблона с использованием Jinja2 и WeasyPrint.
    
    Args:
        template_data: Словарь с данными для подстановки в шаблон
        template_name: Имя HTML шаблона (по умолчанию report_template.html)
        
    Returns:
        str: Путь к созданному PDF файлу
        
    Raises:
        FileNotFoundError: Если шаблон не найден
        Exception: При ошибках генерации PDF
    """
    logger.info("Начало генерации PDF отчёта...")
    
    # Проверяем наличие шаблона
    template_path = Path("templates") / template_name
    if not template_path.exists():
        raise FileNotFoundError(
            f"Шаблон не найден: {template_path}. "
            "Убедитесь, что файл существует в папке templates/"
        )
    
    # Загружаем шаблон через Jinja2
    try:
        env = Environment(loader=FileSystemLoader("templates"))
        template = env.get_template(template_name)
        logger.info(f"Шаблон '{template_name}' успешно загружен")
    except TemplateNotFound:
        logger.error(f"Шаблон '{template_name}' не найден")
        raise FileNotFoundError(f"Шаблон '{template_name}' не найден в папке templates/")
    
    # Рендерим HTML с данными
    try:
        html_content = template.render(**template_data)
        logger.info("HTML контент успешно сгенерирован из шаблона")
    except Exception as e:
        logger.error(f"Ошибка при рендеринге шаблона: {e}")
        raise Exception(f"Ошибка при рендеринге HTML шаблона: {e}")
    
    # Создаём имя файла с временной меткой
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    client_name_safe = "".join(
        c for c in template_data.get("client_name", "client") 
        if c.isalnum() or c in (' ', '-', '_')
    ).strip()[:30]
    client_name_safe = client_name_safe.replace(" ", "_") if client_name_safe else "client"
    
    filename = f"report_{client_name_safe}_{timestamp}.pdf"
    reports_dir = ensure_reports_directory()
    pdf_path = reports_dir / filename
    
    # Генерируем PDF из HTML
    try:
        logger.info("Конвертация HTML в PDF...")
        font_config = FontConfiguration()
        HTML(string=html_content).write_pdf(
            pdf_path,
            font_config=font_config
        )
        logger.info(f"PDF успешно создан: {pdf_path}")
        return str(pdf_path)
        
    except Exception as e:
        logger.error(f"Ошибка при генерации PDF: {e}")
        raise Exception(f"Ошибка при создании PDF файла: {e}")
