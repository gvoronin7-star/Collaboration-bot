"""Реплай клавиатуры для бота."""

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def get_main_reply_keyboard() -> ReplyKeyboardMarkup:
    """Главная реплай клавиатура с иерархическим меню.
    
    Returns:
        Реплай клавиатура с основными командами.
    """
    builder = ReplyKeyboardBuilder()
    
    # Основные разделы (иконка + название)
    builder.add(
        KeyboardButton(text="📋 Задачи ▶"),
        KeyboardButton(text="📊 Отчёты ▶"),
    )
    builder.add(
        KeyboardButton(text="🗂️ Категории ▶"),
        KeyboardButton(text="⚙️ Настройки ▶"),
    )
    builder.add(
        KeyboardButton(text="❓ Помощь"),
    )
    
    builder.adjust(2, 2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_tasks_menu_keyboard() -> ReplyKeyboardMarkup:
    """Меню работы с задачами.
    
    Returns:
        Реплай клавиатура для управления задачами.
    """
    builder = ReplyKeyboardBuilder()
    
    builder.add(
        KeyboardButton(text="➕ Новая задача"),
        KeyboardButton(text="📋 Все задачи"),
    )
    builder.add(
        KeyboardButton(text="📝 Мои задачи"),
        KeyboardButton(text="🔍 Поиск задачи"),
    )
    builder.add(
        KeyboardButton(text="📌 По статусу ▶"),
        KeyboardButton(text="⚡ По приоритету ▶"),
    )
    builder.add(
        KeyboardButton(text="✏️ Редактировать"),
        KeyboardButton(text="🗑️ Удалить"),
    )
    builder.add(
        KeyboardButton(text="🔙 Назад"),
    )
    
    builder.adjust(2, 2, 2, 2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_status_filter_keyboard() -> ReplyKeyboardMarkup:
    """Меню фильтрации по статусу.
    
    Returns:
        Реплай клавиатура выбора статуса.
    """
    builder = ReplyKeyboardBuilder()
    
    builder.add(
        KeyboardButton(text="⏳ Ожидающие"),
        KeyboardButton(text="🔄 В работе"),
    )
    builder.add(
        KeyboardButton(text="✅ Выполненные"),
        KeyboardButton(text="❌ Отменённые"),
    )
    builder.add(
        KeyboardButton(text="🔙 К задачам"),
    )
    
    builder.adjust(2, 2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_priority_filter_keyboard() -> ReplyKeyboardMarkup:
    """Меню фильтрации по приоритету.
    
    Returns:
        Реплай клавиатура выбора приоритета.
    """
    builder = ReplyKeyboardBuilder()
    
    builder.add(
        KeyboardButton(text="🔴 Критический"),
        KeyboardButton(text="🟠 Срочный"),
    )
    builder.add(
        KeyboardButton(text="🟡 Высокий"),
        KeyboardButton(text="🟢 Обычный"),
    )
    builder.add(
        KeyboardButton(text="⚪ Низкий"),
        KeyboardButton(text="🔙 К задачам"),
    )
    
    builder.adjust(2, 2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_reports_menu_keyboard() -> ReplyKeyboardMarkup:
    """Меню отчётов.
    
    Returns:
        Реплай клавиатура отчётов.
    """
    builder = ReplyKeyboardBuilder()
    
    builder.add(
        KeyboardButton(text="📄 Экспорт CSV"),
        KeyboardButton(text="📗 Экспорт Excel"),
    )
    builder.add(
        KeyboardButton(text="📊 Полный отчёт"),
        KeyboardButton(text="📈 Статистика"),
    )
    builder.add(
        KeyboardButton(text="🔙 Назад"),
    )
    
    builder.adjust(2, 2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_categories_menu_keyboard() -> ReplyKeyboardMarkup:
    """Меню категорий.
    
    Returns:
        Реплай клавиатура категорий.
    """
    builder = ReplyKeyboardBuilder()
    
    builder.add(
        KeyboardButton(text="📂 Все категории"),
        KeyboardButton(text="➕ Добавить категорию"),
    )
    builder.add(
        KeyboardButton(text="📝 Редактировать"),
        KeyboardButton(text="🗑️ Удалить"),
    )
    builder.add(
        KeyboardButton(text="🔙 Назад"),
    )
    
    builder.adjust(2, 2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_settings_menu_keyboard() -> ReplyKeyboardMarkup:
    """Меню настроек.
    
    Returns:
        Реплай клавиатура настроек.
    """
    builder = ReplyKeyboardBuilder()
    
    builder.add(
        KeyboardButton(text="👤 Мой профиль"),
        KeyboardButton(text="🔔 Уведомления"),
    )
    builder.add(
        KeyboardButton(text="🌐 Язык / Language"),
        KeyboardButton(text="ℹ️ О боте"),
    )
    builder.add(
        KeyboardButton(text="🔙 Назад"),
    )
    
    builder.adjust(2, 2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_tasks_reply_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для работы с задачами.
    
    Returns:
        Реплай клавиатура.
    """
    builder = ReplyKeyboardBuilder()
    
    builder.add(
        KeyboardButton(text="Мои задачи"),
        KeyboardButton(text="Все задачи"),
    )
    builder.add(
        KeyboardButton(text="Отмена"),
    )
    
    builder.adjust(2, 1)
    return builder.as_markup(resize_keyboard=True)


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура с кнопкой отмены.
    
    Returns:
        Реплай клавиатура с кнопкой отмены.
    """
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="Отмена"))
    return builder.as_markup(resize_keyboard=True)


def get_confirm_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура подтверждения.
    
    Returns:
        Реплай клавиатура с кнопками подтверждения.
    """
    builder = ReplyKeyboardBuilder()
    
    builder.add(
        KeyboardButton(text="Да"),
        KeyboardButton(text="Нет"),
    )
    
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def get_task_actions_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура действий над задачей.
    
    Returns:
        Реплай клавиатура действий.
    """
    builder = ReplyKeyboardBuilder()
    
    builder.add(
        KeyboardButton(text="▶️ В работу"),
        KeyboardButton(text="✅ Выполнено"),
    )
    builder.add(
        KeyboardButton(text="⏰ Дедлайн"),
        KeyboardButton(text="⚡ Приоритет"),
    )
    builder.add(
        KeyboardButton(text="👤 Назначить"),
        KeyboardButton(text="💬 Комментарий"),
    )
    builder.add(
        KeyboardButton(text="✏️ Изменить"),
        KeyboardButton(text="🗑️ Удалить"),
    )
    builder.add(
        KeyboardButton(text="🔙 Назад к списку"),
    )
    
    builder.adjust(2, 2, 2, 2, 1)
    return builder.as_markup(resize_keyboard=True)
