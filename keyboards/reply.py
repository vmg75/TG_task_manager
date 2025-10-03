"""
Модуль для создания reply-клавиатур.
"""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """
    Создание главной клавиатуры с основными командами.
    
    Returns:
        Reply-клавиатура с основными командами
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Список задач")],
            [KeyboardButton(text="📁 Экспорт CSV")],
            [KeyboardButton(text="ℹ️ Помощь")]
        ],
        resize_keyboard=True,
        one_time_keyboard=False
    )
    
    return keyboard


def get_task_management_keyboard() -> ReplyKeyboardMarkup:
    """
    Создание клавиатуры для управления задачами.
    
    Returns:
        Reply-клавиатура для управления задачами
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Список задач")],
            [KeyboardButton(text="➕ Добавить задачу")],
            [KeyboardButton(text="📁 Экспорт CSV")],
            [KeyboardButton(text="🏠 Главное меню")]
        ],
        resize_keyboard=True,
        one_time_keyboard=False
    )
    
    return keyboard
