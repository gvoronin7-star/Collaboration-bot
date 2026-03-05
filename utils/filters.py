"""Кастомные фильтры для бота."""

from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery


class IsAdminFilter(BaseFilter):
    """Фильтр для проверки администратора.
    
    В данной реализации используется простая проверка
    по списку ID администраторов.
    """
    
    def __init__(self, admin_ids: list[int] | None = None):
        """Инициализация фильтра.
        
        Args:
            admin_ids: Список ID администраторов.
        """
        self.admin_ids = admin_ids or []
    
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        """Проверка является ли пользователь администратором.
        
        Args:
            event: Событие сообщения или callback.
            
        Returns:
            True если пользователь администратор.
        """
        user_id = event.from_user.id
        return user_id in self.admin_ids


class TextLengthFilter(BaseFilter):
    """Фильтр для проверки длины текста."""
    
    def __init__(self, min_length: int = 1, max_length: int = 500):
        """Инициализация фильтра.
        
        Args:
            min_length: Минимальная длина текста.
            max_length: Максимальная длина текста.
        """
        self.min_length = min_length
        self.max_length = max_length
    
    async def __call__(self, message: Message) -> bool:
        """Проверка длины текста сообщения.
        
        Args:
            message: Сообщение.
            
        Returns:
            True если длина текста в допустимых пределах.
        """
        if not message.text:
            return False
        
        text_length = len(message.text.strip())
        return self.min_length <= text_length <= self.max_length


class TaskStatusFilter(BaseFilter):
    """Фильтр для валидации статуса задачи."""
    
    VALID_STATUSES = ["pending", "in_progress", "completed", "cancelled"]
    
    def __init__(self, status: str):
        """Инициализация фильтра.
        
        Args:
            status: Статус для проверки.
        """
        self.status = status
    
    async def __call__(self, callback: CallbackQuery) -> bool:
        """Проверка статуса в callback данных.
        
        Args:
            callback: Callback запрос.
            
        Returns:
            True если статус валиден.
        """
        if not callback.data:
            return False
        
        return self.status in self.VALID_STATUSES


class TaskActionFilter(BaseFilter):
    """Фильтр для определения типа действия с задачей."""
    
    def __init__(self, action: str):
        """Инициализация фильтра.
        
        Args:
            action: Действие (status, delete, task).
        """
        self.action = action
    
    async def __call__(self, callback: CallbackQuery) -> bool:
        """Проверка типа действия.
        
        Args:
            callback: Callback запрос.
            
        Returns:
            True если действие соответствует ожидаемому.
        """
        if not callback.data:
            return False
        
        return callback.data.startswith(f"{self.action}_")
