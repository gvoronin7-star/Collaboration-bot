"""Воркер для обработки напоминаний."""

import asyncio
import logging
from datetime import datetime
from typing import Optional

from models import db, Reminder, Task
from aiogram import Bot

logger = logging.getLogger(__name__)


class ReminderWorker:
    """Обработчик напоминаний о задачах."""
    
    def __init__(self, bot: Bot, check_interval: int = 60):
        """Инициализация воркера.
        
        Args:
            bot: Экземпляр бота для отправки сообщений.
            check_interval: Интервал проверки напоминаний в секундах.
        """
        self.bot = bot
        self.check_interval = check_interval
        self.running = False
        self._task: Optional[asyncio.Task] = None
    
    async def start(self) -> None:
        """Запуск воркера напоминаний."""
        if self.running:
            logger.warning("ReminderWorker уже запущен")
            return
        
        self.running = True
        self._task = asyncio.create_task(self._run())
        logger.info("ReminderWorker запущен")
    
    async def stop(self) -> None:
        """Остановка воркера напоминаний."""
        if not self.running:
            return
        
        self.running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("ReminderWorker остановлен")
    
    async def _run(self) -> None:
        """Основной цикл воркера."""
        while self.running:
            try:
                await self._check_and_send_reminders()
            except Exception as e:
                logger.error(f"Ошибка при проверке напоминаний: {e}")
            
            await asyncio.sleep(self.check_interval)
    
    async def _check_and_send_reminders(self) -> None:
        """Проверка и отправка напоминаний."""
        reminders = db.get_pending_reminders()
        now = datetime.now()
        
        for reminder in reminders:
            try:
                # Проверяем, не истекло ли время напоминания
                if reminder.remind_at and reminder.remind_at <= now:
                    await self._send_reminder(reminder)
                    db.mark_reminder_sent(reminder.id)
            except Exception as e:
                logger.error(f"Ошибка при отправке напоминания {reminder.id}: {e}")
    
    async def _send_reminder(self, reminder: Reminder) -> None:
        """Отправка напоминания пользователю."""
        task = db.get_task(reminder.task_id)
        if not task:
            logger.warning(f"Задача {reminder.task_id} не найдена для напоминания")
            return
        
        # Формируем сообщение
        message_lines = [
            "🔔 <b>Напоминание о задаче</b>",
            "",
            f"📝 <b>Задача #{task.id}</b>",
            f"{task.text}",
            "",
        ]
        
        if task.deadline:
            deadline_str = task.deadline.strftime("%d.%m.%Y %H:%M")
            message_lines.append(f"⏰ Срок: {deadline_str}")
        
        if task.assignee_name:
            message_lines.append(f"👤 Ответственный: {task.assignee_name}")
        
        message_lines.append("")
        message_lines.append(f"📌 Статус: {task.status}")
        
        message = "\n".join(message_lines)
        
        # Отправляем автору задачи
        if task.user_id:
            try:
                await self.bot.send_message(task.user_id, message)
                logger.info(f"Напоминание отправлено для задачи {task.id}")
            except Exception as e:
                logger.error(f"Не удалось отправить напоминание пользователю {task.user_id}: {e}")
        
        # Также отправляем ответственному, если это другой человек
        if task.assignee_id and task.assignee_id != task.user_id:
            try:
                await self.bot.send_message(task.assignee_id, message)
                logger.info(f"Напоминание отправлено ответственному {task.assignee_id} для задачи {task.id}")
            except Exception as e:
                logger.error(f"Не удалось отправить напоминание ответственному {task.assignee_id}: {e}")
    
    async def send_immediate_reminder(self, task_id: int, message_text: str = "") -> bool:
        """Отправка немедленного напоминания для задачи.
        
        Args:
            task_id: ID задачи.
            message_text: Дополнительный текст сообщения.
            
        Returns:
            True если напоминание отправлено успешно.
        """
        task = db.get_task(task_id)
        if not task:
            return False
        
        message_lines = [
            "🔔 <b>Напоминание</b>",
            "",
            f"📝 <b>Задача #{task.id}</b>",
            f"{task.text}",
        ]
        
        if message_text:
            message_lines.append("")
            message_lines.append(message_text)
        
        if task.deadline:
            message_lines.append(f"⏰ Срок: {task.deadline.strftime('%d.%m.%Y %H:%M')}")
        
        message = "\n".join(message_lines)
        
        # Отправляем ответственному или автору
        recipient_id = task.assignee_id or task.user_id
        if recipient_id:
            try:
                await self.bot.send_message(recipient_id, message)
                return True
            except Exception as e:
                logger.error(f"Ошибка при отправке напоминания: {e}")
        
        return False


# Глобальный экземпляр воркера
_reminder_worker: Optional[ReminderWorker] = None


def get_reminder_worker() -> Optional[ReminderWorker]:
    """Получение глобального экземпляра воркера."""
    return _reminder_worker


def init_reminder_worker(bot: Bot, check_interval: int = 60) -> ReminderWorker:
    """Инициализация глобального воркера напоминаний.
    
    Args:
        bot: Экземпляр бота.
        check_interval: Интервал проверки в секундах.
        
    Returns:
        Экземпляр воркера.
    """
    global _reminder_worker
    _reminder_worker = ReminderWorker(bot, check_interval)
    return _reminder_worker
