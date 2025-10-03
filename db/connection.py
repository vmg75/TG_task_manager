"""
Модуль для подключения к базе данных SQLite.
Обеспечивает инициализацию базы данных и таблиц.
"""
import sqlite3
import os
from typing import Optional


class DatabaseConnection:
    """
    Класс для управления подключением к базе данных SQLite.
    """
    
    def __init__(self, db_path: str = "tasks.db"):
        """
        Инициализация подключения к базе данных.
        
        Args:
            db_path: Путь к файлу базы данных
        """
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
    
    def connect(self) -> sqlite3.Connection:
        """
        Установка подключения к базе данных.
        
        Returns:
            Объект подключения к базе данных
        """
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Для доступа к колонкам по имени
        return self.connection
    
    def disconnect(self) -> None:
        """
        Закрытие подключения к базе данных.
        """
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def init_database(self) -> None:
        """
        Инициализация базы данных - создание таблиц если их нет.
        """
        conn = self.connect()
        cursor = conn.cursor()
        
        # Создание таблицы задач
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                user TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_done INTEGER DEFAULT 0
            )
        """)
        
        conn.commit()
        print(f"База данных инициализирована: {os.path.abspath(self.db_path)}")


# Глобальная переменная для подключения к базе данных
db_connection = DatabaseConnection()
