"""Расширенные обработчики задач: категории, приоритеты, дедлайны, ответственные."""

import logging
import re
from datetime import datetime, timedelta
from typing import Optional

from aiogram import F, Router, types
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from models import db, Task, TaskStatus, TaskPriority, Category, Topic, Comment
from keyboards import (
    get_main_reply_keyboard,
    get_cancel_keyboard,
    get_main_menu_keyboard,
)
from utils.csv_exporter import format_task_for_message
from utils.categories_manager import (
    get_categories_list, get_or_create_category, create_default_categories,
    get_topics_by_category, create_topic
)
from utils.comments_manager import add_comment_to_task, get_task_comments, format_comments_list
from utils.deadline_predictor import predict_deadline, train_model

logger = logging.getLogger(__name__)

router = Router()

# === Состояния FSM ===

class EditTaskStates(StatesGroup):
    """Состояния для редактирования задачи."""
    waiting_for_task_id = State()
    waiting_for_field = State()
    waiting_for_value = State()


class CategoryStates(StatesGroup):
    """Состояния для работы с категориями."""
    waiting_for_category_name = State()
    waiting_for_topic_name = State()


class CommentStates(StatesGroup):
    """Состояния для добавления комментариев."""
    waiting_for_comment_text = State()


# === Команды для работы с категориями ===

@router.message(Command("category"))
async def cmd_category(message: Message) -> None:
    """Показать список категорий."""
    categories = get_categories_list()
    
    if not categories:
        # Создаём стандартные категории
        count = create_default_categories()
        categories = get_categories_list()
        
        if not categories:
            await message.answer("❌ Категории не найдены.")
            return
        
        await message.answer(f"✅ Создано {count} стандартных категорий.")
    
    text = "<b>📂 Категории:</b>\n\n"
    for cat in categories:
        text += f"• {cat.name}"
        if cat.description:
            text += f" - {cat.description}"
        text += "\n"
    
    await message.answer(text, parse_mode="HTML")


@router.message(Command("addcategory"))
async def cmd_add_category(message: Message, state: FSMContext) -> None:
    """Добавить новую категорию."""
    await message.answer(
        "📂 <b>Новая категория</b>\n\n"
        "Введите название категории:",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(CategoryStates.waiting_for_category_name)


@router.message(StateFilter(CategoryStates.waiting_for_category_name))
async def process_add_category(message: Message, state: FSMContext) -> None:
    """Обработка названия категории."""
    name = message.text.strip()
    
    if len(name) < 2:
        await message.answer("❌ Название слишком короткое. Попробуйте снова:")
        return
    
    category = get_or_create_category(name)
    
    await message.answer(
        f"✅ Категория <b>{category.name}</b> создана!",
        reply_markup=get_main_reply_keyboard(),
        parse_mode="HTML"
    )
    
    await state.clear()
    logger.info(f"Пользователь {message.from_user.id} создал категорию {category.name}")


# === Команды для работы с задачами (расширенные) ===

@router.message(Command("addtask"))
async def cmd_addtask_extended(message: Message, state: FSMContext) -> None:
    """Расширенное добавление задачи с параметрами."""
    await message.answer(
        "📝 <b>Новая задача (расширенная)</b>\n\n"
        "Введите текст задачи:",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(EditTaskStates.waiting_for_text)


@router.message(Command("edit"))
async def cmd_edit_task(message: Message, state: FSMContext) -> None:
    """Редактирование задачи."""
    await message.answer(
        "✏️ <b>Редактирование задачи</b>\n\n"
        "Введите ID задачи:",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(EditTaskStates.waiting_for_task_id)


@router.message(StateFilter(EditTaskStates.waiting_for_task_id))
async def process_edit_task_id(message: Message, state: FSMContext) -> None:
    """Обработка ID задачи для редактирования."""
    task_id = extract_task_id(message.text)
    
    if task_id is None:
        await message.answer("❌ Неверный формат ID. Введите число:")
        return
    
    task = db.get_task(task_id)
    if not task:
        await message.answer(f"❌ Задача #{task_id} не найдена.")
        await state.clear()
        return
    
    # Проверка прав
    if task.user_id != message.from_user.id:
        await message.answer("❌ Вы можете редактировать только свои задачи.")
        await state.clear()
        return
    
    await state.update_data(task_id=task_id)
    
    text = (
        "✏️ <b>Выберите поле для редактирования:</b>\n\n"
        "1. 📝 Текст задачи\n"
        "2. 📂 Категория\n"
        "3. ⚡ Приоритет\n"
        "4. ⏰ Дедлайн\n"
        "5. 👥 Ответственный\n\n"
        "Введите номер поля (1-5):"
    )
    
    await message.answer(text, parse_mode="HTML")
    await state.set_state(EditTaskStates.waiting_for_field)


def extract_task_id(text: str) -> Optional[int]:
    """Извлечение ID задачи из текста."""
    match = re.search(r'\d+', text)
    return int(match.group()) if match else None


@router.message(StateFilter(EditTaskStates.waiting_for_field))
async def process_edit_field(message: Message, state: FSMContext) -> None:
    """Обработка выбора поля для редактирования."""
    field_map = {
        "1": "text",
        "2": "category",
        "3": "priority",
        "4": "deadline",
        "5": "assignee",
    }
    
    choice = message.text.strip()
    field = field_map.get(choice)
    
    if not field:
        await message.answer("❌ Неверный выбор. Введите число от 1 до 5:")
        return
    
    await state.update_data(field=field)
    
    prompts = {
        "text": "Введите новый текст задачи:",
        "category": "Введите название категории:",
        "priority": "Введите приоритет (1-5):\n1 - Низкий\n2 - Обычный\n3 - Высокий\n4 - Срочный\n5 - Критический",
        "deadline": "Введите дедлайн в формате ДД.ММ.ГГГГ или ДД.ММ.ГГГГ ЧЧ:ММ:",
        "assignee": "Введите ID пользователя-ответственного:",
    }
    
    await message.answer(prompts[field], reply_markup=get_cancel_keyboard(), parse_mode="HTML")
    await state.set_state(EditTaskStates.waiting_for_value)


@router.message(StateFilter(EditTaskStates.waiting_for_value))
async def process_edit_value(message: Message, state: FSMContext) -> None:
    """Обработка значения для редактирования."""
    data = await state.get_data()
    task_id = data.get("task_id")
    field = data.get("field")
    
    task = db.get_task(task_id)
    if not task:
        await message.answer("❌ Задача не найдена.")
        await state.clear()
        return
    
    user_id = message.from_user.id
    value = message.text.strip()
    success = False
    
    try:
        if field == "text":
            if len(value) < 3:
                await message.answer("❌ Текст слишком короткий.")
                return
            task.text = value
            success = db.update_task(task)
            
        elif field == "category":
            category = get_or_create_category(value)
            task.category = category.name
            success = db.update_task(task)
            
        elif field == "priority":
            priority = int(value)
            if priority < 1 or priority > 5:
                await message.answer("❌ Приоритет должен быть от 1 до 5.")
                return
            task.priority = priority
            success = db.update_task(task)
            
        elif field == "deadline":
            # Парсинг даты
            deadline = parse_deadline(value)
            if not deadline:
                await message.answer("❌ Неверный формат даты. Используйте ДД.ММ.ГГГГ")
                return
            task.deadline = deadline
            success = db.update_task(task)
            
        elif field == "assignee":
            assignee_id = int(value)
            assignee_name = f"User_{assignee_id}"
            task.assignee_id = assignee_id
            task.assignee_name = assignee_name
            success = db.update_task(task)
        
        if success:
            db.log_action(user_id, "edit_task", f"Задача #{task_id}, поле {field}")
            await message.answer(
                f"✅ Задача #{task_id} обновлена!\n\n{format_task_for_message(task)}",
                reply_markup=get_main_reply_keyboard(),
                parse_mode="HTML"
            )
        else:
            await message.answer("❌ Ошибка при обновлении задачи.")
            
    except ValueError:
        await message.answer("❌ Неверный формат значения.")
        return
    
    await state.clear()


def parse_deadline(text: str) -> Optional[datetime]:
    """Парсинг даты дедлайна из текста."""
    formats = [
        "%d.%m.%Y %H:%M",
        "%d.%m.%Y",
        "%Y-%m-%d",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(text.strip(), fmt)
        except ValueError:
            continue
    
    return None


# === Команды для назначения ответственного ===

@router.message(Command("assign"))
async def cmd_assign(message: Message) -> None:
    """Назначить ответственного за задачу."""
    parts = message.text.split()
    
    if len(parts) < 3:
        await message.answer(
            "👥 <b>Назначение ответственного</b>\n\n"
            "Использование: /assign [id_задачи] [id_пользователя]\n\n"
            "Пример: /assign 123 456",
            parse_mode="HTML"
        )
        return
    
    try:
        task_id = int(parts[1])
        assignee_id = int(parts[2])
    except ValueError:
        await message.answer("❌ Неверный формат ID.")
        return
    
    task = db.get_task(task_id)
    if not task:
        await message.answer(f"❌ Задача #{task_id} не найдена.")
        return
    
    # Проверка прав (только автор может назначить)
    if task.user_id != message.from_user.id:
        await message.answer("❌ Вы можете назначить ответственного только на свои задачи.")
        return
    
    assignee_name = f"User_{assignee_id}"
    success = db.assign_task(task_id, assignee_id, assignee_name)
    
    if success:
        task.assignee_id = assignee_id
        task.assignee_name = assignee_name
        await message.answer(
            f"✅ Ответственный назначен!\n\n{format_task_for_message(task)}",
            parse_mode="HTML"
        )
        db.log_action(message.from_user.id, "assign_task", f"Задача #{task_id}, ответственный {assignee_id}")
    else:
        await message.answer("❌ Ошибка при назначении ответственного.")


# === Команды для дедлайна ===

@router.message(Command("deadline"))
async def cmd_deadline(message: Message) -> None:
    """Установить дедлайн для задачи."""
    parts = message.text.split(maxsplit=2)
    
    if len(parts) < 3:
        await message.answer(
            "⏰ <b>Установка дедлайна</b>\n\n"
            "Использование: /deadline [id_задачи] [дата]\n\n"
            "Примеры:\n"
            "/deadline 123 25.03.2026\n"
            "/deadline 123 25.03.2026 18:00",
            parse_mode="HTML"
        )
        return
    
    try:
        task_id = int(parts[1])
        date_str = parts[2]
    except ValueError:
        await message.answer("❌ Неверный формат ID.")
        return
    
    task = db.get_task(task_id)
    if not task:
        await message.answer(f"❌ Задача #{task_id} не найдена.")
        return
    
    deadline = parse_deadline(date_str)
    if not deadline:
        await message.answer("❌ Неверный формат даты. Используйте ДД.ММ.ГГГГ")
        return
    
    success = db.set_deadline(task_id, deadline)
    
    if success:
        task.deadline = deadline
        await message.answer(
            f"✅ Дедлайн установлен!\n\n{format_task_for_message(task)}",
            parse_mode="HTML"
        )
        db.log_action(message.from_user.id, "set_deadline", f"Задача #{task_id}, дедлайн {deadline}")
    else:
        await message.answer("❌ Ошибка при установке дедлайна.")


@router.message(Command("predict"))
async def cmd_predict_deadline(message: Message) -> None:
    """Предсказать дедлайн на основе истории."""
    # Обучение модели
    train_model()
    
    # Парарсы из сообщения
    parts = message.text.split()
    category = None
    priority = TaskPriority.NORMAL
    
    if len(parts) > 1:
        category = parts[1]
    if len(parts) > 2:
        try:
            priority = int(parts[2])
        except ValueError:
            pass
    
    predicted = predict_deadline(category, priority)
    
    text = (
        f"🔮 <b>Предсказание дедлайна</b>\n\n"
        f"Категория: {category or 'Не указана'}\n"
        f"Приоритет: {TaskPriority.get_display(priority)}\n\n"
        f"⏰ Рекомендуемый дедлайн:\n"
        f"<b>{predicted.strftime('%d.%m.%Y %H:%M')}</b>"
    )
    
    await message.answer(text, parse_mode="HTML")


# === Команды для комментариев ===

@router.message(Command("comment"))
async def cmd_add_comment(message: Message, state: FSMContext) -> None:
    """Добавить комментарий к задаче."""
    parts = message.text.split(maxsplit=1)
    
    if len(parts) < 2:
        await message.answer(
            "💬 <b>Добавление комментария</b>\n\n"
            "Использование: /comment [id_задачи] [текст]\n\n"
            "Пример: /comment 123 Исправлено описание",
            parse_mode="HTML"
        )
        return
    
    try:
        task_id = int(parts[1].split()[0])
        comment_text = parts[1].split(maxsplit=1)[1] if len(parts[1].split()) > 1 else None
    except (ValueError, IndexError):
        await message.answer("❌ Неверный формат. Используйте: /comment <id> <текст>")
        return
    
    if not comment_text:
        await message.answer("❌ Введите текст комментария.")
        return
    
    task = db.get_task(task_id)
    if not task:
        await message.answer(f"❌ Задача #{task_id} не найдена.")
        return
    
    user = message.from_user
    comment = add_comment_to_task(
        task_id=task_id,
        user_id=user.id,
        user_name=user.full_name or user.username or f"User_{user.id}",
        text=comment_text
    )
    
    if comment:
        await message.answer(
            f"✅ Комментарий добавлен к задаче #{task_id}!",
            parse_mode="HTML"
        )
        db.log_action(user.id, "add_comment", f"Задача #{task_id}")
    else:
        await message.answer("❌ Ошибка при добавлении комментария.")


@router.message(Command("comments"))
async def cmd_show_comments(message: Message) -> None:
    """Показать комментарии к задаче."""
    parts = message.text.split()
    
    if len(parts) < 2:
        await message.answer(
            "💬 <b>Просмотр комментариев</b>\n\n"
            "Использование: /comments [id_задачи]\n\n"
            "Пример: /comments 123",
            parse_mode="HTML"
        )
        return
    
    try:
        task_id = int(parts[1])
    except ValueError:
        await message.answer("❌ Неверный формат ID.")
        return
    
    task = db.get_task(task_id)
    if not task:
        await message.answer(f"❌ Задача #{task_id} не найдена.")
        return
    
    comments = get_task_comments(task_id)
    text = f"💬 <b>Комментарии к задаче #{task_id}</b>\n\n"
    text += format_comments_list(comments)
    
    await message.answer(text, parse_mode="HTML")


# === Команды для приоритета ===

@router.message(Command("priority"))
async def cmd_priority(message: Message) -> None:
    """Установить приоритет задачи."""
    parts = message.text.split()
    
    if len(parts) < 3:
        await message.answer(
            "⚡ <b>Установка приоритета</b>\n\n"
            "Использование: /priority [id_задачи] [приоритет]\n\n"
            "Приоритеты:\n"
            "1 - Низкий\n"
            "2 - Обычный\n"
            "3 - Высокий\n"
            "4 - Срочный\n"
            "5 - Критический\n\n"
            "Пример: /priority 123 3",
            parse_mode="HTML"
        )
        return
    
    try:
        task_id = int(parts[1])
        priority = int(parts[2])
    except ValueError:
        await message.answer("❌ Неверный формат.")
        return
    
    if priority < 1 or priority > 5:
        await message.answer("❌ Приоритет должен быть от 1 до 5.")
        return
    
    task = db.get_task(task_id)
    if not task:
        await message.answer(f"❌ Задача #{task_id} не найдена.")
        return
    
    task.priority = priority
    success = db.update_task(task)
    
    if success:
        await message.answer(
            f"✅ Приоритет установлен!\n\n{format_task_for_message(task)}",
            parse_mode="HTML"
        )
        db.log_action(message.from_user.id, "set_priority", f"Задача #{task_id}, приоритет {priority}")
    else:
        await message.answer("❌ Ошибка при установке приоритета.")


# === Команда справки по расширенным функциям ===

@router.message(Command("extended_help"))
async def cmd_extended_help(message: Message) -> None:
    """Справка по расширенным функциям."""
    text = """
<b>📖 Расширенные команды</b>

<b>📂 Категории:</b>
/category - Список категорий
/addcategory - Добавить категорию

<b>✏️ Редактирование:</b>
/edit - Редактировать задачу
/assign <id> <user_id> - Назначить ответственного
/deadline <id> <дата> - Установить дедлайн
/priority <id> <1-5> - Установить приоритет

<b>💬 Комментарии:</b>
/comment <id> <текст> - Добавить комментарий
/comments <id> - Показать комментарии

<b>🔮 Предсказания:</b>
/predict [категория] [приоритет] - Предсказать дедлайн

<b>📊 Экспорт:</b>
/list_csv - Экспорт в CSV
/list_excel - Экспорт в Excel (если установлен openpyxl)
"""
    await message.answer(text, parse_mode="HTML")


# === Экспорт в Excel ===

@router.message(Command("list_excel"))
async def cmd_list_excel(message: Message) -> None:
    """Экспорт задач в Excel файл."""
    user_id = message.from_user.id
    bot = message.bot
    
    try:
        from utils.excel_exporter import export_tasks_to_excel, EXCEL_AVAILABLE
        
        if not EXCEL_AVAILABLE:
            await message.answer(
                "❌ Excel экспорт недоступен.\n"
                "Установите openpyxl: pip install openpyxl",
                parse_mode="HTML"
            )
            return
        
        # Индикация "печатает"
        await bot.send_chat_action(message.chat.id, "typing")
        
        filepath = export_tasks_to_excel()
        
        await message.answer_document(
            types.FSInputFile(filepath),
            caption="📊 <b>Экспорт задач в Excel</b>\n\n"
                    "Все задачи экспортированы в файл с форматированием.",
            parse_mode="HTML"
        )
        
        db.log_action(user_id, "export_excel", "Экспорт задач в Excel")
        logger.info(f"Пользователь {user_id} экспортировал задачи в Excel")
        
    except ImportError:
        await message.answer(
            "❌ Excel экспорт недоступен.\n"
            "Установите openpyxl: pip install openpyxl",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Ошибка экспорта Excel: {e}")
        await message.answer(
            "❌ Ошибка при экспорте в Excel. Попробуйте позже.",
            reply_markup=get_main_reply_keyboard()
        )


@router.message(Command("full_report"))
async def cmd_full_report(message: Message) -> None:
    """Экспорт полного отчёта (задачи + категории + комментарии)."""
    user_id = message.from_user.id
    bot = message.bot
    
    try:
        from utils.excel_exporter import export_full_report_extended_to_excel, EXCEL_AVAILABLE
        
        if not EXCEL_AVAILABLE:
            await message.answer(
                "❌ Экспорт недоступен.\n"
                "Установите openpyxl: pip install openpyxl",
                parse_mode="HTML"
            )
            return
        
        # Индикация "печатает"
        await bot.send_chat_action(message.chat.id, "typing")
        
        filepath = export_full_report_extended_to_excel()
        
        await message.answer_document(
            types.FSInputFile(filepath),
            caption="📊 <b>Полный отчёт</b>\n\n"
                    "Задачи, категории, комментарии и напоминания.",
            parse_mode="HTML"
        )
        
        db.log_action(user_id, "export_full_report", "Экспорт полного отчёта")
        logger.info(f"Пользователь {user_id} экспортировал полный отчёт")
        
    except ImportError:
        await message.answer(
            "❌ Экспорт недоступен. Установите openpyxl",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Ошибка экспорта: {e}")
        await message.answer("❌ Ошибка при экспорте.")
