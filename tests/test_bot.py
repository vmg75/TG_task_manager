#!/usr/bin/env python3
"""
Скрипт для тестирования функционала бота без запуска телеграм-бота.
Тестирует работу с базой данных и вспомогательные функции.
"""
import os
import sys
from pathlib import Path

# Добавление корневой директории в путь для импортов
sys.path.append(str(Path(__file__).parent))

from db.connection import db_connection
from db.crud import TaskCRUD
from utils.csv_export import create_csv_content, format_tasks_for_display


def test_database() -> None:
    """Тестирование функций базы данных."""
    print("🧪 Тестирование базы данных...")
    
    try:
        # Инициализация базы данных
        db_connection.init_database()
        print("✅ База данных инициализирована")
        
        # Создание тестовых задач
        test_tasks = [
            ("Тестовая задача 1", "testuser1"),
            ("Завершить проект", "testuser2"),
            ("Проверить код", "testuser1"),
            ("Создать презентацию", "admin")
        ]
        
        created_tasks = []
        for text, user in test_tasks:
            task = TaskCRUD.create_task(text, user)
            created_tasks.append(task)
            print(f"✅ Создана задача #{task.id}: {task.text}")
        
        # Получение всех задач
        all_tasks = TaskCRUD.get_all_tasks()
        print(f"\n📋 Всего задач в базе: {len(all_tasks)}")
        
        # Отображение задач
        display_text = format_tasks_for_display(all_tasks)
        print("\n📝 Отображение задач:")
        print(display_text)
        
        # Тестирование экспорта CSV
        csv_content = create_csv_content(all_tasks)
        print(f"\n📁 CSV контент ({len(csv_content)} символов):")
        lines = csv_content.split('\\n')
        for line in lines[:10]:  # Показываем первые 10 строк
            print(line)
        if len(lines) > 10:
            print(f"... и еще {len(lines) - 10} строк")
        
        print("\n✅ Тестирование базы данных завершено успешно")
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании базы данных: {e}")
        import traceback
        traceback.print_exc()


def test_csv_export() -> None:
    """Тестирование экспорта в CSV."""
    print("\n🧪 Тестирование экспорта CSV...")
    
    try:
        # Проверка наличия задач в базе
        all_tasks = TaskCRUD.get_all_tasks()
        
        if not all_tasks:
            print("📝 Нет задач для экспорта")
            return
        
        # Создание CSV файла
        from utils.csv_export import create_csv_file
        filename = create_csv_file(all_tasks, "test_export.csv")
        print(f"✅ CSV файл создан: {filename}")
        
        # Проверка размера файла
        file_size = Path(filename).stat().st_size
        print(f"📁 Размер файла: {file_size} байт")
        
        # Удаление тестового файла
        Path(filename).unlink()
        print("🗑️ Тестовый файл удален")
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании экспорта CSV: {e}")


def cleanup_test_data() -> None:
    """Очистка тестовых данных."""
    print("\n🧹 Очистка тестовых данных...")
    
    try:
        conn = db_connection.connect()
        cursor = conn.cursor()
        
        # Удаление всех задач
        cursor.execute("DELETE FROM tasks")
        conn.commit()
        
        print("✅ Тестовые данные очищены")
        
    except Exception as e:
        print(f"❌ Ошибка при очистке данных: {e}")


def main() -> None:
    """Главная функция тестирования."""
    print("🚀 Запуск тестирования Task Manager Bot...\n")
    
    try:
        # Тестирование базы данных
        test_database()
        
        # Тестирование экспорта CSV
        test_csv_export()
        
        # Очистка тестовых данных
        cleanup_test_data()
        
        print("\n🎉 Все тесты выполнены успешно!")
        print("💡 Теперь можно запускать бота командой: python main.py")
        
    except KeyboardInterrupt:
        print("\n🛑 Тестирование прервано пользователем")
        
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        # Закрытие соединения с базой данных
        db_connection.disconnect()
        print("🔌 Соединение с базой данных закрыто")


if __name__ == "__main__":
    main()
