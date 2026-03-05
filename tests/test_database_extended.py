"""Расширенные тесты для модуля работы с задачами."""

import pytest
import os
from datetime import datetime

from models import Task, TaskStatus, Database


class TestDatabase:
    """Тесты для класса Database."""

    @pytest.fixture(autouse=True)
    def setup_database(self, temp_db_path):
        """Настройка БД перед каждым тестом."""
        self.db = Database(temp_db_path)
        self.db.connect()
        self.db.create_tables()
        yield self.db
        self.db.close()

    def test_database_creation(self):
        """Тест: База данных создаётся корректно."""
        assert self.db._connection is not None

    def test_tables_creation(self):
        """Тест: Все таблицы созданы."""
        cursor = self.db._connection.cursor()
        
        tables = ['tasks', 'users', 'logs']
        for table in tables:
            cursor.execute(
                f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'"
            )
            assert cursor.fetchone() is not None, f"Таблица {table} не создана"

    def test_add_task_success(self):
        """Тест: Успешное добавление задачи."""
        task = Task(
            text="Тестовая задача",
            user_id=12345,
            user_name="Test User",
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        
        task_id = self.db.add_task(task)
        
        assert task_id > 0
        # Проверяем, что задача добавлена
        retrieved = self.db.get_task(task_id)
        assert retrieved is not None
        assert retrieved.text == "Тестовая задача"

    def test_add_task_with_minimal_data(self):
        """Тест: Добавление задачи с минимальными данными."""
        task = Task(
            text="Минимум",
            user_id=1,
            status=TaskStatus.PENDING
        )
        
        task_id = self.db.add_task(task)
        
        assert task_id > 0

    def test_add_multiple_tasks(self):
        """Тест: Добавление нескольких задач."""
        for i in range(10):
            task = Task(
                text=f"Задача {i}",
                user_id=12345,
                user_name="Test User",
                created_at=datetime.now(),
                status=TaskStatus.PENDING
            )
            self.db.add_task(task)
        
        count = self.db.get_task_count()
        assert count == 10

    def test_get_task_by_id(self):
        """Тест: Получение задачи по ID."""
        task = Task(
            text="Тестовая задача",
            user_id=12345,
            user_name="Test User",
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        
        task_id = self.db.add_task(task)
        retrieved = self.db.get_task(task_id)
        
        assert retrieved is not None
        assert retrieved.id == task_id
        assert retrieved.text == "Тестовая задача"

    def test_get_nonexistent_task(self):
        """Тест: Получение несуществующей задачи."""
        result = self.db.get_task(99999)
        assert result is None

    def test_get_all_tasks(self):
        """Тест: Получение всех задач."""
        # Добавление задач разных пользователей
        for i in range(5):
            task = Task(
                text=f"Задача {i}",
                user_id=100 + i,
                user_name=f"User{i}",
                created_at=datetime.now(),
                status=TaskStatus.PENDING
            )
            self.db.add_task(task)
        
        tasks = self.db.get_tasks()
        
        assert len(tasks) == 5

    def test_get_tasks_by_user(self):
        """Тест: Получение задач конкретного пользователя."""
        user_id = 12345
        
        # Задачи этого пользователя
        for i in range(3):
            task = Task(
                text=f"Моя задача {i}",
                user_id=user_id,
                user_name="Test User",
                created_at=datetime.now(),
                status=TaskStatus.PENDING
            )
            self.db.add_task(task)
        
        # Задачи другого пользователя
        task = Task(
            text="Чужая задача",
            user_id=99999,
            user_name="Other",
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        self.db.add_task(task)
        
        user_tasks = self.db.get_tasks(user_id=user_id)
        
        assert len(user_tasks) == 3
        for t in user_tasks:
            assert t.user_id == user_id

    def test_get_tasks_by_status(self):
        """Тест: Получение задач по статусу."""
        # Добавление задач с разными статусами
        for i in range(3):
            task = Task(
                text=f"Pending {i}",
                user_id=12345,
                status=TaskStatus.PENDING
            )
            self.db.add_task(task)
        
        task = Task(
            text="Completed",
            user_id=12345,
            status=TaskStatus.COMPLETED
        )
        self.db.add_task(task)
        
        pending_tasks = self.db.get_tasks(status=TaskStatus.PENDING)
        completed_tasks = self.db.get_tasks(status=TaskStatus.COMPLETED)
        
        assert len(pending_tasks) == 3
        assert len(completed_tasks) == 1

    def test_update_task_status(self):
        """Тест: Обновление статуса задачи."""
        task = Task(
            text="Тестовая задача",
            user_id=12345,
            status=TaskStatus.PENDING
        )
        
        task_id = self.db.add_task(task)
        
        # Обновление статуса
        result = self.db.update_task_status(task_id, TaskStatus.COMPLETED)
        
        assert result is True
        
        updated_task = self.db.get_task(task_id)
        assert updated_task.status == TaskStatus.COMPLETED

    def test_update_nonexistent_task_status(self):
        """Тест: Обновление статуса несуществующей задачи."""
        result = self.db.update_task_status(99999, TaskStatus.COMPLETED)
        assert result is False

    def test_delete_task(self):
        """Тест: Удаление задачи."""
        task = Task(
            text="Тестовая задача",
            user_id=12345,
            status=TaskStatus.PENDING
        )
        
        task_id = self.db.add_task(task)
        
        result = self.db.delete_task(task_id)
        
        assert result is True
        assert self.db.get_task(task_id) is None

    def test_delete_nonexistent_task(self):
        """Тест: Удаление несуществующей задачи."""
        result = self.db.delete_task(99999)
        assert result is False

    def test_get_task_count(self):
        """Тест: Подсчёт количества задач."""
        for i in range(5):
            task = Task(text=f"Task {i}", user_id=12345, status=TaskStatus.PENDING)
            self.db.add_task(task)
        
        count = self.db.get_task_count()
        assert count == 5

    def test_get_task_count_by_user(self):
        """Тест: Подсчёт задач пользователя."""
        user_id = 12345
        
        for i in range(3):
            task = Task(text=f"Task {i}", user_id=user_id, status=TaskStatus.PENDING)
            self.db.add_task(task)
        
        task = Task(text="Other", user_id=99999, status=TaskStatus.PENDING)
        self.db.add_task(task)
        
        count = self.db.get_task_count(user_id=user_id)
        assert count == 3

    def test_pagination(self):
        """Тест: Пагинация задач."""
        # Добавление 25 задач
        for i in range(25):
            task = Task(text=f"Task {i}", user_id=12345, status=TaskStatus.PENDING)
            self.db.add_task(task)
        
        # Первая страница
        page1 = self.db.get_tasks(limit=10, offset=0)
        assert len(page1) == 10
        
        # Вторая страница
        page2 = self.db.get_tasks(limit=10, offset=10)
        assert len(page2) == 10
        
        # Третья страница
        page3 = self.db.get_tasks(limit=10, offset=20)
        assert len(page3) == 5


class TestTaskModel:
    """Тесты для модели Task."""

    def test_task_creation(self):
        """Тест: Создание задачи."""
        task = Task(
            id=1,
            text="Тест",
            user_id=12345,
            user_name="User",
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        
        assert task.id == 1
        assert task.text == "Тест"
        assert task.user_id == 12345
        assert task.status == TaskStatus.PENDING

    def test_task_to_dict(self):
        """Тест: Преобразование в словарь."""
        task = Task(
            id=1,
            text="Тест",
            user_id=12345,
            user_name="User",
            created_at=datetime(2026, 2, 27, 12, 0, 0),
            status=TaskStatus.PENDING
        )
        
        task_dict = task.to_dict()
        
        assert task_dict["id"] == 1
        assert task_dict["text"] == "Тест"
        assert task_dict["user_id"] == 12345
        assert task_dict["status"] == "pending"

    def test_task_from_row(self):
        """Тест: Создание из строки БД."""
        row = (1, "Test", 12345, "User", "2026-02-27T12:00:00", "pending")
        
        task = Task.from_row(row)
        
        assert task.id == 1
        assert task.text == "Test"
        assert task.user_id == 12345
        assert task.status == "pending"


class TestTaskStatus:
    """Тесты для констант статусов."""

    def test_all_statuses_defined(self):
        """Тест: Все статусы определены."""
        assert TaskStatus.PENDING == "pending"
        assert TaskStatus.IN_PROGRESS == "in_progress"
        assert TaskStatus.COMPLETED == "completed"
        assert TaskStatus.CANCELLED == "cancelled"

    def test_all_statuses_list(self):
        """Тест: Список всех статусов."""
        expected = ["new", "pending", "in_progress", "completed", "cancelled"]
        assert TaskStatus.ALL_STATUSES == expected


class TestUserManagement:
    """Тесты для управления пользователями."""

    @pytest.fixture(autouse=True)
    def setup_database(self, temp_db_path):
        """Настройка БД."""
        self.db = Database(temp_db_path)
        self.db.connect()
        self.db.create_tables()
        yield self.db
        self.db.close()

    def test_add_user(self):
        """Тест: Добавление пользователя."""
        self.db.add_user(
            user_id=12345,
            username="testuser",
            first_name="Test",
            last_name="User"
        )
        
        # Проверяем через добавление задачи
        task = Task(text="Test", user_id=12345, status=TaskStatus.PENDING)
        self.db.add_task(task)
        
        tasks = self.db.get_tasks(user_id=12345)
        assert len(tasks) == 1

    def test_add_user_twice(self):
        """Тест: Повторное добавление пользователя."""
        self.db.add_user(user_id=12345, username="user1")
        self.db.add_user(user_id=12345, username="user2")
        
        # Не должно вызвать ошибку
        task = Task(text="Test", user_id=12345, status=TaskStatus.PENDING)
        self.db.add_task(task)
        
        tasks = self.db.get_tasks(user_id=12345)
        assert len(tasks) == 1


class TestLogging:
    """Тесты для системы логирования."""

    @pytest.fixture(autouse=True)
    def setup_database(self, temp_db_path):
        """Настройка БД."""
        self.db = Database(temp_db_path)
        self.db.connect()
        self.db.create_tables()
        yield self.db
        self.db.close()

    def test_log_action(self):
        """Тест: Логирование действия."""
        self.db.log_action(
            user_id=12345,
            action="test_action",
            details="Test details"
        )
        
        cursor = self.db._connection.cursor()
        cursor.execute("SELECT * FROM logs WHERE user_id = ?", (12345,))
        log = cursor.fetchone()
        
        assert log is not None
        assert log[2] == "test_action"
        assert log[3] == "Test details"

    def test_log_multiple_actions(self):
        """Тест: Логирование нескольких действий."""
        for i in range(5):
            self.db.log_action(user_id=12345, action=f"action_{i}")
        
        cursor = self.db._connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM logs WHERE user_id = ?", (12345,))
        count = cursor.fetchone()[0]
        
        assert count == 5

    def test_log_without_user(self):
        """Тест: Логирование без указания пользователя."""
        self.db.log_action(user_id=None, action="system_action")
        
        cursor = self.db._connection.cursor()
        cursor.execute("SELECT * FROM logs WHERE user_id IS NULL")
        log = cursor.fetchone()
        
        assert log is not None
        assert log[2] == "system_action"
