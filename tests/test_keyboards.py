"""Тесты для клавиатур бота."""

import pytest
from datetime import datetime

from keyboards.inline import (
    get_main_menu_keyboard,
    get_tasks_keyboard,
    get_task_detail_keyboard,
    get_confirm_delete_keyboard,
    get_status_keyboard,
    get_tasks_menu_keyboard,
    get_categories_menu_keyboard,
    get_task_selection_keyboard,
    get_action_selection_keyboard,
)
from keyboards.reply import (
    get_main_reply_keyboard,
    get_tasks_reply_keyboard,
    get_cancel_keyboard,
    get_confirm_keyboard,
    get_tasks_menu_keyboard as get_reply_tasks_menu,
    get_status_filter_keyboard,
    get_priority_filter_keyboard,
    get_reports_menu_keyboard,
    get_categories_menu_keyboard as get_reply_categories_menu,
    get_settings_menu_keyboard,
    get_task_actions_keyboard,
)
from models import Task, TaskStatus


class TestInlineKeyboards:
    """Тесты для инлайн клавиатур."""

    def test_main_menu_keyboard(self):
        """Тест: Главное меню."""
        keyboard = get_main_menu_keyboard()
        
        assert keyboard is not None
        assert hasattr(keyboard, 'inline_keyboard')
        
        # Проверка наличия кнопок
        buttons = keyboard.inline_keyboard
        assert len(buttons) > 0

    def test_main_menu_has_required_buttons(self):
        """Тест: Наличие обязательных кнопок в главном меню."""
        keyboard = get_main_menu_keyboard()
        
        # Собираем все тексты кнопок
        all_texts = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                all_texts.append(btn.text)
        
        assert any("задачи" in text.lower() for text in all_texts)
        assert any("добавить" in text.lower() for text in all_texts)
        assert any("помощь" in text.lower() for text in all_texts)

    def test_tasks_keyboard_empty(self):
        """Тест: Клавиатура задач - пустой список."""
        keyboard = get_tasks_keyboard([], page=1, total_pages=1)
        
        assert keyboard is not None

    def test_tasks_keyboard_with_tasks(self):
        """Тест: Клавиатура задач с задачами."""
        tasks = [
            Task(id=1, text="Task 1", user_id=12345, status=TaskStatus.PENDING),
            Task(id=2, text="Task 2", user_id=12345, status=TaskStatus.COMPLETED),
        ]
        
        keyboard = get_tasks_keyboard(tasks, page=1, total_pages=1)
        
        assert keyboard is not None
        assert len(keyboard.inline_keyboard) > 0

    def test_tasks_keyboard_pagination_first_page(self):
        """Тест: Пагинация - первая страница."""
        tasks = [Task(id=i, text=f"Task {i}", user_id=12345) for i in range(5)]
        
        keyboard = get_tasks_keyboard(tasks, page=1, total_pages=2)
        
        # Не должно быть кнопки "Назад"
        all_texts = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                all_texts.append(btn.text)
        
        assert not any("назад" in text.lower() for text in all_texts)

    def test_tasks_keyboard_pagination_last_page(self):
        """Тест: Пагинация - последняя страница."""
        tasks = [Task(id=i, text=f"Task {i}", user_id=12345) for i in range(5)]
        
        keyboard = get_tasks_keyboard(tasks, page=2, total_pages=2)
        
        # Не должно быть кнопки "Вперёд"
        all_texts = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                all_texts.append(btn.text)
        
        assert not any("вперед" in text.lower() or "вперёд" in text.lower() for text in all_texts)

    def test_tasks_keyboard_pagination_middle_page(self):
        """Тест: Пагинация - средняя страница."""
        tasks = [Task(id=i, text=f"Task {i}", user_id=12345) for i in range(5)]
        
        keyboard = get_tasks_keyboard(tasks, page=2, total_pages=3)
        
        # Должны быть обе кнопки навигации
        all_texts = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                all_texts.append(btn.text)
        
        assert any("назад" in text.lower() for text in all_texts)
        assert any("вперед" in text.lower() or "вперёд" in text.lower() for text in all_texts)

    def test_task_detail_keyboard(self):
        """Тест: Детальная информация о задаче."""
        keyboard = get_task_detail_keyboard(task_id=1)
        
        assert keyboard is not None
        
        # Проверка наличия кнопок статуса
        all_callbacks = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                all_callbacks.append(btn.callback_data)
        
        assert any("status_1" in cb for cb in all_callbacks)
        assert any("delete_1" in cb for cb in all_callbacks)

    def test_task_detail_keyboard_status_buttons(self):
        """Тест: Все кнопки статуса присутствуют."""
        keyboard = get_task_detail_keyboard(task_id=5)
        
        all_callbacks = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                all_callbacks.append(btn.callback_data)
        
        assert "status_5_in_progress" in all_callbacks
        assert "status_5_completed" in all_callbacks
        assert "status_5_cancelled" in all_callbacks
        assert "delete_5" in all_callbacks

    def test_confirm_delete_keyboard(self):
        """Тест: Подтверждение удаления."""
        keyboard = get_confirm_delete_keyboard(task_id=1)
        
        assert keyboard is not None
        
        all_callbacks = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                all_callbacks.append(btn.callback_data)
        
        assert "confirm_delete_1" in all_callbacks
        assert "task_1" in all_callbacks  # кнопка отмены

    def test_status_keyboard(self):
        """Тест: Клавиатура выбора статуса."""
        keyboard = get_status_keyboard(task_id=1)
        
        assert keyboard is not None
        
        all_callbacks = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                all_callbacks.append(btn.callback_data)
        
        assert "status_1_pending" in all_callbacks
        assert "status_1_in_progress" in all_callbacks
        assert "status_1_completed" in all_callbacks
        assert "status_1_cancelled" in all_callbacks


class TestReplyKeyboards:
    """Тесты для реплай клавиатур."""

    def test_main_reply_keyboard(self):
        """Тест: Главная реплай клавиатура."""
        keyboard = get_main_reply_keyboard()
        
        assert keyboard is not None
        assert hasattr(keyboard, 'keyboard')
        
        # Проверка наличия кнопок
        buttons = keyboard.keyboard
        assert len(buttons) > 0

    def test_main_reply_keyboard_buttons(self):
        """Тест: Кнопки главной клавиатуры."""
        keyboard = get_main_reply_keyboard()
        
        all_texts = []
        for row in keyboard.keyboard:
            for btn in row:
                all_texts.append(btn.text)
        
        # Проверка иерархического меню
        assert any("задачи" in text.lower() for text in all_texts)
        assert any("отчёты" in text.lower() for text in all_texts)
        assert any("категории" in text.lower() for text in all_texts)
        assert any("настройки" in text.lower() for text in all_texts)
        assert any("помощь" in text.lower() for text in all_texts)

    def test_tasks_reply_keyboard(self):
        """Тест: Клавиатура задач."""
        keyboard = get_tasks_reply_keyboard()
        
        assert keyboard is not None
        
        all_texts = []
        for row in keyboard.keyboard:
            for btn in row:
                all_texts.append(btn.text)
        
        assert any("мои" in text.lower() for text in all_texts)
        assert any("все" in text.lower() for text in all_texts)
        assert any("отмена" in text.lower() for text in all_texts)

    def test_cancel_keyboard(self):
        """Тест: Клавиатура отмены."""
        keyboard = get_cancel_keyboard()
        
        assert keyboard is not None
        
        # Должна быть только одна кнопка "Отмена"
        buttons = keyboard.keyboard
        assert len(buttons) == 1
        assert buttons[0][0].text == "Отмена"

    def test_confirm_keyboard(self):
        """Тест: Клавиатура подтверждения."""
        keyboard = get_confirm_keyboard()
        
        assert keyboard is not None
        
        all_texts = []
        for row in keyboard.keyboard:
            for btn in row:
                all_texts.append(btn.text)
        
        assert "Да" in all_texts
        assert "Нет" in all_texts


class TestKeyboardCallbacks:
    """Тесты для callback данных клавиатур."""

    def test_task_callback_format(self):
        """Тест: Формат callback для задачи."""
        keyboard = get_tasks_keyboard(
            [Task(id=42, text="Test", user_id=12345)],
            page=1, total_pages=1
        )
        
        callback = keyboard.inline_keyboard[0][0].callback_data
        assert callback == "task_42"

    def test_status_callback_format(self):
        """Тест: Формат callback для статуса."""
        keyboard = get_status_keyboard(task_id=10)
        
        callbacks = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                callbacks.append(btn.callback_data)
        
        assert "status_10_pending" in callbacks
        assert "status_10_in_progress" in callbacks
        assert "status_10_completed" in callbacks
        assert "status_10_cancelled" in callbacks

    def test_delete_callback_format(self):
        """Тест: Формат callback для удаления."""
        keyboard = get_task_detail_keyboard(task_id=15)
        
        callbacks = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                callbacks.append(btn.callback_data)
        
        assert "delete_15" in callbacks

    def test_pagination_callback_format(self):
        """Тест: Формат callback для пагинации."""
        keyboard = get_tasks_keyboard(
            [Task(id=i, text=f"Task {i}", user_id=12345) for i in range(5)],
            page=2, total_pages=3, user_id=12345
        )
        
        # Находим кнопки навигации
        nav_buttons = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                if btn.callback_data.startswith("page_"):
                    nav_buttons.append(btn.callback_data)
        
        assert len(nav_buttons) == 2
        assert "page_1_user_12345" in nav_buttons
        assert "page_3_user_12345" in nav_buttons


class TestNewKeyboards:
    """Тесты для новых клавиатур после модернизации."""

    # === Reply клавиатуры ===
    def test_tasks_menu_keyboard(self):
        """Тест: Меню задач."""
        keyboard = get_reply_tasks_menu()
        
        assert keyboard is not None
        all_texts = [btn.text for row in keyboard.keyboard for btn in row]
        
        assert any("новая" in text.lower() for text in all_texts)
        assert any("все задачи" in text.lower() for text in all_texts)
        assert any("мои задачи" in text.lower() for text in all_texts)
        assert any("по статусу" in text.lower() for text in all_texts)
        assert any("по приоритету" in text.lower() for text in all_texts)

    def test_status_filter_keyboard(self):
        """Тест: Фильтр по статусу."""
        keyboard = get_status_filter_keyboard()
        
        assert keyboard is not None
        all_texts = [btn.text for row in keyboard.keyboard for btn in row]
        
        assert any("ожидающие" in text.lower() for text in all_texts)
        assert any("в работе" in text.lower() for text in all_texts)
        assert any("выполненные" in text.lower() for text in all_texts)
        assert any("отменённые" in text.lower() for text in all_texts)

    def test_priority_filter_keyboard(self):
        """Тест: Фильтр по приоритету."""
        keyboard = get_priority_filter_keyboard()
        
        assert keyboard is not None
        all_texts = [btn.text for row in keyboard.keyboard for btn in row]
        
        assert any("критический" in text.lower() for text in all_texts)
        assert any("срочный" in text.lower() for text in all_texts)
        assert any("высокий" in text.lower() for text in all_texts)
        assert any("обычный" in text.lower() for text in all_texts)
        assert any("низкий" in text.lower() for text in all_texts)

    def test_reports_menu_keyboard(self):
        """Тест: Меню отчётов."""
        keyboard = get_reports_menu_keyboard()
        
        assert keyboard is not None
        all_texts = [btn.text for row in keyboard.keyboard for btn in row]
        
        assert any("csv" in text.lower() for text in all_texts)
        assert any("excel" in text.lower() for text in all_texts)
        assert any("отчёт" in text.lower() for text in all_texts)
        assert any("статистика" in text.lower() for text in all_texts)

    def test_categories_menu_keyboard(self):
        """Тест: Меню категорий."""
        keyboard = get_reply_categories_menu()
        
        assert keyboard is not None
        all_texts = [btn.text for row in keyboard.keyboard for btn in row]
        
        assert any("все категории" in text.lower() for text in all_texts)
        assert any("добавить" in text.lower() for text in all_texts)
        assert any("редактировать" in text.lower() for text in all_texts)
        assert any("удалить" in text.lower() for text in all_texts)

    def test_settings_menu_keyboard(self):
        """Тест: Меню настроек."""
        keyboard = get_settings_menu_keyboard()
        
        assert keyboard is not None
        all_texts = [btn.text for row in keyboard.keyboard for btn in row]
        
        assert any("профиль" in text.lower() for text in all_texts)
        assert any("уведомления" in text.lower() for text in all_texts)
        assert any("язык" in text.lower() for text in all_texts)
        assert any("боте" in text.lower() for text in all_texts)

    def test_task_actions_keyboard(self):
        """Тест: Клавиатура действий над задачей."""
        keyboard = get_task_actions_keyboard()
        
        assert keyboard is not None
        all_texts = [btn.text for row in keyboard.keyboard for btn in row]
        
        assert any("в работу" in text.lower() for text in all_texts)
        assert any("выполнено" in text.lower() for text in all_texts)
        assert any("дедлайн" in text.lower() for text in all_texts)
        assert any("приоритет" in text.lower() for text in all_texts)
        assert any("назначить" in text.lower() for text in all_texts)
        assert any("комментарий" in text.lower() for text in all_texts)

    # === Inline клавиатуры ===
    def test_tasks_menu_inline_keyboard(self):
        """Тест: Инлайн меню задач."""
        from keyboards.inline import get_tasks_menu_keyboard as get_inline_tasks_menu
        keyboard = get_inline_tasks_menu()
        
        assert keyboard is not None
        
        callbacks = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                callbacks.append(btn.callback_data)
        
        assert "add_task" in callbacks
        assert "list_all" in callbacks
        assert "list_my" in callbacks
        assert "filter_pending" in callbacks
        assert "filter_completed" in callbacks

    def test_categories_menu_inline_keyboard(self):
        """Тест: Инлайн меню категорий."""
        keyboard = get_categories_menu_keyboard()
        
        assert keyboard is not None
        
        callbacks = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                callbacks.append(btn.callback_data)
        
        assert "list_categories" in callbacks
        assert "add_category" in callbacks

    def test_task_selection_keyboard(self):
        """Тест: Клавиатура выбора задачи для действия."""
        tasks = [
            Task(id=1, text="Task 1", user_id=12345, status=TaskStatus.PENDING),
            Task(id=2, text="Task 2", user_id=12345, status=TaskStatus.COMPLETED),
        ]
        
        keyboard = get_task_selection_keyboard(tasks, "edit", 1, 1)
        
        assert keyboard is not None
        
        callbacks = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                callbacks.append(btn.callback_data)
        
        assert "select_edit_1" in callbacks
        assert "select_edit_2" in callbacks

    def test_action_selection_keyboard(self):
        """Тест: Клавиатура выбора действия над задачей."""
        keyboard = get_action_selection_keyboard(task_id=5)
        
        assert keyboard is not None
        
        callbacks = []
        for row in keyboard.inline_keyboard:
            for btn in row:
                callbacks.append(btn.callback_data)
        
        assert "action_edit_5" in callbacks
        assert "action_status_5" in callbacks
        assert "action_assign_5" in callbacks
        assert "action_deadline_5" in callbacks
        assert "action_priority_5" in callbacks
        assert "action_comment_5" in callbacks
        assert "delete_5" in callbacks
