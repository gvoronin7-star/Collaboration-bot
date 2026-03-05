"""Тесты для модуля работы с базой данных."""

import pytest
import os
import tempfile
from datetime import datetime

from models import Task, TaskStatus, Database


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


def test_database_connection(temp_db):
    """Тест подключения к базе данных."""
    assert temp_db._connection is not None


def test_create_tables(temp_db):
    """Тест создания таблиц."""
    cursor = temp_db._connection.cursor()
    
    # Проверка существования таблиц
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='tasks'"
    )
    assert cursor.fetchone() is not None
    
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
    )
    assert cursor.fetchone() is not None
    
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='logs'"
    )
    assert cursor.fetchone() is not None


def test_add_task(temp_db):
    """Тест добавления задачи."""
    task = Task(
        text="Тестовая задача",
        user_id=12345,
        user_name="Test User",
        created_at=datetime.now(),
        status=TaskStatus.PENDING
    )
    
    task_id = temp_db.add_task(task)
    
    assert task_id > 0
    # Проверяем, что задача добавлена в БД
    retrieved_task = temp_db.get_task(task_id)
    assert retrieved_task is not None
    assert retrieved_task.text == "Тестовая задача"


def test_get_task(temp_db):
    """Тест получения задачи по ID."""
    task = Task(
        text="Тестовая задача",
        user_id=12345,
        user_name="Test User",
        created_at=datetime.now(),
        status=TaskStatus.PENDING
    )
    
    task_id = temp_db.add_task(task)
    retrieved_task = temp_db.get_task(task_id)
    
    assert retrieved_task is not None
    assert retrieved_task.id == task_id
    assert retrieved_task.text == task.text
    assert retrieved_task.user_id == task.user_id


def test_get_tasks(temp_db):
    """Тест получения списка задач."""
    # Добавление нескольких задач
    for i in range(5):
        task = Task(
            text=f"Задача {i}",
            user_id=12345,
            user_name="Test User",
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        temp_db.add_task(task)
    
    tasks = temp_db.get_tasks()
    
    assert len(tasks) == 5


def test_get_tasks_by_user(temp_db):
    """Тест получения задач конкретного пользователя."""
    user_id = 12345
    
    # Задачи пользователя 1
    for i in range(3):
        task = Task(
            text=f"Задача пользователя 1 - {i}",
            user_id=user_id,
            user_name="User1",
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        temp_db.add_task(task)
    
    # Задачи другого пользователя
    task = Task(
        text="Задача другого пользователя",
        user_id=99999,
        user_name="User2",
        created_at=datetime.now(),
        status=TaskStatus.PENDING
    )
    temp_db.add_task(task)
    
    user_tasks = temp_db.get_tasks(user_id=user_id)
    
    assert len(user_tasks) == 3
    for t in user_tasks:
        assert t.user_id == user_id


def test_update_task_status(temp_db):
    """Тест обновления статуса задачи."""
    task = Task(
        text="Тестовая задача",
        user_id=12345,
        user_name="Test User",
        created_at=datetime.now(),
        status=TaskStatus.PENDING
    )
    
    task_id = temp_db.add_task(task)
    
    # Обновление статуса
    result = temp_db.update_task_status(task_id, TaskStatus.COMPLETED)
    
    assert result is True
    
    updated_task = temp_db.get_task(task_id)
    assert updated_task.status == TaskStatus.COMPLETED


def test_delete_task(temp_db):
    """Тест удаления задачи."""
    task = Task(
        text="Тестовая задача",
        user_id=12345,
        user_name="Test User",
        created_at=datetime.now(),
        status=TaskStatus.PENDING
    )
    
    task_id = temp_db.add_task(task)
    
    # Удаление задачи
    result = temp_db.delete_task(task_id)
    
    assert result is True
    
    # Проверка удаления
    deleted_task = temp_db.get_task(task_id)
    assert deleted_task is None


def test_get_task_count(temp_db):
    """Тест получения количества задач."""
    # Добавление задач
    for i in range(7):
        task = Task(
            text=f"Задача {i}",
            user_id=12345,
            user_name="Test User",
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        temp_db.add_task(task)
    
    count = temp_db.get_task_count()
    assert count == 7
    
    user_count = temp_db.get_task_count(user_id=12345)
    assert user_count == 7


def test_add_user(temp_db):
    """Тест добавления пользователя."""
    temp_db.add_user(
        user_id=12345,
        username="testuser",
        first_name="Test",
        last_name="User"
    )
    
    # Проверка (间接通过 add_task)
    task = Task(
        text="Тестовая задача",
        user_id=12345,
        user_name="Test User",
        created_at=datetime.now(),
        status=TaskStatus.PENDING
    )
    temp_db.add_task(task)
    
    tasks = temp_db.get_tasks(user_id=12345)
    assert len(tasks) == 1


def test_log_action(temp_db):
    """Тест логирования действий."""
    temp_db.log_action(
        user_id=12345,
        action="test_action",
        details="Тестовое действие"
    )
    
    cursor = temp_db._connection.cursor()
    cursor.execute("SELECT * FROM logs WHERE user_id = ?", (12345,))
    log = cursor.fetchone()
    
    assert log is not None
    assert log[2] == "test_action"


def test_task_to_dict(temp_db):
    """Тест преобразования задачи в словарь."""
    task = Task(
        id=1,
        text="Тестовая задача",
        user_id=12345,
        user_name="Test User",
        created_at=datetime.now(),
        status=TaskStatus.PENDING
    )
    
    task_dict = task.to_dict()
    
    assert task_dict["id"] == 1
    assert task_dict["text"] == "Тестовая задача"
    assert task_dict["user_id"] == 12345
    assert task_dict["status"] == TaskStatus.PENDING


def test_task_from_row(temp_db):
    """Тест создания задачи из строки БД."""
    task = Task(
        text="Тестовая задача",
        user_id=12345,
        user_name="Test User",
        created_at=datetime.now(),
        status=TaskStatus.PENDING
    )
    
    task_id = temp_db.add_task(task)
    
    cursor = temp_db._connection.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    
    task_from_row = Task.from_row(row)
    
    assert task_from_row.id == task_id
    assert task_from_row.text == task.text
    assert task_from_row.user_id == task.user_id
