"""
Обработчик команды /list_csv для экспорта задач в CSV.
"""
from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from db.crud import TaskCRUD
from keyboards.reply import get_task_management_keyboard
from utils.logger import log_user_action, log_bot_error
from utils.csv_export import create_csv_content

# Создание роутера
router = Router()


@router.message(Command("list_csv"))
async def cmd_list_csv(message: Message) -> None:
    """
    Обработчик команды /list_csv.
    Экспортирует список задач в CSV формате.
    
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
                "📝 *Нет задач для экспорта*\n\n"
                "💡 Используйте команду `/add` для добавления первой задачи.",
                reply_markup=get_task_management_keyboard(),
                parse_mode="Markdown"
            )
            log_user_action(user_id, username, "csv export - empty list")
            return
        
        # Создание CSV контента
        csv_content = create_csv_content(all_tasks)
        
        # Подсчет статистики
        total_tasks = len(all_tasks)
        completed_tasks = sum(1 for task in all_tasks if task.is_done)
        pending_tasks = total_tasks - completed_tasks
        
        # Формирование статистики
        stats_text = (
            f"📊 *Статистика экспорта:*\n"
            f"📋 Всего задач: {total_tasks}\n"
            f"✅ Выполнено: {completed_tasks}\n"
            f"⏳ Не выполнено: {pending_tasks}\n\n"
            f"📁 Файл содержит колонки:\n"
            f"• ID задачи\n"
            f"• Текст задачи\n"
            f"• Автор\n"
            f"• Дата создания\n"
            f"• Статус выполнения"
        )
        
        # Подготовка файла
        from datetime import datetime
        filename = f"tasks_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        # Создание файла InputFile для aiogram
        from aiogram.types import BufferedInputFile
        file_content = csv_content.encode('utf-8')
        input_file = BufferedInputFile(file_content, filename=filename)
        
        await message.answer_document(
            document=input_file,
            caption=stats_text,
            reply_markup=get_task_management_keyboard(),
            parse_mode="Markdown"
        )
        
        log_user_action(
            user_id, 
            username, 
            "csv export", 
            f"total_tasks: {total_tasks}, filename: {filename}"
        )
        
    except Exception as e:
        log_bot_error(e, "csv_export command")
        await message.answer(
            "❌ *Произошла ошибка при экспорте задач.*\n"
            "Попробуйте ещё раз или обратитесь к администратору.",
            parse_mode="Markdown"
        )


# Обработчик текстовых команд от клавиатуры
@router.message(lambda message: message.text in ["📁 Экспорт CSV", "Экспорт CSV"])
async def handle_csv_button(message: Message) -> None:
    """
    Обработчик нажатия кнопки "📁 Экспорт CSV".
    
    Args:
        message: Сообщение от пользователя
    """
    await cmd_list_csv(message)
