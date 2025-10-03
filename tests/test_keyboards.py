#!/usr/bin/env python3
"""
Скрипт для тестирования создания клавиатур без запуска бота.
"""
import sys
from pathlib import Path

# Добавление korневой директории в путь для импортов
sys.path.append(str(Path(__file__).parent))

from keyboards.reply import get_main_menu_keyboard, get_task_management_keyboard
from keyboards.inline import get_task_actions_keyboard, get_pagination_keyboard


def test_reply_keyboards():
    """Тестирование reply клавиатур."""
    print("🧪 Тестирование reply клавиатур...")
    
    try:
        # Тест главного меню
        main_kb = get_main_menu_keyboard()
        print("✅ Главная клавиатура создана успешно")
        print(f"   Количество кнопок: {len(main_kb.keyboard)}")
        
        # Тест клавиатуры управления задачами
        task_kb = get_task_management_keyboard()
        print("✅ Клавиатура управления задачами создана успешно")
        print(f"   Количество кнопок: {len(task_kb.keyboard)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при создании reply клавиатур: {e}")
        return False


def test_inline_keyboards():
    """Тестирование inline клавиатур."""
    print("\n🧪 Тестирование inline клавиатур...")
    
    try:
        # Тест клавиатуры действий с задачами
        actions_kb = get_task_actions_keyboard(task_id=1, is_done=False)
        print("✅ Клавиатура действий с задачами создана успешно")
        print(f"   Количество строк: {len(actions_kb.inline_keyboard)}")
        
        # Тест клавиатуры пагинации
        pagination_kb = get_pagination_keyboard(current_page=1, total_pages=5)
        print("✅ Клавиатура пагинации создана успешно")
        print(f"   Количество строк: {len(pagination_kb.inline_keyboard)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при создании inline клавиатур: {e}")
        return False


def main():
    """Главная функция тестирования клавиатур."""
    print("🚀 Тестирование клавиатур Task Manager Bot...\n")
    
    tests_passed = 0
    total_tests = 2
    
    # Тест reply клавиатур
    if test_reply_keyboards():
        tests_passed += 1
    
    # Тест inline клавиатур
    if test_inline_keyboards():
        tests_passed += 1
    
    print(f"\n📊 Результаты тестирования:")
    print(f"✅ Пройдено: {tests_passed}/{total_tests}")
    print(f"❌ Ошибок: {total_tests - tests_passed}")
    
    if tests_passed == total_tests:
        print("\n🎉 Все тесты клавиатур прошли успешно!")
        print("💡 Теперь можно запускать бота командой: python3 main.py")
        return True
    else:
        print("\n❌ Есть проблемы с клавиатурами!")
        return False


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Тестирование прервано пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
