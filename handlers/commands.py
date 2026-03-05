"""Обработчики базовых команд бота."""

import logging
from datetime import datetime
from pathlib import Path

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, FSInputFile

from models import db, Task, TaskStatus
from keyboards import get_main_menu_keyboard, get_main_reply_keyboard
from utils import format_tasks_list

logger = logging.getLogger(__name__)

router = Router()

# Путь к приветственной картинке
WELCOME_PICTURE_PATH = Path(__file__).parent.parent / "assets" / "2026-02-09_BOT_WELCOME_PICTURE.jpg"


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """Обработчик команды /start.
    
    Приветствует пользователя и показывает инструкцию.
    """
    user = message.from_user
    
    # Сохранение пользователя в БД
    if user:
        db.add_user(
            user_id=user.id,
            username=user.username or "",
            first_name=user.first_name or "",
            last_name=user.last_name or ""
        )
        
        # Логирование
        db.log_action(
            user_id=user.id,
            action="start",
            details=f"Пользователь {user.first_name} начал работу с ботом"
        )
    
    welcome_text = (
        "👋 <b>Добро пожаловать в бот для управления задачами!</b>\n\n"
        "Я помогу вам организовать командную работу с задачами.\n\n"
        "<b>📋 Основные команды:</b>\n"
        "• /start - Показать это сообщение\n"
        "• /help - Справка\n"
        "• /add - Добавить новую задачу\n"
        "• /list - Все задачи\n"
        "• /tasks - Мои задачи\n"
        "• /done - Отметить выполненной\n"
        "• /delete - Удалить задачу\n"
        "• /list_csv - Экспорт в CSV\n\n"
        "<b>🔧 Расширенные команды:</b>\n"
        "• /category - Список категорий\n"
        "• /addcategory - Добавить категорию\n"
        "• /edit - Редактировать задачу\n"
        "• /assign - Назначить ответственного\n"
        "• /deadline - Установить дедлайн\n"
        "• /priority - Установить приоритет\n"
        "• /comment - Добавить комментарий\n"
        "• /comments - Показать комментарии\n"
        "• /predict - Предсказать дедлайн\n"
        "• /list_excel - Экспорт в Excel\n"
        "• /full_report - Полный отчёт\n"
        "• /extended_help - Справка по расширенным\n\n"
        "Выберите действие из меню или введите команду:"
    )
    
    # Отправка приветственной картинки
    if WELCOME_PICTURE_PATH.exists():
        welcome_photo = FSInputFile(WELCOME_PICTURE_PATH)
        await message.answer_photo(
            photo=welcome_photo,
            caption=welcome_text,
            reply_markup=get_main_reply_keyboard(),
            parse_mode="HTML"
        )
    else:
        await message.answer(
            welcome_text,
            reply_markup=get_main_reply_keyboard(),
            parse_mode="HTML"
        )
    
    logger.info(f"Пользователь {user.id} запустил бота")


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    """Обработчик команды /help.
    
    Показывает справку по использованию бота.
    """
    help_text = (
        "📖 <b>Справка по командам</b>\n\n"
        "<b>📋 Основные команды:</b>\n"
        "• /start - Приветствие и инструкция\n"
        "• /help - Показать эту справку\n"
        "• /add - Добавить новую задачу\n"
        "• /list - Все задачи\n"
        "• /tasks - Мои задачи\n"
        "• /done &lt;id&gt; - Отметить выполненной\n"
        "• /delete - Удалить задачу\n"
        "• /list_csv - Экспорт в CSV\n\n"
        "<b>🔧 Расширенные команды:</b>\n"
        "• /category - Список категорий\n"
        "• /addcategory - Добавить категорию\n"
        "• /edit - Редактировать задачу\n"
        "• /assign - Назначить ответственного\n"
        "• /deadline - Установить дедлайн\n"
        "• /priority - Установить приоритет\n"
        "• /comment - Добавить комментарий\n"
        "• /comments - Показать комментарии\n"
        "• /predict - Предсказать дедлайн\n"
        "• /list_excel - Экспорт в Excel\n"
        "• /full_report - Полный отчёт\n"
        "• /extended_help - Справка по расширенным\n\n"
        "<b>📊 Статусы задач:</b>\n"
        "⏳ В ожидании - задача создана, но не начата\n"
        "🔄 В работе - задача в процессе выполнения\n"
        "✅ Выполнено - задача завершена\n"
        "❌ Отменено - задача отменена\n\n"
        "<b>⭐ Приоритеты:</b>\n"
        "🔴 Высокий | 🟡 Средний | 🟢 Низкий"
    )
    
    await message.answer(help_text, parse_mode="HTML")
    logger.info(f"Пользователь {message.from_user.id} запросил справку")


@router.message(Command("list"))
async def cmd_list(message: Message) -> None:
    """Обработчик команды /list.
    
    Показывает список всех задач.
    """
    user_id = message.from_user.id
    bot = message.bot
    
    # Индикация "печатает"
    await bot.send_chat_action(message.chat.id, "typing")
    
    tasks = db.get_tasks(limit=10)
    total_count = db.get_task_count()
    
    if not tasks:
        await message.answer(
            "📋 Задач пока нет. Создайте первую задачу командой /add",
            reply_markup=get_main_reply_keyboard()
        )
        return
    
    total_pages = (total_count + 9) // 10
    text = format_tasks_list(tasks, f"Все задачи (страница 1/{total_pages})")
    
    await message.answer(
        text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )
    
    db.log_action(user_id, "list_all", f"Просмотр списка задач: {len(tasks)} из {total_count}")
    logger.info(f"Пользователь {user_id} просмотрел список задач")


@router.message(Command("my_tasks"))
async def cmd_my_tasks(message: Message) -> None:
    """Обработчик команды /my_tasks.
    
    Показывает список задач текущего пользователя.
    """
    user_id = message.from_user.id
    bot = message.bot
    
    # Индикация "печатает"
    await bot.send_chat_action(message.chat.id, "typing")
    
    tasks = db.get_tasks(user_id=user_id, limit=10)
    total_count = db.get_task_count(user_id=user_id)
    
    if not tasks:
        await message.answer(
            "📝 У вас пока нет задач. Создайте первую задачу командой /add",
            reply_markup=get_main_reply_keyboard()
        )
        return
    
    total_pages = max(1, (total_count + 9) // 10)
    text = format_tasks_list(tasks, f"Мои задачи (страница 1/{total_pages})")
    
    await message.answer(
        text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )
    
    db.log_action(user_id, "list_my", f"Просмотр своих задач: {len(tasks)} из {total_count}")
    logger.info(f"Пользователь {user_id} просмотрел свои задачи")


@router.message(Command("tasks"))
async def cmd_tasks(message: Message) -> None:
    """Обработчик команды /tasks.
    
    Показывает список задач текущего пользователя (синоним /my_tasks).
    """
    await cmd_my_tasks(message)


@router.message(Command("done"))
async def cmd_done(message: Message) -> None:
    """Обработчик команды /done.
    
    Отмечает задачу выполненной.
    """
    parts = message.text.split()
    
    if len(parts) < 2:
        await message.answer(
            "✅ <b>Отметить задачу выполненной</b>\n\n"
            "Использование: /done [id_задачи]\n\n"
            "Пример: /done 123",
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
    
    # Проверка прав (автор или ответственный может отметить выполненной)
    user_id = message.from_user.id
    if task.user_id != user_id and task.assignee_id != user_id:
        await message.answer("❌ Вы не можете изменить эту задачу.")
        return
    
    # Обновление статуса
    old_status = task.status
    db.update_task_status(task_id, TaskStatus.COMPLETED)
    task.status = TaskStatus.COMPLETED
    
    await message.answer(
        f"✅ Задача #{task_id} отмечена выполненной!\n\n"
        f"<b>Статус:</b> {TaskStatus.get_display(TaskStatus.COMPLETED)}\n"
        f"<b>Было:</b> {TaskStatus.get_display(old_status)}",
        parse_mode="HTML"
    )
    
    db.log_action(user_id, "done_task", f"Задача #{task_id} выполнена")
    logger.info(f"Пользователь {user_id} отметил задачу {task_id} выполненной")
    

# Обработчики для кнопок реплай клавиатуры
@router.message(F.text == "📋 Все задачи")
async def btn_all_tasks(message: Message) -> None:
    """Обработчик кнопки 'Все задачи'."""
    await cmd_list(message)


@router.message(F.text == "📝 Мои задачи")
async def btn_my_tasks(message: Message) -> None:
    """Обработчик кнопки 'Мои задачи'."""
    await cmd_my_tasks(message)


@router.message(F.text == "❓ Помощь")
async def btn_help(message: Message) -> None:
    """Обработчик кнопки 'Помощь'."""
    await cmd_help(message)


# === Главное меню ===
@router.message(F.text == "📋 Задачи ▶")
async def btn_menu_tasks(message: Message) -> None:
    """Обработчик кнопки 'Задачи' в главном меню."""
    from keyboards import get_tasks_menu_keyboard
    await message.answer(
        "📋 <b>Меню задач</b>\n\nВыберите действие:",
        reply_markup=get_tasks_menu_keyboard(),
        parse_mode="HTML"
    )


@router.message(F.text == "📊 Отчёты ▶")
async def btn_menu_reports(message: Message) -> None:
    """Обработчик кнопки 'Отчёты' в главном меню."""
    from keyboards import get_reports_menu_keyboard
    await message.answer(
        "📊 <b>Меню отчётов</b>\n\nВыберите действие:",
        reply_markup=get_reports_menu_keyboard(),
        parse_mode="HTML"
    )
    

@router.message(F.text == "🗂️ Категории ▶")
async def btn_menu_categories(message: Message) -> None:
    """Обработчик кнопки 'Категории' в главном меню."""
    from keyboards import get_categories_menu_keyboard
    await message.answer(
        "🗂️ <b>Меню категорий</b>\n\nВыберите действие:",
        reply_markup=get_categories_menu_keyboard(),
        parse_mode="HTML"
    )
    

@router.message(F.text == "⚙️ Настройки ▶")
async def btn_menu_settings(message: Message) -> None:
    """Обработчик кнопки 'Настройки' в главном меню."""
    from keyboards import get_settings_menu_keyboard
    await message.answer(
        "⚙️ <b>Настройки</b>\n\nВыберите действие:",
        reply_markup=get_settings_menu_keyboard(),
        parse_mode="HTML"
    )


# === Меню задач ===
@router.message(F.text == "➕ Новая задача")
async def btn_new_task(message: Message, state: FSMContext) -> None:
    """Обработчик кнопки 'Новая задача'."""
    from handlers.tasks import cmd_add
    await cmd_add(message, state)


@router.message(F.text == "🔍 Поиск задачи")
async def btn_search_task(message: Message) -> None:
    """Обработчик кнопки 'Поиск задачи'."""
    await message.answer(
        "🔍 <b>Поиск задачи</b>\n\n"
        "Введите ID задачи или текст для поиска:",
        parse_mode="HTML"
    )


@router.message(F.text == "📌 По статусу ▶")
async def btn_filter_by_status(message: Message) -> None:
    """Обработчик кнопки 'По статусу'."""
    from keyboards import get_status_filter_keyboard
    await message.answer(
        "📌 <b>Фильтр по статусу</b>\n\nВыберите статус:",
        reply_markup=get_status_filter_keyboard(),
        parse_mode="HTML"
    )


@router.message(F.text == "⚡ По приоритету ▶")
async def btn_filter_by_priority(message: Message) -> None:
    """Обработчик кнопки 'По приоритету'."""
    from keyboards import get_priority_filter_keyboard
    await message.answer(
        "⚡ <b>Фильтр по приоритету</b>\n\nВыберите приоритет:",
        reply_markup=get_priority_filter_keyboard(),
        parse_mode="HTML"
    )


# === Фильтры по приоритету ===
@router.message(F.text == "🔴 Критический")
async def btn_priority_critical(message: Message) -> None:
    """Обработчик фильтра 'Критический' приоритет."""
    await message.answer(
        "🔴 <b>Критический приоритет</b>\n\n"
        "Для установки критического приоритета:\n"
        "1. Нажмите '✏️ Редактировать'\n"
        "2. Выберите задачу\n"
        "3. Выберите '⚡ Приоритет'\n"
        "4. Введите 1 (Критический)\n\n"
        "Или используйте команду: /priority <id> 1",
        parse_mode="HTML"
    )
    

@router.message(F.text == "🟠 Срочный")
async def btn_priority_urgent(message: Message) -> None:
    """Обработчик фильтра 'Срочный' приоритет."""
    await message.answer(
        "🟠 <b>Срочный приоритет</b>\n\n"
        "Для установки срочного приоритета:\n"
        "1. Нажмите '✏️ Редактировать'\n"
        "2. Выберите задачу\n"
        "3. Выберите '⚡ Приоритет'\n"
        "4. Введите 2 (Срочный)\n\n"
        "Или используйте команду: /priority <id> 2",
        parse_mode="HTML"
    )


@router.message(F.text == "🟡 Высокий")
async def btn_priority_high(message: Message) -> None:
    """Обработчик фильтра 'Высокий' приоритет."""
    await message.answer(
        "🟡 <b>Высокий приоритет</b>\n\n"
        "Для установки высокого приоритета:\n"
        "1. Нажмите '✏️ Редактировать'\n"
        "2. Выберите задачу\n"
        "3. Выберите '⚡ Приоритет'\n"
        "4. Введите 3 (Высокий)\n\n"
        "Или используйте команду: /priority <id> 3",
        parse_mode="HTML"
    )
    

@router.message(F.text == "🟢 Обычный")
async def btn_priority_normal(message: Message) -> None:
    """Обработчик фильтра 'Обычный' приоритет."""
    await message.answer(
        "🟢 <b>Обычный приоритет</b>\n\n"
        "Для установки обычного приоритета:\n"
        "1. Нажмите '✏️ Редактировать'\n"
        "2. Выберите задачу\n"
        "3. Выберите '⚡ Приоритет'\n"
        "4. Введите 4 (Обычный)\n\n"
        "Или используйте команду: /priority <id> 4",
        parse_mode="HTML"
    )


@router.message(F.text == "⚪ Низкий")
async def btn_priority_low(message: Message) -> None:
    """Обработчик фильтра 'Низкий' приоритет."""
    await message.answer(
        "⚪ <b>Низкий приоритет</b>\n\n"
        "Для установки низкого приоритета:\n"
        "1. Нажмите '✏️ Редактировать'\n"
        "2. Выберите задачу\n"
        "3. Выберите '⚡ Приоритет'\n"
        "4. Введите 5 (Низкий)\n\n"
        "Или используйте команду: /priority <id> 5",
        parse_mode="HTML"
    )


@router.message(F.text == "✏️ Редактировать")
async def btn_edit_task(message: Message) -> None:
    """Обработчик кнопки 'Редактировать' - выбор из списка."""
    from keyboards import get_task_selection_keyboard
    
    user_id = message.from_user.id
    tasks = db.get_tasks(user_id=user_id, limit=10)
    
    if not tasks:
        await message.answer("✏️ У вас нет задач для редактирования.")
        return
    
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + 9) // 10)
    
    await message.answer(
        "✏️ <b>Выберите задачу для редактирования:</b>",
        reply_markup=get_task_selection_keyboard(tasks, "edit", 1, total_pages),
        parse_mode="HTML"
    )
    

@router.message(F.text == "🗑️ Удалить")
async def btn_delete_task(message: Message) -> None:
    """Обработчик кнопки 'Удалить' - выбор из списка."""
    from keyboards import get_task_selection_keyboard
    
    user_id = message.from_user.id
    tasks = db.get_tasks(user_id=user_id, limit=10)
    
    if not tasks:
        await message.answer("🗑️ У вас нет задач для удаления.")
        return
    
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + 9) // 10)
    
    await message.answer(
        "🗑️ <b>Выберите задачу для удаления:</b>",
        reply_markup=get_task_selection_keyboard(tasks, "delete", 1, total_pages),
        parse_mode="HTML"
    )


# === Действия над задачей (из task_actions_keyboard) ===
@router.message(F.text == "▶️ В работу")
async def btn_start_work(message: Message) -> None:
    """Обработчик кнопки 'В работу' - выбор задачи."""
    from keyboards import get_task_selection_keyboard
    
    user_id = message.from_user.id
    tasks = db.get_tasks(user_id=user_id, status="pending", limit=10)
    
    if not tasks:
        await message.answer("▶️ У вас нет задач со статусом 'Ожидание' для начала работы.")
        return
    
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + 9) // 10)
    
    await message.answer(
        "▶️ <b>Выберите задачу для начала работы:</b>",
        reply_markup=get_task_selection_keyboard(tasks, "start_work", 1, total_pages),
        parse_mode="HTML"
    )
    

@router.message(F.text == "⏰ Дедлайн")
async def btn_set_deadline(message: Message) -> None:
    """Обработчик кнопки 'Дедлайн' - выбор задачи."""
    from keyboards import get_task_selection_keyboard
    
    user_id = message.from_user.id
    tasks = db.get_tasks(user_id=user_id, limit=10)
    
    if not tasks:
        await message.answer("⏰ У вас нет задач для установки дедлайна.")
        return
    
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + 9) // 10)
    
    await message.answer(
        "⏰ <b>Выберите задачу для установки дедлайна:</b>",
        reply_markup=get_task_selection_keyboard(tasks, "deadline", 1, total_pages),
        parse_mode="HTML"
    )


@router.message(F.text == "⚡ Приоритет")
async def btn_set_priority(message: Message) -> None:
    """Обработчик кнопки 'Приоритет' - выбор задачи."""
    from keyboards import get_task_selection_keyboard
    
    user_id = message.from_user.id
    tasks = db.get_tasks(user_id=user_id, limit=10)
    
    if not tasks:
        await message.answer("⚡ У вас нет задач для установки приоритета.")
        return
    
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + 9) // 10)
    
    await message.answer(
        "⚡ <b>Выберите задачу для установки приоритета:</b>",
        reply_markup=get_task_selection_keyboard(tasks, "priority", 1, total_pages),
        parse_mode="HTML"
    )


@router.message(F.text == "👤 Назначить")
async def btn_assign_task(message: Message) -> None:
    """Обработчик кнопки 'Назначить' - выбор задачи."""
    from keyboards import get_task_selection_keyboard
    
    user_id = message.from_user.id
    tasks = db.get_tasks(user_id=user_id, limit=10)
    
    if not tasks:
        await message.answer("👤 У вас нет задач для назначения ответственного.")
        return
    
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + 9) // 10)
    
    await message.answer(
        "👤 <b>Выберите задачу для назначения ответственного:</b>",
        reply_markup=get_task_selection_keyboard(tasks, "assign", 1, total_pages),
        parse_mode="HTML"
    )


@router.message(F.text == "💬 Комментарий")
async def btn_add_comment(message: Message) -> None:
    """Обработчик кнопки 'Комментарий' - выбор задачи."""
    from keyboards import get_task_selection_keyboard
    
    user_id = message.from_user.id
    tasks = db.get_tasks(user_id=user_id, limit=10)
    
    if not tasks:
        await message.answer("💬 У вас нет задач для добавления комментария.")
        return
    
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + 9) // 10)
    
    await message.answer(
        "💬 <b>Выберите задачу для добавления комментария:</b>",
        reply_markup=get_task_selection_keyboard(tasks, "comment", 1, total_pages),
        parse_mode="HTML"
    )


@router.message(F.text == "✏️ Изменить")
async def btn_change_task(message: Message) -> None:
    """Обработчик кнопки 'Изменить' - выбор задачи."""
    from keyboards import get_task_selection_keyboard
    
    user_id = message.from_user.id
    tasks = db.get_tasks(user_id=user_id, limit=10)
    
    if not tasks:
        await message.answer("✏️ У вас нет задач для изменения.")
        return
    
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + 9) // 10)
    
    await message.answer(
        "✏️ <b>Выберите задачу для изменения:</b>",
        reply_markup=get_task_selection_keyboard(tasks, "edit", 1, total_pages),
        parse_mode="HTML"
    )


@router.message(F.text == "🔙 Назад к списку")
async def btn_back_to_list(message: Message) -> None:
    """Обработчик кнопки 'Назад к списку'."""
    await cmd_list(message)


# === Фильтры по статусу ===
@router.message(F.text == "⏳ Ожидающие")
async def btn_filter_pending(message: Message) -> None:
    """Обработчик фильтра 'Ожидающие'."""
    tasks = db.get_tasks(status="pending", limit=20)
    if not tasks:
        await message.answer("⏳ Нет задач со статусом 'Ожидание'.")
        return
    text = format_tasks_list(tasks, "⏳ Ожидающие задачи")
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "🔄 В работе")
async def btn_filter_in_progress(message: Message) -> None:
    """Обработчик фильтра 'В работе'."""
    tasks = db.get_tasks(status="in_progress", limit=20)
    if not tasks:
        await message.answer("🔄 Нет задач со статусом 'В работе'.")
        return
    text = format_tasks_list(tasks, "🔄 Задачи в работе")
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "✅ Выполненные")
async def btn_filter_completed(message: Message) -> None:
    """Обработчик фильтра 'Выполненные'."""
    tasks = db.get_tasks(status="completed", limit=20)
    if not tasks:
        await message.answer("✅ Нет выполненных задач.")
        return
    text = format_tasks_list(tasks, "✅ Выполненные задачи")
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "❌ Отменённые")
async def btn_filter_cancelled(message: Message) -> None:
    """Обработчик фильтра 'Отменённые'."""
    tasks = db.get_tasks(status="cancelled", limit=20)
    if not tasks:
        await message.answer("❌ Нет отменённых задач.")
        return
    text = format_tasks_list(tasks, "❌ Отменённые задачи")
    await message.answer(text, parse_mode="HTML")


# === Меню отчётов ===
@router.message(F.text == "📄 Экспорт CSV")
async def btn_export_csv(message: Message) -> None:
    """Обработчик кнопки 'Экспорт CSV'."""
    from handlers.tasks import cmd_list_csv
    await cmd_list_csv(message)


@router.message(F.text == "📗 Экспорт Excel")
async def btn_export_excel(message: Message) -> None:
    """Обработчик кнопки 'Экспорт Excel'."""
    from handlers.extended import cmd_list_excel
    await cmd_list_excel(message)


@router.message(F.text == "📊 Полный отчёт")
async def btn_full_report(message: Message) -> None:
    """Обработчик кнопки 'Полный отчёт'."""
    from handlers.extended import cmd_full_report
    await cmd_full_report(message)


@router.message(F.text == "📈 Статистика")
async def btn_statistics(message: Message) -> None:
    """Обработчик кнопки 'Статистика'."""
    bot = message.bot
    
    # Индикация "печатает"
    await bot.send_chat_action(message.chat.id, "typing")
    
    total = db.get_task_count()
    pending = len(db.get_tasks(status="pending", limit=1000))
    in_progress = len(db.get_tasks(status="in_progress", limit=1000))
    completed = len(db.get_tasks(status="completed", limit=1000))
    
    text = (
        "📈 <b>Статистика задач</b>\n\n"
        f"📋 Всего задач: <b>{total}</b>\n"
        f"⏳ Ожидают: {pending}\n"
        f"🔄 В работе: {in_progress}\n"
        f"✅ Выполнено: {completed}\n"
    )
    await message.answer(text, parse_mode="HTML")


# === Меню категорий ===
@router.message(F.text == "📂 Все категории")
async def btn_all_categories(message: Message) -> None:
    """Обработчик кнопки 'Все категории'."""
    from handlers.extended import cmd_category
    await cmd_category(message)


@router.message(F.text == "➕ Добавить категорию")
async def btn_add_category(message: Message, state: FSMContext) -> None:
    """Обработчик кнопки 'Добавить категорию'."""
    from handlers.extended import cmd_add_category
    await cmd_add_category(message, state)


@router.message(F.text == "📝 Редактировать")
async def btn_edit_category(message: Message) -> None:
    """Обработчик кнопки 'Редактировать категорию'."""
    from keyboards import get_task_selection_keyboard
    
    # Показываем все категории для редактирования
    from utils.categories_manager import get_categories_list
    categories = get_categories_list()
    
    if not categories:
        await message.answer("📝 Нет категорий для редактирования.")
        return
    
    text = "📝 <b>Редактирование категорий</b>\n\n"
    text += "Доступные категории:\n"
    for cat in categories:
        text += f"• {cat.name}\n"
    text += "\nВведите название категории, которую хотите отредактировать:"
    
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "🗑️ Удалить")
async def btn_delete_category(message: Message) -> None:
    """Обработчик кнопки 'Удалить категорию'."""
    from utils.categories_manager import get_categories_list
    categories = get_categories_list()
    
    if not categories:
        await message.answer("🗑️ Нет категорий для удаления.")
        return
    
    text = "🗑️ <b>Удаление категорий</b>\n\n"
    text += "Доступные категории:\n"
    for cat in categories:
        text += f"• {cat.name}\n"
    text += "\nВведите название категории, которую хотите удалить:"
    
    await message.answer(text, parse_mode="HTML")


# === Меню настроек ===
@router.message(F.text == "👤 Мой профиль")
async def btn_profile(message: Message) -> None:
    """Обработчик кнопки 'Мой профиль'."""
    user = message.from_user
    text = (
        f"👤 <b>Ваш профиль</b>\n\n"
        f"Имя: {user.first_name or 'Не указано'}\n"
        f"Фамилия: {user.last_name or 'Не указано'}\n"
        f"Username: @{user.username or 'не установлен'}\n"
        f"ID: <code>{user.id}</code>"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "🔔 Уведомления")
async def btn_notifications(message: Message) -> None:
    """Обработчик кнопки 'Уведомления'."""
    await message.answer(
        "🔔 <b>Уведомления</b>\n\n"
        "Настройки уведомлений:\n"
        "• Приближающиеся дедлайны — ВКЛ\n"
        "• Изменение статуса задач — ВКЛ\n"
        "• Новые комментарии — ВКЛ",
        parse_mode="HTML"
    )


@router.message(F.text == "🌐 Язык / Language")
async def btn_language(message: Message) -> None:
    """Обработчик кнопки 'Язык'."""
    await message.answer(
        "🌐 <b>Выбор языка</b>\n\n"
        "Текущий язык: 🇷🇺 Русский\n\n"
        "Доступные языки:\n"
        "• 🇷🇺 Русский\n"
        "• 🇬🇧 English (скоро)",
        parse_mode="HTML"
    )


@router.message(F.text == "ℹ️ О боте")
async def btn_about(message: Message) -> None:
    """Обработчик кнопки 'О боте'."""
    await message.answer(
        "ℹ️ <b>О боте</b>\n\n"
        "Collaboration Bot v1.1.0\n\n"
        "Telegram-бот для командной работы с задачами.\n\n"
        "Создан в рамках обучения Prompt Engineering 3.0",
        parse_mode="HTML"
    )


# === Кнопки навигации ===
@router.message(F.text == "🔙 Назад")
@router.message(F.text == "🔙 Главное меню")
@router.message(F.text == "🔙 К задачам")
async def btn_back_main(message: Message) -> None:
    """Обработчик кнопки 'Назад' в главное меню."""
    await message.answer(
        "🏠 <b>Главное меню</b>\n\nВыберите действие:",
        reply_markup=get_main_reply_keyboard(),
        parse_mode="HTML"
    )


@router.message(F.text == "🔙 К списку")
async def btn_back_list(message: Message) -> None:
    """Обработчик кнопки 'Назад к списку'."""
    await cmd_list(message)


# Callback обработчики
@router.callback_query(F.data == "main_menu")
async def callback_main_menu(callback: CallbackQuery) -> None:
    """Обработчик возврата в главное меню."""
    await callback.message.edit_text(
        "🏠 <b>Главное меню</b>\n\nВыберите действие:",
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "list_all")
async def callback_list_all(callback: CallbackQuery) -> None:
    """Обработчик просмотра всех задач (callback)."""
    user_id = callback.from_user.id
    bot = callback.bot
    
    # Индикация "печатает"
    await bot.send_chat_action(callback.message.chat.id, "typing")
    
    tasks = db.get_tasks(limit=10)
    total_count = db.get_task_count()
    
    if not tasks:
        await callback.message.edit_text(
            "📋 Задач пока нет.",
            reply_markup=get_main_menu_keyboard()
        )
        await callback.answer()
        return
    
    total_pages = max(1, (total_count + 9) // 10)
    text = format_tasks_list(tasks, f"Все задачи (страница 1/{total_pages})")
    
    await callback.message.edit_text(
        text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )
    
    db.log_action(user_id, "list_all_callback", f"Просмотр списка задач")
    await callback.answer()


@router.callback_query(F.data == "list_my")
async def callback_list_my(callback: CallbackQuery) -> None:
    """Обработчик просмотра своих задач (callback)."""
    user_id = callback.from_user.id
    bot = callback.bot
    
    # Индикация "печатает"
    await bot.send_chat_action(callback.message.chat.id, "typing")
    
    tasks = db.get_tasks(user_id=user_id, limit=10)
    total_count = db.get_task_count(user_id=user_id)
    
    if not tasks:
        await callback.message.edit_text(
            "📝 У вас пока нет задач.",
            reply_markup=get_main_menu_keyboard()
        )
        await callback.answer()
        return
    
    total_pages = max(1, (total_count + 9) // 10)
    text = format_tasks_list(tasks, f"Мои задачи (страница 1/{total_pages})")
    
    await callback.message.edit_text(
        text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )
    
    db.log_action(user_id, "list_my_callback", f"Просмотр своих задач")
    await callback.answer()


@router.callback_query(F.data == "help")
async def callback_help(callback: CallbackQuery) -> None:
    """Обработчик справки (callback)."""
    help_text = (
        "📖 <b>Справка</b>\n\n"
        "Используйте команды бота для работы с задачами.\n"
        "Нажмите на задачу для просмотра деталей и изменения статуса."
    )
    
    await callback.message.edit_text(
        help_text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


# === Callback меню задач ===
@router.callback_query(F.data == "menu_tasks")
async def callback_menu_tasks(callback: CallbackQuery) -> None:
    """Обработчик меню задач."""
    from keyboards import get_tasks_menu_keyboard
    await callback.message.edit_text(
        "📋 <b>Меню задач</b>\n\nВыберите действие:",
        reply_markup=get_tasks_menu_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "add_task")
async def callback_add_task(callback: CallbackQuery, state: FSMContext) -> None:
    """Обработчик добавления задачи."""
    from handlers.tasks import cmd_add
    await callback.message.answer(
        "📝 <b>Новая задача</b>\n\nВведите текст задачи:",
        parse_mode="HTML"
    )
    await cmd_add(callback.message, state)
    await callback.answer()


@router.callback_query(F.data == "search_task")
async def callback_search_task(callback: CallbackQuery) -> None:
    """Обработчик поиска задачи."""
    await callback.message.answer(
        "🔍 <b>Поиск задачи</b>\n\nВведите ID задачи:",
        parse_mode="HTML"
    )
    await callback.answer()


# === Callback фильтры ===
@router.callback_query(F.data == "filter_pending")
async def callback_filter_pending(callback: CallbackQuery) -> None:
    """Обработчик фильтра 'Ожидающие'."""
    bot = callback.bot
    await bot.send_chat_action(callback.message.chat.id, "typing")
    
    tasks = db.get_tasks(status="pending", limit=20)
    if not tasks:
        await callback.message.edit_text(
            "⏳ Нет задач со статусом 'Ожидание'.",
            reply_markup=get_tasks_menu_keyboard()
        )
    else:
        text = format_tasks_list(tasks, "⏳ Ожидающие задачи")
        await callback.message.edit_text(text, reply_markup=get_tasks_menu_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "filter_in_progress")
async def callback_filter_in_progress(callback: CallbackQuery) -> None:
    """Обработчик фильтра 'В работе'."""
    bot = callback.bot
    await bot.send_chat_action(callback.message.chat.id, "typing")
    
    tasks = db.get_tasks(status="in_progress", limit=20)
    if not tasks:
        await callback.message.edit_text(
            "🔄 Нет задач со статусом 'В работе'.",
            reply_markup=get_tasks_menu_keyboard()
        )
    else:
        text = format_tasks_list(tasks, "🔄 Задачи в работе")
        await callback.message.edit_text(text, reply_markup=get_tasks_menu_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "filter_completed")
async def callback_filter_completed(callback: CallbackQuery) -> None:
    """Обработчик фильтра 'Выполненные'."""
    bot = callback.bot
    await bot.send_chat_action(callback.message.chat.id, "typing")
    
    tasks = db.get_tasks(status="completed", limit=20)
    if not tasks:
        await callback.message.edit_text(
            "✅ Нет выполненных задач.",
            reply_markup=get_tasks_menu_keyboard()
        )
    else:
        text = format_tasks_list(tasks, "✅ Выполненные задачи")
        await callback.message.edit_text(text, reply_markup=get_tasks_menu_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "filter_cancelled")
async def callback_filter_cancelled(callback: CallbackQuery) -> None:
    """Обработчик фильтра 'Отменённые'."""
    bot = callback.bot
    await bot.send_chat_action(callback.message.chat.id, "typing")
    
    tasks = db.get_tasks(status="cancelled", limit=20)
    if not tasks:
        await callback.message.edit_text(
            "❌ Нет отменённых задач.",
            reply_markup=get_tasks_menu_keyboard()
        )
    else:
        text = format_tasks_list(tasks, "❌ Отменённые задачи")
        await callback.message.edit_text(text, reply_markup=get_tasks_menu_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "edit_task")
async def callback_edit_task(callback: CallbackQuery) -> None:
    """Обработчик редактирования задачи - выбор из списка."""
    from keyboards import get_task_selection_keyboard
    
    user_id = callback.from_user.id
    tasks = db.get_tasks(user_id=user_id, limit=10)
    
    if not tasks:
        await callback.message.edit_text("✏️ У вас нет задач для редактирования.")
        await callback.answer()
        return
    
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + 9) // 10)
    
    await callback.message.edit_text(
        "✏️ <b>Выберите задачу для редактирования:</b>",
        reply_markup=get_task_selection_keyboard(tasks, "edit", 1, total_pages),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "delete_task")
async def callback_delete_task(callback: CallbackQuery) -> None:
    """Обработчик удаления задачи - выбор из списка."""
    from keyboards import get_task_selection_keyboard
    
    user_id = callback.from_user.id
    tasks = db.get_tasks(user_id=user_id, limit=10)
    
    if not tasks:
        await callback.message.edit_text("🗑️ У вас нет задач для удаления.")
        await callback.answer()
        return
    
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + 9) // 10)
    
    await callback.message.edit_text(
        "🗑️ <b>Выберите задачу для удаления:</b>",
        reply_markup=get_task_selection_keyboard(tasks, "delete", 1, total_pages),
        parse_mode="HTML"
    )
    await callback.answer()


# === Callback меню категорий ===
@router.callback_query(F.data == "menu_categories")
async def callback_menu_categories(callback: CallbackQuery) -> None:
    """Обработчик меню категорий."""
    from keyboards import get_categories_menu_keyboard as get_cat_menu
    await callback.message.edit_text(
        "🗂️ <b>Меню категорий</b>\n\nВыберите действие:",
        reply_markup=get_cat_menu(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "list_categories")
async def callback_list_categories(callback: CallbackQuery) -> None:
    """Обработчик списка категорий."""
    from handlers.extended import cmd_category
    await cmd_category(callback.message)
    await callback.answer()


@router.callback_query(F.data == "add_category")
async def callback_add_category(callback: CallbackQuery, state: FSMContext) -> None:
    """Обработчик добавления категории."""
    from handlers.extended import cmd_add_category
    await callback.message.answer(
        "📂 <b>Новая категория</b>\n\nВведите название категории:",
        parse_mode="HTML"
    )
    await cmd_add_category(callback.message, state)
    await callback.answer()


# === Callback экспорт ===
@router.callback_query(F.data == "export_csv")
async def callback_export_csv(callback: CallbackQuery) -> None:
    """Обработчик экспорта CSV."""
    from handlers.tasks import cmd_list_csv
    await cmd_list_csv(callback.message)
    await callback.answer()


@router.callback_query(F.data == "export_excel")
async def callback_export_excel(callback: CallbackQuery) -> None:
    """Обработчик экспорта Excel."""
    from handlers.extended import cmd_list_excel
    await cmd_list_excel(callback.message)
    await callback.answer()


@router.callback_query(F.data == "full_report")
async def callback_full_report(callback: CallbackQuery) -> None:
    """Обработчик полного отчёта."""
    from handlers.extended import cmd_full_report
    await cmd_full_report(callback.message)
    await callback.answer()


# === Обработчики выбора задачи из списка ===
@router.callback_query(F.data.startswith("select_edit_"))
async def callback_select_edit(callback: CallbackQuery) -> None:
    """Обработчик выбора задачи для редактирования."""
    task_id = int(callback.data.split("_")[2])
    task = db.get_task(task_id)
    
    if not task:
        await callback.message.edit_text("❌ Задача не найдена.")
        await callback.answer()
        return
    
    # Проверка прав
    if task.user_id != callback.from_user.id:
        await callback.message.edit_text("❌ Вы можете редактировать только свои задачи.")
        await callback.answer()
        return
    
    from keyboards import get_action_selection_keyboard
    text = f"✏️ <b>Задача #{task.id}</b>\n\n{task.text}\n\nВыберите действие:"
    
    await callback.message.edit_text(
        text,
        reply_markup=get_action_selection_keyboard(task_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("select_delete_"))
async def callback_select_delete(callback: CallbackQuery) -> None:
    """Обработчик выбора задачи для удаления."""
    task_id = int(callback.data.split("_")[2])
    task = db.get_task(task_id)
    
    if not task:
        await callback.message.edit_text("❌ Задача не найдена.")
        await callback.answer()
        return
    
    # Проверка прав
    if task.user_id != callback.from_user.id:
        await callback.message.edit_text("❌ Вы можете удалить только свои задачи.")
        await callback.answer()
        return
    
    from keyboards import get_confirm_delete_keyboard
    await callback.message.edit_text(
        f"🗑️ Вы уверены, что хотите удалить задачу #{task_id}?\n\n{task.text}",
        reply_markup=get_confirm_delete_keyboard(task_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("select_status_"))
async def callback_select_status(callback: CallbackQuery) -> None:
    """Обработчик выбора задачи для изменения статуса."""
    task_id = int(callback.data.split("_")[2])
    task = db.get_task(task_id)
    
    if not task:
        await callback.message.edit_text("❌ Задача не найдена.")
        await callback.answer()
        return
    
    from keyboards import get_status_keyboard
    await callback.message.edit_text(
        f"📊 <b>Задача #{task.id}</b>\n\n{task.text}\n\nВыберите новый статус:",
        reply_markup=get_status_keyboard(task_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("select_assign_"))
async def callback_select_assign(callback: CallbackQuery) -> None:
    """Обработчик выбора задачи для назначения ответственного."""
    task_id = int(callback.data.split("_")[2])
    task = db.get_task(task_id)
    
    if not task:
        await callback.message.edit_text("❌ Задача не найдена.")
        await callback.answer()
        return
    
    await callback.message.edit_text(
        f"👤 <b>Назначение ответственного</b>\n\n"
        f"Задача: #{task.id} - {task.text}\n\n"
        "Введите ID пользователя-ответственного:",
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("select_deadline_"))
async def callback_select_deadline(callback: CallbackQuery) -> None:
    """Обработчик выбора задачи для установки дедлайна."""
    task_id = int(callback.data.split("_")[2])
    task = db.get_task(task_id)
    
    if not task:
        await callback.message.edit_text("❌ Задача не найдена.")
        await callback.answer()
        return
    
    await callback.message.edit_text(
        f"⏰ <b>Установка дедлайна</b>\n\n"
        f"Задача: #{task.id} - {task.text}\n\n"
        "Введите дату в формате ДД.ММ.ГГГГ или ДД.ММ.ГГГГ ЧЧ:ММ:",
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("select_priority_"))
async def callback_select_priority(callback: CallbackQuery) -> None:
    """Обработчик выбора задачи для установки приоритета."""
    task_id = int(callback.data.split("_")[2])
    task = db.get_task(task_id)
    
    if not task:
        await callback.message.edit_text("❌ Задача не найдена.")
        await callback.answer()
        return
    
    await callback.message.edit_text(
        f"⚡ <b>Установка приоритета</b>\n\n"
        f"Задача: #{task.id} - {task.text}\n\n"
        "Выберите приоритет:\n"
        "1 - 🔴 Критический\n"
        "2 - 🟠 Срочный\n"
        "3 - 🟡 Высокий\n"
        "4 - 🟢 Обычный\n"
        "5 - ⚪ Низкий\n\n"
        "Введите число 1-5:",
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("select_comment_"))
async def callback_select_comment(callback: CallbackQuery) -> None:
    """Обработчик выбора задачи для добавления комментария."""
    task_id = int(callback.data.split("_")[2])
    task = db.get_task(task_id)
    
    if not task:
        await callback.message.edit_text("❌ Задача не найдена.")
        await callback.answer()
        return
    
    await callback.message.edit_text(
        f"💬 <b>Добавление комментария</b>\n\n"
        f"Задача: #{task.id} - {task.text}\n\n"
        "Введите текст комментария:",
        parse_mode="HTML"
    )
    await callback.answer()


# === Пагинация при выборе задачи ===
@router.callback_query(F.data.startswith("select_page_"))
async def callback_select_page(callback: CallbackQuery) -> None:
    """Обработчик пагинации при выборе задачи."""
    from keyboards import get_task_selection_keyboard
    
    parts = callback.data.split("_")
    action = parts[2]
    page = int(parts[3])
    
    user_id = callback.from_user.id
    limit = 10
    offset = (page - 1) * limit
    
    tasks = db.get_tasks(user_id=user_id, limit=limit, offset=offset)
    total_count = db.get_task_count(user_id=user_id)
    total_pages = max(1, (total_count + limit - 1) // limit)
    
    action_texts = {
        "edit": "редактирования",
        "delete": "удаления",
        "status": "изменения статуса",
        "assign": "назначения ответственного",
        "deadline": "установки дедлайна",
        "priority": "установки приоритета",
        "comment": "добавления комментария",
    }
    
    await callback.message.edit_text(
        f"✏️ <b>Выберите задачу для {action_texts.get(action, 'действия')}:</b>",
        reply_markup=get_task_selection_keyboard(tasks, action, page, total_pages),
        parse_mode="HTML"
    )
    await callback.answer()


# === Обработчики действий над выбранной задачей ===
@router.callback_query(F.data.startswith("action_edit_"))
async def callback_action_edit(callback: CallbackQuery) -> None:
    """Обработчик действия 'Изменить' для задачи."""
    task_id = int(callback.data.split("_")[2])
    task = db.get_task(task_id)
    
    if not task:
        await callback.message.edit_text("❌ Задача не найдена.")
        await callback.answer()
        return
    
    await callback.message.edit_text(
        f"✏️ <b>Редактирование задачи #{task_id}</b>\n\n"
        f"Текущий текст: {task.text}\n\n"
        "Введите новый текст задачи:",
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("action_status_"))
async def callback_action_status(callback: CallbackQuery) -> None:
    """Обработчик действия 'Статус' для задачи."""
    task_id = int(callback.data.split("_")[2])
    from keyboards import get_status_keyboard
    
    await callback.message.edit_text(
        f"📊 <b>Изменение статуса задачи #{task_id}</b>\n\nВыберите новый статус:",
        reply_markup=get_status_keyboard(task_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("action_assign_"))
async def callback_action_assign(callback: CallbackQuery) -> None:
    """Обработчик действия 'Назначить' для задачи."""
    task_id = int(callback.data.split("_")[2])
    
    await callback.message.edit_text(
        f"👤 <b>Назначение ответственного</b>\n\n"
        f"Задача: #{task_id}\n\n"
        "Введите ID пользователя-ответственного:",
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("action_deadline_"))
async def callback_action_deadline(callback: CallbackQuery) -> None:
    """Обработчик действия 'Дедлайн' для задачи."""
    task_id = int(callback.data.split("_")[2])
    
    await callback.message.edit_text(
        f"⏰ <b>Установка дедлайна</b>\n\n"
        f"Задача: #{task_id}\n\n"
        "Введите дату в формате ДД.ММ.ГГГГ или ДД.ММ.ГГГГ ЧЧ:ММ:",
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("action_priority_"))
async def callback_action_priority(callback: CallbackQuery) -> None:
    """Обработчик действия 'Приоритет' для задачи."""
    task_id = int(callback.data.split("_")[2])
    
    await callback.message.edit_text(
        f"⚡ <b>Установка приоритета</b>\n\n"
        f"Задача: #{task_id}\n\n"
        "Введите приоритет (1-5):\n"
        "1 - 🔴 Критический\n"
        "2 - 🟠 Срочный\n"
        "3 - 🟡 Высокий\n"
        "4 - 🟢 Обычный\n"
        "5 - ⚪ Низкий",
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("action_comment_"))
async def callback_action_comment(callback: CallbackQuery) -> None:
    """Обработчик действия 'Комментарий' для задачи."""
    task_id = int(callback.data.split("_")[2])
    
    await callback.message.edit_text(
        f"💬 <b>Добавление комментария</b>\n\n"
        f"Задача: #{task_id}\n\n"
        "Введите текст комментария:",
        parse_mode="HTML"
    )
    await callback.answer()
