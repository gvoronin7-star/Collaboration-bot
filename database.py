"""Модуль работы с базой данных."""

from models import db


async def init_database() -> None:
    """Инициализация базы данных.
    
    Создает таблицы при первом запуске.
    """
    db.connect()
    db.create_tables()


async def close_database() -> None:
    """Закрытие соединения с базой данных."""
    db.close()
