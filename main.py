"""
Главный файл для запуска Telegram Task Manager Bot.
Создает и настраивает бота, регистрирует обработчики и запускает polling.
"""
import asyncio
import os
import sys
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from dotenv import load_dotenv

# Добавление корневой директории в путь для импортов
sys.path.append(str(Path(__file__).parent))

from db.connection import db_connection
from utils.logger import setup_logger, log_bot_error

# Импорт всех обработчиков
from handlers import start, add_task, list_tasks, csv_export, help

# Загрузка переменных окружения из .env файла
env_path = Path(__file__).parent / '.env'
if env_path.exists():
    load_dotenv(env_path)
else:
    # Если .env файл не найден, выводим предупреждение
    print(f"⚠️  Файл .env не найден в {env_path}")
    print("📝 Создайте файл .env на основе env_example.txt и добавьте BOT_TOKEN")


async def main() -> None:
    """
    Главная функция для запуска бота.
    """
    # Проверка наличия токена
    bot_token = os.getenv('BOT_TOKEN')
    if not bot_token:
        print("❌ Ошибка: Не указан BOT_TOKEN в файле .env")
        print("🔧 Создайте файл .env на основе env_example.txt")
        sys.exit(1)
    
    # Настройка логгера
    logger = setup_logger(
        name="tg_task_manager",
        log_file="logs/bot.log",
        level=10  # DEBUG
    )
    
    logger.info("🚀 Запуск Task Manager Bot...")
    
    bot = None  # Инициализация переменной bot
    
    try:
        # Создание директории для логов если её нет
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        
        # Инициализация базы данных
        db_connection.init_database()
        logger.info("✅ База данных инициализирована")
        
        # Создание бота и диспетчера с поддержкой FSM
        bot = Bot(
            token=bot_token,
            default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
        )
        
        # Подключение FSM middleware для состояний
        from aiogram.fsm.storage.memory import MemoryStorage
        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)
        
        # Регистрация всех обработчиков
        dp.include_router(start.router)
        dp.include_router(add_task.router)
        dp.include_router(list_tasks.router)
        dp.include_router(csv_export.router)
        dp.include_router(help.router)
        
        logger.info("📋 Обработчики команд зарегистрированы")
        logger.info("🤖 Бот готов к работе!")
        
        print("🤖 Task Manager Bot запущен!")
        print("📋 Доступные команды:")
        print("/start — Приветствие и меню")
        print("/add <текст> — Добавить задачу")
        print("/list — Список задач")
        print("/list_csv — Экспорт в CSV")
        print("/help — Справка")
        print("\n💡 Для остановки нажмите Ctrl+C")
        
        # Запуск polling (опрос Telegram API)
        await dp.start_polling(bot)
        
    except KeyboardInterrupt:
        logger.info("🛑 Получен сигнал остановки (Ctrl+C)")
        print("\n🛑 Остановка бота...")
        
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        log_bot_error(e, "main function")
        
        print(f"❌ Произошла ошибка: {e}")
        print("🔍 Проверьте логи в файле logs/bot.log")
        
    finally:
        # Закрытие соединения с базой данных
        db_connection.disconnect()
        logger.info("🔌 Соединение с базой данных закрыто")
        
        # Остановка бота
        if bot:
            await bot.session.close()
            logger.info("🔌 Сессия бота закрыта")


if __name__ == "__main__":
    """
    Точка входа в приложение.
    Запускает асинхронную главную функцию.
    """
    try:
        # Попытка запустить бота
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 До свидания!")
    except Exception as e:
        print(f"❌ Критическая ошибка при запуске: {e}")
        sys.exit(1)
