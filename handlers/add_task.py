"""
Обработчик команды /add для добавления задач.
Включает интерактивный режим добавления задач.
"""
import re
from aiogram import Router
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from db.crud import TaskCRUD
from keyboards.reply import get_task_management_keyboard, get_main_menu_keyboard
from utils.logger import log_user_action, log_bot_error


class TaskCreation(StatesGroup):
    """
    Состояния для создания задачи.
    """
    waiting_for_task_text = State()  # Ждем ввода текста задачи

# Создание роутера
router = Router()


@router.message(Command("add"))
async def cmd_add_task(message: Message) -> None:
    """
    Обработчик команды /add.
    Добавляет новую задачу в базу данных.
    
    Args:
        message: Сообщение от пользователя
    """
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    # Извлечение текста задачи из команды
    # Формат: "/add текст задачи"
    command_text = message.text
    
    # Проверка на наличие текста задачи
    if len(command_text.split()) < 2:
        await message.answer(
            "❌ *Ошибка:* Текст задачи не может быть пустым.\n\n"
            "💡 *Пример использования:*\n"
            "`/add Завершить проект до пятницы`",
            parse_mode="Markdown"
        )
        log_user_action(user_id, username, "add command - empty text")
        return
    
    # Извлечение текста задачи (все после "/add ")
    task_text = command_text.split("/add ", 1)[-1].strip()
    
    if not task_text:
        await message.answer(
            "❌ *Ошибка:* Текст задачи не может быть пустым.\n\n"
            "💡 *Пример использования:*\n"
            "`/add Завершить проект до пятницы`",
            parse_mode="Markdown"
        )
        log_user_action(user_id, username, "add command - empty text")
        return
    
    try:
        # Создание задачи в базе данных
        new_task = TaskCRUD.create_task(task_text, username)
        
        # Формирование ответа
        success_text = (
            "✅ *Задача успешно добавлена!*\n\n"
            f"🆔 *ID:* #{new_task.id}\n"
            f"📝 *Текст:* {new_task.text}\n"
            f"👤 *Автор:* {new_task.user}\n"
            f"📅 *Дата создания:* {new_task.format_local_time()}\n"
            f"🔖 *Статус:* Не выполнено"
        )
        
        await message.answer(
            success_text,
            reply_markup=get_task_management_keyboard(),
            parse_mode="Markdown"
        )
        
        # Логирование успешного добавления
        log_user_action(
            user_id, 
            username, 
            "add command - success", 
            f"task_id: {new_task.id}, text: {task_text[:50]}..."
        )
        
    except ValueError as e:
        # Обработка ошибки валидации
        await message.answer(
            f"❌ *Ошибка:* {str(e)}\n\n"
            "💡 *Пример использования:*\n"
            "`/add Завершить проект до пятницы`",
            parse_mode="Markdown"
        )
        log_user_action(user_id, username, "add command - validation error", str(e))
        
    except Exception as e:
        # Обработка других ошибок
        log_bot_error(e, "add_task command")
        await message.answer(
            "❌ *Произошла ошибка при добавлении задачи.*\n"
            "Попробуйте ещё раз или обратитесь к администратору.",
            parse_mode="Markdown"
        )


# Обработчик текстовой команды от клавиатуры
@router.message(lambda message: message.text in ["➕ Добавить задачу", "Добавить задачу"])
async def handle_add_task_button(message: Message, state: FSMContext) -> None:
    """
    Обработчик нажатия кнопки "➕ Добавить задачу".
    Запускает интерактивный режим добавления задачи.
    
    Args:
        message: Сообщение от пользователя
        state: Контекст FSM
    """
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    # Переход в состояние ожидания текста задачи
    await state.set_state(TaskCreation.waiting_for_task_text)
    
    # Создаем клавиатуру для отмены операции
    cancel_keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❌ Отмена")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    
    await message.answer(
        "📝 *Добавление новой задачи*\n\n"
        "Введите текст задачи:\n\n"
        "💡 *Пример:* Создать презентацию к завтрашнему дню",
        reply_markup=cancel_keyboard,
        parse_mode="Markdown"
    )
    
    log_user_action(user_id, username, "add task - interactive mode started")


@router.message(StateFilter(TaskCreation.waiting_for_task_text))
async def handle_task_text_input(message: Message, state: FSMContext) -> None:
    """
    Обработчик ввода текста задачи.
    
    Args:
        message: Сообщение от пользователя
        state: Контекст FSM
    """
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    # Проверяем, не отменяет ли пользователь операцию
    if message.text.strip() in ["❌ Отмена", "Отмена", "cancel"]:
        await state.clear()
        await message.answer(
            "❌ Добавление задачи отменено.",
            reply_markup=get_task_management_keyboard()
        )
        log_user_action(user_id, username, "add task - cancelled")
        return
    
    # Проверяем длину текста задачи
    task_text = message.text.strip()
    if len(task_text) < 2:
        await message.answer(
            "❌ *Текст задачи слишком короткий.*\n\n"
            "Введите более подробное описание задачи:",
            parse_mode="Markdown"
        )
        return
    
    if len(task_text) > 500:
        await message.answer(
            "❌ *Текст задачи слишком длинный.*\n\n"
            "Пожалуйста, сократите описание до 500 символов:",
            parse_mode="Markdown"
        )
        return
    
    try:
        # Создание задачи в базе данных
        new_task = TaskCRUD.create_task(task_text, username)
        
        # Очистка состояния FSM
        await state.clear()
        
        # Формирование ответа
        success_text = (
            "✅ *Задача успешно добавлена!*\n\n"
            f"🆔 *ID:* #{new_task.id}\n"
            f"📝 *Текст:* {new_task.text}\n"
            f"👤 *Автор:* {new_task.user}\n"
            f"📅 *Дата создания:* {new_task.format_local_time()}\n"
            f"🔖 *Статус:* Не выполнено\n\n"
            f"💡 Используйте /list для просмотра всех задач"
        )
        
        await message.answer(
            success_text,
            reply_markup=get_task_management_keyboard(),
            parse_mode="Markdown"
        )
        
        # Логирование успешного добавления
        log_user_action(user_id, username, "add task - interactive success", f"task_id: {new_task.id}")
        
    except ValueError as e:
        # Обработка ошибки валидации
        await message.answer(
            f"❌ *Ошибка:* {str(e)}\n\n"
            "Попробуйте ещё раз:",
            parse_mode="Markdown"
        )
        
    except Exception as e:
        # Обработка других ошибок
        log_bot_error(e, "interactive add_task")
        await state.clear()
        await message.answer(
            "❌ *Произошла ошибка при добавлении задачи.*\n"
            "Попробуйте ещё раз или обратитесь к администратору.",
            reply_markup=get_task_management_keyboard(),
            parse_mode="Markdown"
        )
