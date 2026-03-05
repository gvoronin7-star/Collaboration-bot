"""Модуль обработчиков команд бота."""

from handlers.commands import router as commands_router
from handlers.tasks import router as tasks_router
from handlers.extended import router as extended_router

__all__ = ["commands_router", "tasks_router", "extended_router"]
