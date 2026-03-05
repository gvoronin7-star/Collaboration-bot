"""Утилиты для работы с комментариями и вложениями."""

from typing import Optional
from datetime import datetime

from models import Comment, Attachment, Task, db


# === Комментарии ===

def add_comment_to_task(
    task_id: int,
    user_id: int,
    user_name: str,
    text: str
) -> Optional[Comment]:
    """Добавление комментария к задаче.
    
    Args:
        task_id: ID задачи.
        user_id: ID пользователя.
        user_name: Имя пользователя.
        text: Текст комментария.
        
    Returns:
        Созданный комментарий или None, если задача не найдена.
    """
    # Проверяем существование задачи
    task = db.get_task(task_id)
    if not task:
        return None
    
    comment = Comment(
        task_id=task_id,
        user_id=user_id,
        user_name=user_name,
        text=text,
        created_at=datetime.now()
    )
    comment.id = db.add_comment(comment)
    return comment


def get_task_comments(task_id: int) -> list[Comment]:
    """Получение комментариев к задаче.
    
    Args:
        task_id: ID задачи.
        
    Returns:
        Список комментариев.
    """
    return db.get_comments(task_id)


def delete_comment_by_id(comment_id: int) -> bool:
    """Удаление комментария.
    
    Args:
        comment_id: ID комментария.
        
    Returns:
        True если удалено успешно.
    """
    return db.delete_comment(comment_id)


def format_comments_list(comments: list[Comment]) -> str:
    """Форматирование списка комментариев для отображения.
    
    Args:
        comments: Список комментариев.
        
    Returns:
        Отформатированная строка.
    """
    if not comments:
        return "💬 Комментариев пока нет."
    
    lines = ["<b>💬 Комментарии:</b>\n"]
    
    for i, comment in enumerate(comments, 1):
        date_str = comment.created_at.strftime("%d.%m.%Y %H:%M") if comment.created_at else "?"
        author = comment.user_name or f"ID: {comment.user_id}"
        
        lines.append(f"{i}. {author} ({date_str}):")
        lines.append(f"   {comment.text}")
        lines.append("")
    
    return "\n".join(lines)


# === Вложения ===

def add_attachment_to_task(
    task_id: int,
    file_id: str,
    file_type: str,
    uploaded_by: int,
    file_name: Optional[str] = None
) -> Optional[Attachment]:
    """Добавление вложения к задаче.
    
    Args:
        task_id: ID задачи.
        file_id: ID файла в Telegram.
        file_type: Тип файла (photo, document, voice и т.д.).
        uploaded_by: ID пользователя, загрузившего файл.
        file_name: Имя файла (опционально).
        
    Returns:
        Созданное вложение или None, если задача не найдена.
    """
    task = db.get_task(task_id)
    if not task:
        return None
    
    attachment = Attachment(
        task_id=task_id,
        file_id=file_id,
        file_type=file_type,
        file_name=file_name,
        uploaded_by=uploaded_by,
        uploaded_at=datetime.now()
    )
    attachment.id = db.add_attachment(attachment)
    return attachment


def get_task_attachments(task_id: int) -> list[Attachment]:
    """Получение вложений задачи.
    
    Args:
        task_id: ID задачи.
        
    Returns:
        Список вложений.
    """
    return db.get_attachments(task_id)


def delete_attachment_by_id(attachment_id: int) -> bool:
    """Удаление вложения.
    
    Args:
        attachment_id: ID вложения.
        
    Returns:
        True если удалено успешно.
    """
    return db.delete_attachment(attachment_id)


def format_attachments_list(attachments: list[Attachment]) -> str:
    """Форматирование списка вложений для отображения.
    
    Args:
        attachments: Список вложений.
        
    Returns:
        Отформатированная строка.
    """
    if not attachments:
        return "📎 Вложений пока нет."
    
    emoji_map = {
        "photo": "🖼️",
        "document": "📄",
        "voice": "🎤",
        "video": "🎬",
        "audio": "🎵",
        "sticker": "👾",
    }
    
    lines = ["<b>📎 Вложения:</b>\n"]
    
    for i, attachment in enumerate(attachments, 1):
        emoji = emoji_map.get(attachment.file_type, "📎")
        name = attachment.file_name or f"Файл {i}"
        lines.append(f"{i}. {emoji} {name}")
    
    return "\n".join(lines)


# === Напоминания ===

def add_reminder_to_task(
    task_id: int,
    remind_at: datetime
) -> Optional[Reminder]:
    """Добавление напоминания к задаче.
    
    Args:
        task_id: ID задачи.
        remind_at: Время напоминания.
        
    Returns:
        Созданное напоминание или None, если задача не найдена.
    """
    from models import Reminder as ReminderModel
    
    task = db.get_task(task_id)
    if not task:
        return None
    
    reminder = ReminderModel(
        task_id=task_id,
        remind_at=remind_at,
        is_sent=False,
        created_at=datetime.now()
    )
    reminder.id = db.add_reminder(reminder)
    return reminder


def get_task_reminders(task_id: int) -> list[Reminder]:
    """Получение напоминаний задачи.
    
    Args:
        task_id: ID задачи.
        
    Returns:
        Список напоминаний.
    """
    from models import Reminder as ReminderModel
    
    # Получаем все напоминания и фильтруем по task_id
    all_reminders = db.get_pending_reminders()
    return [r for r in all_reminders if r.task_id == task_id]


def delete_reminder_by_id(reminder_id: int) -> bool:
    """Удаление напоминания.
    
    Args:
        reminder_id: ID напоминания.
        
    Returns:
        True если удалено успешно.
    """
    return db.delete_reminder(reminder_id)


def format_reminders_list(reminders: list[Reminder]) -> str:
    """Форматирование списка напоминаний для отображения.
    
    Args:
        reminders: Список напоминаний.
        
    Returns:
        Отформатированная строка.
    """
    if not reminders:
        return "🔔 Напоминаний нет."
    
    lines = ["<b>🔔 Напоминания:</b>\n"]
    
    for i, reminder in enumerate(reminders, 1):
        if reminder.remind_at:
            date_str = reminder.remind_at.strftime("%d.%m.%Y %H:%M")
            status = "✅ Отправлено" if reminder.is_sent else "⏳ Ожидает"
            lines.append(f"{i}. {date_str} - {status}")
        else:
            lines.append(f"{i}. Без даты")
    
    return "\n".join(lines)
