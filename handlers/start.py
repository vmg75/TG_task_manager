"""
Обработчик команды /start и приветствия.
"""
from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from keyboards.reply import get_main_menu_keyboard
from utils.logger import log_user_action

# Создание роутера для обработки команды start
router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    """
    Обработчик команды /start.
    Отправляет приветственное сообщение со справкой по командам.
    
    Args:
        message: Сообщение от пользователя
    """
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    # Логирование действия пользователя
    log_user_action(user_id, username, "start command")
    
    welcome_text = """
🤖 *Добро пожаловать в Task Manager Bot!*

Я помогу вам управлять задачами в команде.

📋 *Доступные команды:*

• `/start` — это сообщение со справкой\n• `/add <текст>` — добавить новую задачу\n• `/list` — показать список всех задач\n• `/list_csv` — экспортировать задачи в CSV формате\n• `/help` — справка по командам\n\n💡 *Как использовать:*\n1. Используйте команду `/add` для создания новой задачи\n2. Просматривайте задачи командой `/list`\n3. Экспортируйте данные командой `/list_csv`\n\nВыберите действие ниже или используйте команды напрямую:\n"""
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode="Markdown"
    )
