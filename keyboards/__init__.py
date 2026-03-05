"""Модуль клавиатур."""

from keyboards.inline import (
    get_main_menu_keyboard,
    get_tasks_menu_keyboard,
    get_categories_menu_keyboard,
    get_tasks_keyboard,
    get_task_detail_keyboard,
    get_confirm_delete_keyboard,
    get_status_keyboard,
    get_task_selection_keyboard,
    get_action_selection_keyboard,
)
from keyboards.reply import (
    get_main_reply_keyboard,
    get_tasks_menu_keyboard,
    get_status_filter_keyboard,
    get_priority_filter_keyboard,
    get_reports_menu_keyboard,
    get_categories_menu_keyboard,
    get_settings_menu_keyboard,
    get_task_actions_keyboard,
    get_tasks_reply_keyboard,
    get_cancel_keyboard,
    get_confirm_keyboard,
)

__all__ = [
    # Inline клавиатуры
    "get_main_menu_keyboard",
    "get_tasks_menu_keyboard",
    "get_categories_menu_keyboard",
    "get_tasks_keyboard",
    "get_task_detail_keyboard",
    "get_confirm_delete_keyboard",
    "get_status_keyboard",
    "get_task_selection_keyboard",
    "get_action_selection_keyboard",
    # Reply клавиатуры
    "get_main_reply_keyboard",
    "get_tasks_menu_keyboard",
    "get_status_filter_keyboard",
    "get_priority_filter_keyboard",
    "get_reports_menu_keyboard",
    "get_categories_menu_keyboard",
    "get_settings_menu_keyboard",
    "get_task_actions_keyboard",
    "get_tasks_reply_keyboard",
    "get_cancel_keyboard",
    "get_confirm_keyboard",
]
