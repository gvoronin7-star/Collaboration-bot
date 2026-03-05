"""Инлайн клавиатуры для бота."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура главного меню.
    
    Returns:
        Инлайн клавиатура с основными действиями.
    """
    builder = InlineKeyboardBuilder()
    
    # Задачи
    builder.add(
        InlineKeyboardButton(text="📋 Все задачи", callback_data="menu_tasks"),
        InlineKeyboardButton(text="➕ Добавить", callback_data="add_task"),
    )
    builder.add(
        InlineKeyboardButton(text="📝 Мои задачи", callback_data="list_my"),
    )
    
    # Категории и инструменты
    builder.add(
        InlineKeyboardButton(text="🗂️ Категории", callback_data="menu_categories"),
        InlineKeyboardButton(text="🔍 Поиск", callback_data="search_task"),
    )
    
    # Экспорт и отчёты
    builder.add(
        InlineKeyboardButton(text="📄 CSV", callback_data="export_csv"),
        InlineKeyboardButton(text="📗 Excel", callback_data="export_excel"),
    )
    builder.add(
        InlineKeyboardButton(text="📊 Полный отчёт", callback_data="full_report"),
    )
    
    # Помощь
    builder.add(
        InlineKeyboardButton(text="❓ Помощь", callback_data="help"),
    )
    
    builder.adjust(2, 1, 2, 2, 1, 1)
    return builder.as_markup()


def get_tasks_menu_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура меню задач.
    
    Returns:
        Инлайн клавиатура задач.
    """
    builder = InlineKeyboardBuilder()
    
    builder.add(
        InlineKeyboardButton(text="➕ Новая задача", callback_data="add_task"),
        InlineKeyboardButton(text="📋 Все задачи", callback_data="list_all"),
    )
    builder.add(
        InlineKeyboardButton(text="📝 Мои задачи", callback_data="list_my"),
        InlineKeyboardButton(text="🔍 Поиск", callback_data="search_task"),
    )
    
    # Фильтры
    builder.add(
        InlineKeyboardButton(text="⏳ Ожидающие", callback_data="filter_pending"),
        InlineKeyboardButton(text="🔄 В работе", callback_data="filter_in_progress"),
    )
    builder.add(
        InlineKeyboardButton(text="✅ Выполненные", callback_data="filter_completed"),
        InlineKeyboardButton(text="❌ Отменённые", callback_data="filter_cancelled"),
    )
    
    # Действия
    builder.add(
        InlineKeyboardButton(text="✏️ Редактировать", callback_data="edit_task"),
        InlineKeyboardButton(text="🗑️ Удалить", callback_data="delete_task"),
    )
    
    builder.row(InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu"))
    
    builder.adjust(2, 2, 2, 2, 2, 1)
    return builder.as_markup()


def get_categories_menu_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура меню категорий.
    
    Returns:
        Инлайн клавиатура категорий.
    """
    builder = InlineKeyboardBuilder()
    
    builder.add(
        InlineKeyboardButton(text="📂 Все категории", callback_data="list_categories"),
        InlineKeyboardButton(text="➕ Добавить", callback_data="add_category"),
    )
    builder.add(
        InlineKeyboardButton(text="✏️ Редактировать", callback_data="edit_category"),
        InlineKeyboardButton(text="🗑️ Удалить", callback_data="delete_category"),
    )
    
    builder.row(InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu"))
    
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def get_tasks_keyboard(tasks: list, page: int = 1, 
                       total_pages: int = 1, user_id: int = 0) -> InlineKeyboardMarkup:
    """Клавиатура списка задач с пагинацией.
    
    Args:
        tasks: Список задач.
        page: Текущая страница.
        total_pages: Всего страниц.
        user_id: ID пользователя для фильтрации.
        
    Returns:
        Инлайн клавиатура с задачами.
    """
    builder = InlineKeyboardBuilder()
    
    for task in tasks:
        status_emoji = {
            "pending": "⏳",
            "in_progress": "🔄",
            "completed": "✅",
            "cancelled": "❌"
        }.get(task.status, "⏳")
        
        button_text = f"{status_emoji} {task.text[:30]}{'...' if len(task.text) > 30 else ''}"
        
        builder.add(
            InlineKeyboardButton(
                text=button_text,
                callback_data=f"task_{task.id}"
            )
        )
    
    # Кнопки навигации
    nav_buttons = []
    if page > 1:
        nav_buttons.append(
            InlineKeyboardButton(text="◀ Назад", callback_data=f"page_{page - 1}_user_{user_id}")
        )
    if page < total_pages:
        nav_buttons.append(
            InlineKeyboardButton(text="Вперёд ▶", callback_data=f"page_{page + 1}_user_{user_id}")
        )
    
    if nav_buttons:
        builder.row(*nav_buttons)
    
    builder.row(InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu"))
    
    builder.adjust(1)
    return builder.as_markup()


def get_task_detail_keyboard(task_id: int) -> InlineKeyboardMarkup:
    """Клавиатура детального просмотра задачи.
    
    Args:
        task_id: ID задачи.
        
    Returns:
        Инлайн клавиатура с действиями над задачей.
    """
    builder = InlineKeyboardBuilder()
    
    builder.add(
        InlineKeyboardButton(text="▶️ В работу", callback_data=f"status_{task_id}_in_progress"),
        InlineKeyboardButton(text="✅ Выполнено", callback_data=f"status_{task_id}_completed"),
    )
    builder.add(
        InlineKeyboardButton(text="❌ Отменить", callback_data=f"status_{task_id}_cancelled"),
        InlineKeyboardButton(text="🗑️ Удалить", callback_data=f"delete_{task_id}"),
    )
    builder.row(InlineKeyboardButton(text="🔙 К списку", callback_data="list_all"))
    
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def get_confirm_delete_keyboard(task_id: int) -> InlineKeyboardMarkup:
    """Клавиатура подтверждения удаления.
    
    Args:
        task_id: ID задачи.
        
    Returns:
        Инлайн клавиатура подтверждения.
    """
    builder = InlineKeyboardBuilder()
    
    builder.add(
        InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"confirm_delete_{task_id}"),
        InlineKeyboardButton(text="❌ Отмена", callback_data=f"task_{task_id}"),
    )
    
    return builder.as_markup()


def get_status_keyboard(task_id: int) -> InlineKeyboardMarkup:
    """Клавиатура выбора статуса.
    
    Args:
        task_id: ID задачи.
        
    Returns:
        Инлайн клавиатура выбора статуса.
    """
    builder = InlineKeyboardBuilder()
    
    builder.add(
        InlineKeyboardButton(text="⏳ В ожидании", callback_data=f"status_{task_id}_pending"),
        InlineKeyboardButton(text="🔄 В работе", callback_data=f"status_{task_id}_in_progress"),
    )
    builder.add(
        InlineKeyboardButton(text="✅ Выполнено", callback_data=f"status_{task_id}_completed"),
        InlineKeyboardButton(text="❌ Отменено", callback_data=f"status_{task_id}_cancelled"),
    )
    builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data=f"task_{task_id}"))
    
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def get_task_selection_keyboard(tasks: list, action: str, page: int = 1, 
                                 total_pages: int = 1) -> InlineKeyboardMarkup:
    """Клавиатура выбора задачи для действия.
    
    Args:
        tasks: Список задач.
        action: Действие (edit, delete, status, assign, deadline, priority, comment).
        page: Текущая страница.
        total_pages: Всего страниц.
        
    Returns:
        Инлайн клавиатура выбора задачи.
    """
    builder = InlineKeyboardBuilder()
    
    for task in tasks:
        status_emoji = {
            "pending": "⏳",
            "in_progress": "🔄",
            "completed": "✅",
            "cancelled": "❌"
        }.get(task.status, "⏳")
        
        # Ограничиваем текст задачи
        task_text = task.text[:25] + "..." if len(task.text) > 25 else task.text
        button_text = f"{status_emoji} #{task.id} {task_text}"
        
        builder.add(
            InlineKeyboardButton(
                text=button_text,
                callback_data=f"select_{action}_{task.id}"
            )
        )
    
    # Пагинация
    nav_buttons = []
    if page > 1:
        nav_buttons.append(
            InlineKeyboardButton(text="◀ Назад", callback_data=f"select_page_{action}_{page - 1}")
        )
    if page < total_pages:
        nav_buttons.append(
            InlineKeyboardButton(text="Вперёд ▶", callback_data=f"select_page_{action}_{page + 1}")
        )
    
    if nav_buttons:
        builder.row(*nav_buttons)
    
    builder.row(InlineKeyboardButton(text="🔙 Отмена", callback_data="main_menu"))
    
    builder.adjust(1)
    return builder.as_markup()


def get_action_selection_keyboard(task_id: int) -> InlineKeyboardMarkup:
    """Клавиатура выбора действия над задачей.
    
    Args:
        task_id: ID задачи.
        
    Returns:
        Инлайн клавиатура действий.
    """
    builder = InlineKeyboardBuilder()
    
    builder.add(
        InlineKeyboardButton(text="✏️ Изменить", callback_data=f"action_edit_{task_id}"),
        InlineKeyboardButton(text="📊 Статус", callback_data=f"action_status_{task_id}"),
    )
    builder.add(
        InlineKeyboardButton(text="👤 Назначить", callback_data=f"action_assign_{task_id}"),
        InlineKeyboardButton(text="⏰ Дедлайн", callback_data=f"action_deadline_{task_id}"),
    )
    builder.add(
        InlineKeyboardButton(text="⚡ Приоритет", callback_data=f"action_priority_{task_id}"),
        InlineKeyboardButton(text="💬 Комментарий", callback_data=f"action_comment_{task_id}"),
    )
    builder.add(
        InlineKeyboardButton(text="🗑️ Удалить", callback_data=f"delete_{task_id}"),
    )
    builder.row(InlineKeyboardButton(text="🔙 К списку задач", callback_data="list_all"))
    
    builder.adjust(2, 2, 2, 1, 1)
    return builder.as_markup()
