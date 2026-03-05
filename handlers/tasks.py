"""Обработчики команд работы с задачами."""

import logging
import re
from datetime import datetime
from typing import Optional

from aiogram import F, Router, types
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, CallbackQuery

from models import db, Task, TaskStatus
from keyboards import (
    get_main_menu_keyboard,
    get_main_reply_keyboard,
    get_cancel_keyboard,
    get_task_detail_keyboard,
    get_confirm_delete_keyboard,
    get_status_keyboard,
)
from utils import format_task_for_message, export_tasks_to_csv

logger = logging.getLogger(__name__)

router = Router()

# Состояния для добавления задачи
class AddTaskStates(StatesGroup):
    """Состояния FSM для добавления задачи."""
    waiting_for_text = State()


# Состояния для удаления задачи
class DeleteTaskStates(StatesGroup):
    """Состояния FSM для удаления задачи."""
    waiting_for_id = State()


def validate_task_text(text: str) -> tuple[bool, str]:
    """Валидация текста задачи.
    
    Args:
        text: Текст задачи.
        
    Returns:
        Кортеж (валидность, сообщение об ошибке).
    """
    if not text or not text.strip():
        return False, "Текст задачи не может быть пустым."
    
    if len(text.strip()) < 3:
        return False, "Текст задачи слишком короткий (минимум 3 символа)."
    
    if len(text) > 500:
        return False, "Текст задачи слишком длинный (максимум 500 символов)."
    
    return True, ""


def extract_task_id(text: str) -> Optional[int]:
    """Извлечение ID задачи из текста.
    
    Args:
        text: Текст сообщения.
        
    Returns:
        ID задачи или None.
    """
    # Попытка извлечь число из текста
    match = re.search(r'\d+', text)
    if match:
        return int(match.group())
    return None


# Обработчики команд добавления задач
@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext) -> None:
    """Обработчик команды /add.
    
    Начинает процесс добавления новой задачи.
    """
    await message.answer(
        "📝 <b>Новая задача</b>\n\n"
        "Введите текст задачи:",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(AddTaskStates.waiting_for_text)
    logger.info(f"Пользователь {message.from_user.id} начал добавление задачи")


@router.message(F.text == "➕ Добавить")
async def btn_add_task(message: Message, state: FSMContext) -> None:
    """Обработчик кнопки добавления задачи."""
    await cmd_add(message, state)


@router.message(F.text == "Отмена")
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    """Обработчик отмены действия."""
    current_state = await state.get_state()
    
    if current_state is None:
        return
    
    await state.clear()
    await message.answer(
        "❌ Действие отменено.",
        reply_markup=get_main_reply_keyboard()
    )
    logger.info(f"Пользователь {message.from_user.id} отменил действие")
    

@router.message(StateFilter(AddTaskStates.waiting_for_text))
async def process_add_task(message: Message, state: FSMContext) -> None:
    """Обработка текста задачи при добавлении."""
    user = message.from_user
    text = message.text.strip()
    
    # Валидация
    is_valid, error_msg = validate_task_text(text)
    if not is_valid:
        await message.answer(
            f"❌ {error_msg}\nПопробуйте снова:",
            reply_markup=get_cancel_keyboard()
        )
        return

    # Создание задачи
    task = Task(
        text=text,
        user_id=user.id,
        user_name=user.full_name or user.username or f"User_{user.id}",
        created_at=datetime.now(),
        status=TaskStatus.PENDING
    )
    
    task_id = db.add_task(task)
    task.id = task_id
    
    # Логирование
    db.log_action(
        user_id=user.id,
        action="add_task",
        details=f"Создана задача #{task_id}: {text[:50]}"
    )
    
    await message.answer(
        f"✅ <b>Задача добавлена!</b>\n\n{format_task_for_message(task)}",
        reply_markup=get_main_reply_keyboard(),
        parse_mode="HTML"
    )
    
    await state.clear()
    logger.info(f"Пользователь {user.id} создал задачу #{task_id}")


# Обработчики команд удаления задач
@router.message(Command("delete"))
async def cmd_delete(message: Message, state: FSMContext) -> None:
    """Обработчик команды /delete.
    
    Начинает процесс удаления задачи.
    """
    await message.answer(
        "🗑️ <b>Удаление задачи</b>\n\n"
        "Введите ID задачи для удаления:",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(DeleteTaskStates.waiting_for_id)


@router.message(StateFilter(DeleteTaskStates.waiting_for_id))
async def process_delete_task(message: Message, state: FSMContext) -> None:
    """Обработка ID задачи при удалении."""
    user_id = message.from_user.id
    task_id = extract_task_id(message.text)
    
    if task_id is None:
        await message.answer(
            "❌ Неверный формат ID. Введите число:",
            reply_markup=get_cancel_keyboard()
        )
        return

    # Проверка существования задачи
    task = db.get_task(task_id)
    if not task:
        await message.answer(
            f"❌ Задача #{task_id} не найдена.",
            reply_markup=get_main_reply_keyboard()
        )
        await state.clear()
        return

    # Проверка прав на удаление (только автор может удалить)
    if task.user_id != user_id:
        await message.answer(
            "❌ Вы можете удалить только свои задачи.",
            reply_markup=get_main_reply_keyboard()
        )
        await state.clear()
        return
    
    # Удаление задачи
    db.delete_task(task_id)
    
    # Логирование
    db.log_action(
        user_id=user_id,
        action="delete_task",
        details=f"Удалена задача #{task_id}"
    )
    
    await message.answer(
        f"✅ Задача #{task_id} удалена.",
        reply_markup=get_main_reply_keyboard()
    )
    
    await state.clear()
    logger.info(f"Пользователь {user_id} удалил задачу #{task_id}")


# Обработчики callback для задач
@router.callback_query(F.data.startswith("task_"))
async def callback_task_detail(callback: CallbackQuery) -> None:
    """Обработчик просмотра деталей задачи."""
    task_id = int(callback.data.split("_")[1])
    task = db.get_task(task_id)
    
    if not task:
        await callback.message.edit_text(
            "❌ Задача не найдена.",
            reply_markup=get_main_menu_keyboard()
        )
        await callback.answer()
        return
    
    text = format_task_for_message(task)
    
    await callback.message.edit_text(
        text,
        reply_markup=get_task_detail_keyboard(task_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("status_"))
async def callback_change_status(callback: CallbackQuery) -> None:
    """Обработчик изменения статуса задачи."""
    parts = callback.data.split("_")
    task_id = int(parts[1])
    new_status = parts[2]
    
    # Валидация статуса
    if new_status not in TaskStatus.ALL_STATUSES:
        await callback.answer("Неверный статус")
        return
    
    task = db.get_task(task_id)
    if not task:
        await callback.answer("Задача не найдена")
        return
    
    # Обновление статуса
    db.update_task_status(task_id, new_status)
    
    # Логирование
    db.log_action(
        user_id=callback.from_user.id,
        action="change_status",
        details=f"Задача #{task_id} изменён статус на {new_status}"
    )
    
    # Обновление сообщения
    task.status = new_status
    text = format_task_for_message(task)
    
    await callback.message.edit_text(
        text,
        reply_markup=get_task_detail_keyboard(task_id),
        parse_mode="HTML"
    )
    
    await callback.answer(f"Статус изменён на: {new_status}")
    logger.info(f"Пользователь {callback.from_user.id} изменил статус задачи {task_id} на {new_status}")


@router.callback_query(F.data.startswith("delete_"))
async def callback_delete_request(callback: CallbackQuery) -> None:
    """Обработчик запроса на удаление задачи."""
    task_id = int(callback.data.split("_")[1])
    
    task = db.get_task(task_id)
    if not task:
        await callback.message.edit_text(
            "❌ Задача не найдена.",
            reply_markup=get_main_menu_keyboard()
        )
        await callback.answer()
        return
    
    # Проверка прав
    if task.user_id != callback.from_user.id:
        await callback.answer("Вы можете удалить только свои задачи", show_alert=True)
        return
    
    await callback.message.edit_text(
        f"🗑️ Вы уверены, что хотите удалить задачу #{task_id}?",
        reply_markup=get_confirm_delete_keyboard(task_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_delete_"))
async def callback_confirm_delete(callback: CallbackQuery) -> None:
    """Обработчик подтверждения удаления задачи."""
    task_id = int(callback.data.split("_")[2])
    
    task = db.get_task(task_id)
    if not task:
        await callback.message.edit_text(
            "❌ Задача не найдена.",
            reply_markup=get_main_menu_keyboard()
        )
        await callback.answer()
        return
    
    # Проверка прав
    if task.user_id != callback.from_user.id:
        await callback.answer("Вы можете удалить только свои задачи", show_alert=True)
        return
    
    # Удаление
    db.delete_task(task_id)
    
    # Логирование
    db.log_action(
        user_id=callback.from_user.id,
        action="delete_task",
        details=f"Удалена задача #{task_id} через callback"
    )
    
    await callback.message.edit_text(
        f"✅ Задача #{task_id} удалена.",
        reply_markup=get_main_menu_keyboard()
    )
    
    await callback.answer()
    logger.info(f"Пользователь {callback.from_user.id} подтвердил удаление задачи {task_id}")


# Обработчик экспорта в CSV
@router.message(Command("list_csv"))
async def cmd_list_csv(message: Message) -> None:
    """Обработчик команды /list_csv.
    
    Экспортирует задачи в CSV файл.
    """
    user_id = message.from_user.id
    bot = message.bot
    
    try:
        # Индикация "печатает"
        await bot.send_chat_action(message.chat.id, "typing")
        
        # Экспорт задач
        filepath = export_tasks_to_csv()
        
        # Отправка файла
        await message.answer_document(
            types.FSInputFile(filepath),
            caption="📊 <b>Экспорт задач в CSV</b>\n\n"
                    "Все задачи экспортированы в файл.",
            parse_mode="HTML"
        )
        
        # Логирование
        db.log_action(
            user_id=user_id,
            action="export_csv",
            details="Экспорт всех задач в CSV"
        )
        
        logger.info(f"Пользователь {user_id} экспортировал задачи в CSV")
        
    except Exception as e:
        logger.error(f"Ошибка экспорта CSV: {e}")
        await message.answer(
            "❌ Ошибка при экспорте в CSV. Попробуйте позже.",
            reply_markup=get_main_reply_keyboard()
        )


@router.message(F.text == "📊 CSV")
async def btn_export_csv(message: Message) -> None:
    """Обработчик кнопки экспорта в CSV."""
    await cmd_list_csv(message)


# Обработчик пагинации
@router.callback_query(F.data.startswith("page_"))
async def callback_pagination(callback: CallbackQuery) -> None:
    """Обработчик пагинации списка задач."""
    bot = callback.bot
    
    # Индикация "печатает"
    await bot.send_chat_action(callback.message.chat.id, "typing")
    
    parts = callback.data.split("_")
    page = int(parts[1])
    user_id = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else None
    
    limit = 10
    offset = (page - 1) * limit
    
    if user_id:
        tasks = db.get_tasks(user_id=user_id, limit=limit, offset=offset)
        total_count = db.get_task_count(user_id=user_id)
        title = f"Мои задачи (страница {page}/"
    else:
        tasks = db.get_tasks(limit=limit, offset=offset)
        total_count = db.get_task_count()
        title = f"Все задачи (страница {page}/"
    
    total_pages = max(1, (total_count + limit - 1) // limit)
    
    from utils import format_tasks_list
    text = format_tasks_list(tasks, f"{title}{total_pages})")
    
    # Обновление клавиатуры с пагинацией
    from keyboards import get_tasks_keyboard
    keyboard = get_tasks_keyboard(tasks, page, total_pages, user_id or 0)
    
    await callback.message.edit_text(
        text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )
    
    await callback.answer()
