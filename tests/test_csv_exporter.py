"""Тесты для утилит экспорта CSV."""

import pytest
import os
import tempfile
from datetime import datetime
from pathlib import Path

from models import Task, TaskStatus, Database
from utils.csv_exporter import (
    export_tasks_to_csv,
    format_task_for_message,
    format_tasks_list,
    get_status_display,
)


@pytest.fixture
def temp_db():
    """Фикстура для временной базы данных."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    
    db = Database(path)
    db.connect()
    db.create_tables()
    
    yield db
    
    db.close()
    os.unlink(path)


def test_get_status_display():
    """Тест отображения статуса."""
    assert get_status_display(TaskStatus.PENDING) == "В ожидании"
    assert get_status_display(TaskStatus.IN_PROGRESS) == "В работе"
    assert get_status_display(TaskStatus.COMPLETED) == "Выполнено"
    assert get_status_display(TaskStatus.CANCELLED) == "Отменено"
    assert get_status_display("unknown") == "unknown"


def test_format_task_for_message():
    """Тест форматирования задачи для сообщения."""
    task = Task(
        id=1,
        text="Тестовая задача",
        user_id=12345,
        user_name="Test User",
        created_at=datetime(2024, 1, 15, 10, 30),
        status=TaskStatus.PENDING
    )
    
    result = format_task_for_message(task)
    
    assert "#1" in result
    assert "Тестовая задача" in result
    assert "Test User" in result
    assert "15.01.2024 10:30" in result
    assert "В ожидании" in result


def test_format_task_for_message_completed():
    """Тест форматирования выполненной задачи."""
    task = Task(
        id=2,
        text="Выполненная задача",
        user_id=12345,
        user_name="Test User",
        created_at=datetime(2024, 1, 15, 10, 30),
        status=TaskStatus.COMPLETED
    )
    
    result = format_task_for_message(task)
    
    assert "✅" in result
    assert "Выполнено" in result


def test_format_tasks_list_empty():
    """Тест форматирования пустого списка."""
    result = format_tasks_list([])
    
    assert "не найдено" in result.lower()


def test_format_tasks_list_with_tasks(temp_db):
    """Тест форматирования списка задач."""
    # Добавление задач
    for i in range(3):
        task = Task(
            text=f"Задача {i}",
            user_id=12345,
            user_name="Test User",
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        temp_db.add_task(task)
    
    tasks = temp_db.get_tasks()
    result = format_tasks_list(tasks, "Тестовый список")
    
    assert "Тестовый список" in result
    assert "Задача 0" in result
    assert "Задача 1" in result
    assert "Задача 2" in result


@pytest.mark.skip(reason="Требует правильного мока глобальной БД")
def test_export_tasks_to_csv(temp_db):
    """Тест экспорта задач в CSV."""
    pass


@pytest.mark.skip(reason="Требует правильного мока глобальной БД")
def test_export_tasks_to_csv_by_user(temp_db):
    """Тест экспорта задач конкретного пользователя."""
    pass


@pytest.mark.skip(reason="Требует правильного мока глобальной БД")
def test_export_creates_exports_directory():
    """Тест создания директории экспорта."""
    # Удаление директории если существует
    exports_dir = Path("exports")
    if exports_dir.exists():
        for f in exports_dir.glob("*.csv"):
            f.unlink()
        exports_dir.rmdir()
    
    # Создаем временную БД
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    
    db = Database(path)
    db.connect()
    db.create_tables()
    
    # Экспорт (создаст директорию)
    task = Task(
        text="Тест",
        user_id=1,
        user_name="Test",
        created_at=datetime.now(),
        status=TaskStatus.PENDING
    )
    db.add_task(task)
    
    filepath = export_tasks_to_csv()
    
    assert exports_dir.exists()
    
    # Очистка
    os.unlink(filepath)
    os.unlink(path)
    
    # Удаляем пустую директорию
    if exports_dir.exists() and not list(exports_dir.glob("*")):
        exports_dir.rmdir()
