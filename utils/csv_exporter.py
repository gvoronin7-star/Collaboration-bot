"""Модуль экспорта задач в CSV."""

import csv
from datetime import datetime, date
from pathlib import Path
from typing import Optional

from models import Task, TaskStatus, TaskPriority, db


def get_status_display(status: str) -> str:
    """Получение отображаемого названия статуса.
    
    Args:
        status: Код статуса.
        
    Returns:
        Читаемое название статуса.
    """
    status_map = {
        TaskStatus.NEW: "Новое",
        TaskStatus.PENDING: "В ожидании",
        TaskStatus.IN_PROGRESS: "В работе",
        TaskStatus.COMPLETED: "Выполнено",
        TaskStatus.CANCELLED: "Отменено",
    }
    return status_map.get(status, status)


def get_priority_display(priority: int) -> str:
    """Получение отображаемого названия приоритета.
    
    Args:
        priority: Числовой приоритет.
        
    Returns:
        Читаемое название приоритета.
    """
    return TaskPriority.get_display(priority)


def format_date(dt: Optional[datetime]) -> str:
    """Форматирование даты для CSV.
    
    Args:
        dt: Объект datetime.
        
    Returns:
        Отформатированная строка даты.
    """
    if dt is None:
        return "?"
    if isinstance(dt, date) and not isinstance(dt, datetime):
        return dt.strftime("%d.%m.%Y")
    return dt.strftime("%d.%m.%Y %H:%M")


def export_tasks_to_csv(user_id: Optional[int] = None) -> str:
    """Экспорт задач в CSV файл.
    
    Args:
        user_id: ID пользователя для фильтрации (None - все задачи).
        
    Returns:
        Путь к созданному CSV файлу.
    """
    # Получение задач
    if user_id:
        tasks = db.get_tasks(user_id=user_id)
    else:
        tasks = db.get_all_tasks_for_export()
    
    # Генерация имени файла
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"tasks_export_{timestamp}.csv"
    filepath = Path("exports") / filename
    
    # Создание директории если не существует
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    # Запись в CSV с расширенными полями
    with open(filepath, "w", newline="", encoding="utf-8-sig") as csvfile:
        fieldnames = [
            "ID",
            "Текст задачи",
            "Автор",
            "ID автора",
            "Ответственный",
            "ID ответственного",
            "Категория",
            "Топик",
            "Статус",
            "Приоритет",
            "Дата создания",
            "Дата обновления",
            "Срок выполнения",
            "Оценка (часов)",
        ]
        
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for task in tasks:
            writer.writerow({
                "ID": task.id,
                "Текст задачи": task.text,
                "Автор": task.user_name or "Аноним",
                "ID автора": task.user_id,
                "Ответственный": task.assignee_name or "Не назначен",
                "ID ответственного": task.assignee_id or "",
                "Категория": task.category or "Без категории",
                "Топик": task.topic_id or "",
                "Статус": get_status_display(task.status),
                "Приоритет": get_priority_display(task.priority),
                "Дата создания": format_date(task.created_at),
                "Дата обновления": format_date(task.updated_at),
                "Срок выполнения": format_date(task.deadline),
                "Оценка (часов)": task.estimated_hours or "",
            })
    
    return str(filepath)


def format_task_for_message(task: Task) -> str:
    """Форматирование задачи для отображения в сообщении.
    
    Args:
        task: Задача.
        
    Returns:
        Отформатированная строка задачи.
    """
    status_emoji = {
        TaskStatus.NEW: "🆕",
        TaskStatus.PENDING: "⏳",
        TaskStatus.IN_PROGRESS: "🔄",
        TaskStatus.COMPLETED: "✅",
        TaskStatus.CANCELLED: "❌",
    }.get(task.status, "⏳")
    
    priority_emoji = {
        TaskPriority.LOW: "⬇️",
        TaskPriority.NORMAL: "➡️",
        TaskPriority.HIGH: "⬆️",
        TaskPriority.URGENT: "🔺",
        TaskPriority.CRITICAL: "🔴",
    }.get(task.priority, "➡️")
    
    status_text = get_status_display(task.status)
    priority_text = get_priority_display(task.priority)
    date_str = format_date(task.created_at)
    author = task.user_name or f"ID: {task.user_id}"
    
    lines = [
        f"{status_emoji} <b>Задача #{task.id}</b>",
        f"📝 {task.text}",
        f"👤 Автор: {author}",
        f"📌 Статус: {status_text}",
        f"⚡ Приоритет: {priority_emoji} {priority_text}",
        f"📅 Создана: {date_str}",
    ]
    
    if task.assignee_name:
        lines.append(f"👥 Ответственный: {task.assignee_name}")
    
    if task.category:
        lines.append(f"📂 Категория: {task.category}")
    
    if task.deadline:
        lines.append(f"⏰ Срок: {format_date(task.deadline)}")
    
    if task.estimated_hours:
        lines.append(f"⏱️ Оценка: {task.estimated_hours} ч.")
    
    return "\n".join(lines)


def export_comments_to_csv(task_id: Optional[int] = None) -> str:
    """Экспорт комментариев в CSV файл.
    
    Args:
        task_id: ID задачи для фильтрации (None - все комментарии).
        
    Returns:
        Путь к созданному CSV файлу.
    """
    from models import db as task_db
    
    if task_id:
        comments = task_db.get_comments(task_id)
    else:
        # Получаем все комментарии через все задачи
        all_tasks = task_db.get_all_tasks_for_export()
        comments = []
        for task in all_tasks:
            comments.extend(task_db.get_comments(task.id))
    
    # Генерация имени файла
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"comments_export_{timestamp}.csv"
    filepath = Path("exports") / filename
    
    # Создание директории если не существует
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    # Запись в CSV
    with open(filepath, "w", newline="", encoding="utf-8-sig") as csvfile:
        fieldnames = [
            "ID",
            "ID задачи",
            "Пользователь",
            "ID пользователя",
            "Текст комментария",
            "Дата создания",
        ]
        
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for comment in comments:
            writer.writerow({
                "ID": comment.id,
                "ID задачи": comment.task_id,
                "Пользователь": comment.user_name or "Аноним",
                "ID пользователя": comment.user_id,
                "Текст комментария": comment.text,
                "Дата создания": format_date(comment.created_at),
            })
    
    return str(filepath)


def export_reminders_to_csv() -> str:
    """Экспорт напоминаний в CSV файл.
    
    Returns:
        Путь к созданному CSV файлу.
    """
    from models import db as task_db
    
    reminders = task_db.get_pending_reminders()
    
    # Генерация имени файла
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"reminders_export_{timestamp}.csv"
    filepath = Path("exports") / filename
    
    # Создание директории если не существует
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    # Запись в CSV
    with open(filepath, "w", newline="", encoding="utf-8-sig") as csvfile:
        fieldnames = [
            "ID",
            "ID задачи",
            "Время напоминания",
            "Статус",
            "Дата создания",
        ]
        
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for reminder in reminders:
            writer.writerow({
                "ID": reminder.id,
                "ID задачи": reminder.task_id,
                "Время напоминания": format_date(reminder.remind_at),
                "Статус": "Отправлено" if reminder.is_sent else "Ожидает",
                "Дата создания": format_date(reminder.created_at),
            })
    
    return str(filepath)


def format_tasks_list(tasks: list[Task], title: str = "Список задач") -> str:
    """Форматирование списка задач для отображения.
    
    Args:
        tasks: Список задач.
        title: Заголовок списка.
        
    Returns:
        Отформатированная строка списка задач.
    """
    if not tasks:
        return "📋 Задач не найдено."
    
    status_emoji = {
        TaskStatus.NEW: "🆕",
        TaskStatus.PENDING: "⏳",
        TaskStatus.IN_PROGRESS: "🔄",
        TaskStatus.COMPLETED: "✅",
        TaskStatus.CANCELLED: "❌",
    }
    
    priority_emoji = {
        TaskPriority.LOW: "⬇",
        TaskPriority.NORMAL: "➡",
        TaskPriority.HIGH: "⬆",
        TaskPriority.URGENT: "🔺",
        TaskPriority.CRITICAL: "🔴",
    }
    
    lines = [f"<b>{title}</b>\n"]
    
    for i, task in enumerate(tasks, 1):
        emoji = status_emoji.get(task.status, "⏳")
        priority = priority_emoji.get(task.priority, "➡")
        text_preview = task.text[:45] + "..." if len(task.text) > 45 else task.text
        
        # Дополнительная информация
        extras = []
        if task.category:
            extras.append(f"📂{task.category}")
        if task.assignee_name:
            extras.append(f"👤{task.assignee_name[:8]}")
        
        extra_str = f" ({', '.join(extras)})" if extras else ""
        lines.append(f"{i}. {emoji}{priority} #{task.id} {text_preview}{extra_str}")
    
    return "\n".join(lines)
