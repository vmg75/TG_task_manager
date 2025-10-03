"""
Модуль для логирования работы бота.
"""
import logging
import os
from datetime import datetime
from typing import Optional


def setup_logger(
    name: str = "tg_task_bot",
    log_file: Optional[str] = None,
    level: int = logging.INFO
) -> logging.Logger:
    """
    Настройка логгера для бота.
    
    Args:
        name: Имя логгера
        log_file: Путь к файлу для сохранения логов
        level: Уровень логирования
        
    Returns:
        Настроенный логгер
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Если логгер уже настроен, возвращаем его
    if logger.handlers:
        return logger
    
    # Форматировщик для логов
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Консольный обработчик
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # Файловый обработчик (если указан файл)
    if log_file:
        # Создание директории для логов если её нет
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def log_user_action(user_id: int, username: str, action: str, details: str = "") -> None:
    """
    Логирование действий пользователя.
    
    Args:
        user_id: ID пользователя Telegram
        username: Имя пользователя
        action: Действие пользователя
        details: Дополнительные детали
    """
    logger = setup_logger()
    logger.info(f"User {user_id} ({username}): {action} {details}".strip())


def log_bot_error(error: Exception, context: str = "") -> None:
    """
    Логирование ошибок бота.
    
    Args:
        error: Исключение
        context: Контекст возникновения ошибки
    """
    logger = setup_logger()
    logger.error(f"Bot error in {context}: {type(error).__name__}: {error}")


# Глобальный логгер для бота
bot_logger = setup_logger(
    log_file="logs/bot.log",
    level=logging.INFO
)
