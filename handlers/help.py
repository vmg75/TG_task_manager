"""
Обработчик команды /help и кнопок справки.
"""
from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandStart

from keyboards.reply import get_task_management_keyboard, get_main_menu_keyboard
from utils.logger import log_user_action

# Создание роутера
router = Router()


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    """
    Обработчик команды /help.
    Отправляет подробную справку по использованию бота.
    
    Args:
        message: Сообщение от пользователя
    """
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    help_text = """🤖 Справка по Task Manager Bot

📋 Основные команды:

/start — Приветствие и главное меню
/add — Добавить новую задачу  
/list — Показать список всех задач
/list_csv — Экспортировать задачи в CSV
/help — Эта справка

💡 Как использовать:

1. Нажмите кнопку "Добавить задачу" для интерактивного добавления
2. Или используйте команду /add с текстом задачи
3. Просматривайте задачи через кнопку "Список задач"
4. Экспортируйте данные кнопкой "Экспорт CSV"

📊 Возможности бота:

✅ Интерактивное добавление задач через кнопки
📋 Просмотр всех задач с авторами и датами создания
📅 Сортировка по дате создания  
📁 Экспорт в CSV формате
🔍 Подробная информация о каждой задаче

❓ Частые вопросы:

Вопрос: Как добавить задачу?
Ответ: Используйте кнопку "Добавить задачу" или команду /add

Вопрос: Можно ли редактировать задачи?
Ответ: Пока нет, планируется в следующих версиях

🔄 Поддержка:
Если возникли проблемы, обратитесь к администратору системы."""
    
    await message.answer(
        help_text,
        reply_markup=get_task_management_keyboard()
    )
    
    log_user_action(user_id, username, "help command")


# Обработчик текстовых групповых команд
@router.message(lambda message: message.text in ["ℹ️ Помощь", "Помощь", "Help", "help"])
async def text_help(message: Message) -> None:
    """
    Обработчик текстовых команд помощи.
    
    Args:
        message: Сообщение от пользователя
    """
    await cmd_help(message)


# Обработчик кнопки "🏠 Главное меню"
@router.message(lambda message: message.text in ["🏠 Главное меню", "Главное меню", "Меню"])
async def handle_main_menu_button(message: Message) -> None:
    """
    Обработчик кнопки возврата в главное меню.
    
    Args:
        message: Сообщение от пользователя
    """
    from handlers.start import cmd_start
    await cmd_start(message)


# Обработчик кнопки "Помощь" (отличается от обработчика в handlers/help.py)
@router.message(lambda message: message.text in ["ℹ️ Помощь", "Помощь"])
async def handle_help_button(message: Message) -> None:
    """
    Обработчик кнопки "ℹ️ Помощь".
    
    Args:
        message: Сообщение от пользователя
    """
    await cmd_help(message)
