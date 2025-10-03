"""
Обработчик команды /list для просмотра списка задач.
Упрощенная версия без сложной логики проверки контента.
"""
from aiogram import Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from db.connection import db_connection
from db.crud import TaskCRUD
from keyboards.reply import get_task_management_keyboard
from keyboards.inline import format_task_list_for_pagination
from utils.logger import log_user_action, log_bot_error
from utils.csv_export import format_tasks_for_display

# Создание роутера
router = Router()

# Глобальная переменная для хранения текущих данных пагинации
current_data = {}


@router.message(Command("list"))
async def cmd_list_tasks(message: Message) -> None:
    """
    Обработчик команды /list.
    Показывает список всех задач с пагинацией.
    
    Args:
        message: Сообщение от пользователя
    """
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    try:
        # Получение всех задач из базы данных
        all_tasks = TaskCRUD.get_all_tasks()
        
        if not all_tasks:
            await message.answer(
                "📝 *Список задач пуст*\n\n"
                "💡 Используйте команду `/add` для добавления первой задачи.",
                reply_markup=get_task_management_keyboard(),
                parse_mode="Markdown"
            )
            log_user_action(user_id, username, "list command - empty list")
            return
        
        # Подготовка первой страницы
        text, page_tasks, keyboard = format_task_list_for_pagination(all_tasks, page=1)
        
        # Сохранение данных для пагинации
        current_data[user_id] = all_tasks
        
        await message.answer(
            text,
            reply_markup=keyboard,
            parse_mode="Markdown"
        )
        
        log_user_action(user_id, username, "list command", f"total_tasks: {len(all_tasks)}")
        
    except Exception as e:
        log_bot_error(e, "list_tasks command")
        await message.answer(
            "❌ *Произошла ошибка при получении списка задач.*\n"
            "Попробуйте ещё раз или обратитесь к администратору.",
            parse_mode="Markdown"
        )


@router.callback_query(lambda c: c.data == "current_page")
async def handle_current_page(callback: CallbackQuery) -> None:
    """
    Обработчик клика на текущую страницу (не делает ничего).
    
    Args:
        callback: Callback query от inline клавиатуры
    """
    await callback.answer("📄 Текущая страница")


@router.callback_query(lambda c: c.data.startswith("page_"))
async def handle_pagination(callback: CallbackQuery) -> None:
    """
    Обработчик пагинации для списка задач.
    
    Args:
        callback: Callback query от inline клавиатуры
    """
    user_id = callback.from_user.id
    username = callback.from_user.username or callback.from_user.first_name
    
    try:
        # Извлечение номера страницы из callback data
        page = int(callback.data.split("_")[1])
        
        # Получение сохраненных данных
        if user_id not in current_data:
            await callback.message.edit_text("❌ Сессия истекла. Используйте команду /list снова.")
            await callback.answer("⚠️ Лист истек")
            return
        
        all_tasks = current_data[user_id]
        
        # Подготовка страницы
        text, page_tasks, keyboard = format_task_list_for_pagination(all_tasks, page=page)
        
        try:
            # Пытаемся отредактировать сообщение
            await callback.message.edit_text(
                text,
                reply_markup=keyboard,
                parse_mode="Markdown"
            )
            await callback.answer(f"📄 Страница {page}")
            
        except Exception:
            # Если произошла ошибка, просто показываем подтверждение
            await callback.answer(f"📄 Страница {page}")
        
        log_user_action(user_id, username, "pagination", f"page: {page}")
        
    except (ValueError, IndexError):
        await callback.message.edit_text("❌ Неверный формат запроса.")
        await callback.answer("❌ Ошибка запроса")
    except Exception as e:
        log_bot_error(e, "pagination")
        await callback.message.edit_text("❌ Произошла ошибка при навигации.")
        await callback.answer("❌ Ошибка навигации")


@router.callback_query(lambda c: c.data.startswith("refresh_page_"))
async def handle_refresh(callback: CallbackQuery) -> None:
    """
    Обработчик обновления списка задач.
    
    Args:
        callback: Callback query от inline клавиатуры
    """
    user_id = callback.from_user.id
    username = callback.from_user.username or callback.from_user.first_name
    
    try:
        # Извлечение номера страницы
        page = int(callback.data.split("_")[2])
        
        # Получение актуальных данных из базы
        all_tasks = TaskCRUD.get_all_tasks()
        current_data[user_id] = all_tasks
        
        if not all_tasks:
            await callback.message.edit_text(
                "📝 *Список задач пуст*\n\n"
                "💡 Используйте команду `/add` для добавления первой задачи.",
                parse_mode="Markdown"
            )
            await callback.answer("📝 Список пуст")
            return
        
        # Подготовка страницы
        text, page_tasks, keyboard = format_task_list_for_pagination(all_tasks, page=page)
        
        try:
            # Пытаемся отредактировать сообщение
            await callback.message.edit_text(
                text,
                reply_markup=keyboard,
                parse_mode="Markdown"
            )
            await callback.answer("🔄 Список обновлен")
            
        except Exception:
            # Если произошла ошибка, просто показываем подтверждение
            await callback.answer("📋 Список актуален")
        
        log_user_action(user_id, username, "refresh tasks", f"page: {page}")
        
    except Exception as e:
        log_bot_error(e, "refresh_tasks")
        await callback.answer("❌ Ошибка обновления")


# Обработчики текстовых команд от клавиатуры
@router.message(lambda message: message.text in ["📋 Список задач", "Список задач"])
async def handle_list_button(message: Message) -> None:
    """
    Обработчик нажатия кнопки "📋 Список задач".
    
    Args:
        message: Сообщение от пользователя
    """
    await cmd_list_tasks(message)
