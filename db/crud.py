"""
CRUD операции для работы с задачами в базе данных.
"""
from typing import List, Optional
import sqlite3
from datetime import datetime

from .connection import db_connection
from .models import Task


class TaskCRUD:
    """
    Класс для выполнения CRUD операций с задачами.
    """
    
    
    @staticmethod
    def create_task(text: str, user: str) -> Task:
        """
        Создание новой задачи.
        
        Args:
            text: Текст задачи
            user: Имя пользователя
            
        Returns:
            Созданная задача
            
        Raises:
            ValueError: Если текст задачи пустой
        """
        if not text.strip():
            raise ValueError("Текст задачи не может быть пустым")
        
        conn = db_connection.connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO tasks (text, user) 
            VALUES (?, ?)
        """, (text.strip(), user))
        
        task_id = cursor.lastrowid
        conn.commit()
        
        # Получение созданной задачи
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        
        return Task.from_row(row)
    
    
    @staticmethod
    def get_all_tasks() -> List[Task]:
        """
        Получение списка всех задач, отсортированных по дате создания.
        
        Returns:
            Список всех задач
        """
        conn = db_connection.connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM tasks 
            ORDER BY created_at DESC
        """)
        
        rows = cursor.fetchall()
        return [Task.from_row(row) for row in rows]
    
    
    @staticmethod
    def get_task_by_id(task_id: int) -> Optional[Task]:
        """
        Получение задачи по ID.
        
        Args:
            task_id: Идентификатор задачи
            
        Returns:
            Задача или None если не найдена
        """
        conn = db_connection.connect()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        
        return Task.from_row(row) if row else None
    
    
    @staticmethod
    def update_task_status(task_id: int, is_done: bool) -> bool:
        """
        Обновление статуса задачи.
        
        Args:
            task_id: Идентификатор задачи
            is_done: Новый статус выполнения
            
        Returns:
            True если задача обновлена, False если не найдена
        """
        conn = db_connection.connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE tasks 
            SET is_done = ? 
            WHERE id = ?
        """, (int(is_done), task_id))
        
        conn.commit()
        return cursor.rowcount > 0
    
    
    @staticmethod
    def delete_task(task_id: int) -> bool:
        """
        Удаление задачи.
        
        Args:
            task_id: Идентификатор задачи
            
        Returns:
            True если задача удалена, False если не найдена
        """
        conn = db_connection.connect()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        
        return cursor.rowcount > 0
    
    
    @staticmethod
    def get_tasks_by_user(user: str) -> List[Task]:
        """
        Получение всех задач пользователя.
        
        Args:
            user: Имя пользователя
            
        Returns:
            Список задач пользователя
        """
        conn = db_connection.connect()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM tasks 
            WHERE user = ? 
            ORDER BY created_at DESC
        """, (user,))
        
        rows = cursor.fetchall()
        return [Task.from_row(row) for row in rows]
