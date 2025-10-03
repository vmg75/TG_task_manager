"""
Конфигурация временных зон для Task Manager Bot.
"""
import pytz
from typing import Optional


# Доступные временные зоны
AVAILABLE_TIMEZONES = {
    'Europe/Moscow': 'Москва (UTC+3)',
    'Europe/Kiev': 'Киев (UTC+2)',
    'Europe/Minsk': 'Минск (UTC+3)',
    'Europe/London': 'Лондон (UTC+0/+1)',
    'Europe/Berlin': 'Берлин (UTC+1/+2)',
    'America/New_York': 'Нью-Йорк (UTC-5/-4)',
    'Asia/Tokyo': 'Токио (UTC+9)',
    'Asia/Shanghai': 'Шанхай (UTC+8)',
    'UTC': 'UTC (UTC+0)'
}

DEFAULT_TIMEZONE = 'Europe/Moscow'


def get_timezone_info(timezone_name: str = DEFAULT_TIMEZONE) -> dict:
    """
    Получение информации о временной зоне.
    
    Args:
        timezone_name: Название временной зоны
        
    Returns:
        Словарь с информацией о временной зоне
    """
    try:
        tz = pytz.timezone(timezone_name)
        now = pytz.utc.localize(pytz.datetime.datetime.utcnow()).astimezone(tz)
        
        return {
            'name': timezone_name,
            'display_name': AVAILABLE_TIMEZONES.get(timezone_name, timezone_name),
            'current_time': now.strftime('%H:%M:%S'),
            'date': now.strftime('%d.%m.%Y'),
            'timezone': tz
        }
    except pytz.UnknownTimeZoneError:
        # Fallback на UTC
        return {
            'name': 'UTC',
            'display_name': 'UTC',
            'current_time': pytz.datetime.datetime.utcnow().strftime('%H:%M:%S'),
            'date': pytz.datetime.datetime.utcnow().strftime('%d.%m.%Y'),
            'timezone': pytz.UTC
        }


def format_timezone_list() -> str:
    """
    Форматирование списка доступных временных зон.
    
    Returns:
        Строка с доступными временными зонами
    """
    result = "🌍 *Доступные временные зоны:*\n\n"
    
    for tz_name, tz_display in AVAILABLE_TIMEZONES.items():
        info = get_timezone_info(tz_name)
        result += f"• *{tz_name}* - {tz_display}\n"
        result += f"  Время: {info['current_time']} ({info['date']})\n\n"
    
    return result
