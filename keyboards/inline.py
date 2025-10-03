"""
Модуль для создания inline-клавиатур.
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List

from db.models import Task


def get_task_actions_keyboard(task_id: int, is_done: bool = False) -> InlineKeyboardMarkup:
    """
    Создание inline-клавиатуры для действий с конкретной задачей.
    
    Args:
        task_id: ID задачи
        is_done: Статус выполнения задачи
        
    Returns:
        Inline-клавиатура с действиями
    """
    # Кнопка изменения статуса
    status_text = "❌ Не выполнено" if is_done else "✅ Выполнено"
    status_callback = f"toggle_{task_id}"
    
    # Кнопка удаления
    delete_callback = f"delete_{task_id}"
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=status_text, callback_data=status_callback),
                InlineKeyboardButton(text="🗑️ Удалить", callback_data=delete_callback)
            ]
        ]
    )
    
    return keyboard


def get_pagination_keyboard(
    current_page: int,
    total_pages: int,
    tasks_per_page: int = 5
) -> InlineKeyboardMarkup:
    """
    Создание клавиатуры пагинации для списка задач.
    
    Args:
        current_page: Текущая страница
        total_pages: Общее количество страниц
        tasks_per_page: Количество задач на странице
        
    Returns:
        Inline-клавиатура пагинации
    """
    # Кнопки навигации
    buttons = []
    
    # Предыдущая страница
    if current_page > 1:
        buttons.append(InlineKeyboardButton(text="⬅️", callback_data=f"page_{current_page - 1}"))
    
    # Текущая страница
    buttons.append(InlineKeyboardButton(
        text=f"{current_page}/{total_pages}",
        callback_data="current_page"
    ))
    
    # Следующая страница
    if current_page < total_pages:
        buttons.append(InlineKeyboardButton(text="➡️", callback_data=f"page_{current_page + 1}"))
    
    # Создание клавиатуры с кнопками
    keyboard_rows = [buttons] if buttons else []
    
    # Добавляем кнопку обновления
    keyboard_rows.append([
        InlineKeyboardButton(text="🔄 Обновить", callback_data=f"refresh_page_{current_page}")
    ])
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=keyboard_rows
    )
    
    return keyboard


def format_task_list_for_pagination(
    tasks: List[Task],
    page: int = 1,
    per_page: int = 5
) -> tuple[str, List[Task], InlineKeyboardMarkup]:
    """
    Форматирование списка задач с пагинацией.
    
    Args:
        tasks: Список всех задач
        page: Номер страницы
        per_page: Количество задач на странице
        
    Returns:
        tuple: (текст сообщения, задачи текущей страницы, клавиатура пагинации)
    """
    if not tasks:
        return "📝 Список задач пуст", [], InlineKeyboardMarkup(inline_keyboard=[])
    
    total_pages = (len(tasks) + per_page - 1) // per_page
    current_page = max(1, min(page, total_pages))
    
    start_idx = (current_page - 1) * per_page
    end_idx = start_idx + per_page
    current_tasks = tasks[start_idx:end_idx]
    
    # Формирование текста
    text = f"📋 *Задачи (страница {current_page}/{total_pages}):*\n\n"
    
    for i, task in enumerate(current_tasks, start=start_idx + 1):
        status_emoji = "✅" if task.is_done else "⏳"
        text += (
            f"{status_emoji} *#{task.id}*\n"
            f"📝 {task.text}\n"
            f"👤 {task.user} | 📅 {task.format_local_time()}\n\n"
        )
    
    # Создание клавиатуры
    keyboard = get_pagination_keyboard(current_page, total_pages, per_page)
    
    return text, current_tasks, keyboard
