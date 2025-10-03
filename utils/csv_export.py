"""
Модуль для экспорта данных в формате CSV.
"""
import csv
import io
from typing import List
from datetime import datetime

from db.models import Task


def format_tasks_for_csv(tasks: List[Task]) -> List[dict]:
    """
    Форматирование задач для экспорта в CSV.
    
    Args:
        tasks: Список задач
        
    Returns:
        Список словарей с данными задач для CSV
    """
    formatted_tasks = []
    
    for task in tasks:
        formatted_task = {
            'id': task.id,
            'text': task.text,
            'user': task.user,
            'created_at': task.get_local_time().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'Выполнено' if task.is_done else 'Не выполнено'
        }
        formatted_tasks.append(formatted_task)
    
    return formatted_tasks


def create_csv_content(tasks: List[Task]) -> str:
    """
    Создание содержимого CSV файла в виде строки.
    
    Args:
        tasks: Список задач
        
    Returns:
        Содержимое CSV файла
    """
    # Подготовка данных для CSV
    formatted_tasks = format_tasks_for_csv(tasks)
    
    # Создание CSV в памяти
    output = io.StringIO()
    fieldnames = ['id', 'text', 'user', 'created_at', 'status']
    
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    
    for task_data in formatted_tasks:
        writer.writerow(task_data)
    
    return output.getvalue()


def create_csv_file(tasks: List[Task], filename: str = None) -> str:
    """
    Создание CSV файла с задачами.
    
    Args:
        tasks: Список задач
        filename: Имя файла (опционально)
        
    Returns:
        Путь к созданному файлу
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'tasks_export_{timestamp}.csv'
    
    # Подготовка данных для CSV
    formatted_tasks = format_tasks_for_csv(tasks)
    
    # Запись в файл
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['id', 'text', 'user', 'created_at', 'status']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for task_data in formatted_tasks:
            writer.writerow(task_data)
    
    return filename


def format_tasks_for_display(tasks: List[Task]) -> str:
    """
    Форматирование задач для отображения в боте.
    
    Args:
        tasks: Список задач
        
    Returns:
        Отформатированная строка с задачами
    """
    if not tasks:
        return "📝 Список задач пуст"
    
    result = "📋 *Список задач:*\n\n"
    
    for task in tasks:
        status_emoji = "✅" if task.is_done else "⏳"
        result += (
            f"{status_emoji} *#{task.id}*\n"
            f"📝 *Задача:* {task.text}\n"
            f"👤 *Автор:* {task.user}\n"
            f"📅 *Дата:* {task.format_local_time()}\n"
            f"🔖 *Статус:* {'Выполнено' if task.is_done else 'Не выполнено'}\n"
            f"{'─' * 20}\n\n"
        )
    
    return result
