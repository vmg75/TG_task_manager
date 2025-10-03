"""
Модели данных для работы с задачами.
"""
from datetime import datetime, timezone
from typing import List, Optional
from dataclasses import dataclass
import pytz


@dataclass
class Task:
    """
    Модель задачи.
    
    Attributes:
        id: Уникальный идентификатор задачи
        text: Текст задачи
        user: Имя пользователя, создавшего задачу
        created_at: Дата и время создания задачи
        is_done: Статус выполнения задачи (True/False)
    """
    id: Optional[int]
    text: str
    user: str
    created_at: datetime
    is_done: bool = False
    
    def to_dict(self) -> dict:
        """
        Преобразование задачи в файл для удобства работы.
        
        Returns:
            Словарь с данными задачи
        """
        return {
            'id': self.id,
            'text': self.text,
            'user': self.user,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'is_done': self.is_done
        }
    
    @classmethod
    def from_row(cls, row) -> 'Task':
        """
        Создание объекта Task из строки базы данных.
        
        Args:
            row: Строка из результата запроса к БД
            
        Returns:
            Объект Task
        """
        # Парсим время из базы данных
        created_at_str = row['created_at']
        
        # Если время содержит информацию о временной зоне
        if '.' in created_at_str:
            # Время с микросекундами
            created_at_datetime = datetime.fromisoformat(created_at_str)
        else:
            # Добавляем секунды если их нет
            created_at_datetime = datetime.fromisoformat(created_at_str)
        
        # Если время наивное (без временной зоны), добавляем UTC
        if created_at_datetime.tzinfo is None:
            created_at_datetime = created_at_datetime.replace(tzinfo=timezone.utc)
        
        return cls(
            id=row['id'],
            text=row['text'],
            user=row['user'],
            created_at=created_at_datetime,
            is_done=bool(row['is_done'])
        )
    
    def get_local_time(self, timezone_name: str = 'Europe/Moscow') -> datetime:
        """
        Получение локального времени в указанной временной зоне.
        
        Args:
            timezone_name: Название временной зоны (по умолчанию Moscow)
            
        Returns:
            Локальное время
        """
        try:
            local_tz = pytz.timezone(timezone_name)
            return self.created_at.astimezone(local_tz)
        except pytz.UnknownTimeZoneError:
            # Fallback на текущее время
            return datetime.now()
    
    def format_local_time(self, timezone_name: str = 'Europe/Moscow', format_str: str = '%d.%m.%Y %H:%M') -> str:
        """
        Форматирование локального времени в строку.
        
        Args:
            timezone_name: Название временной зоны
            format_str: Формат времени
            
        Returns:
            Отформатированное время
        """
        local_time = self.get_local_time(timezone_name)
        return local_time.strftime(format_str)
