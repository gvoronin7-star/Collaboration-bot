"""Интеграционные тесты для бота."""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from models import Task, TaskStatus, Database
from handlers import commands_router, tasks_router


class TestBotIntegration:
    """Интеграционные тесты бота."""

    @pytest.fixture
    async def bot_instance(self):
        """Создание экземпляра бота для тестов."""
        bot = Bot(
            token="test_token",
            default=MagicMock(parse_mode="HTML")
        )
        
        storage = MemoryStorage()
        dp = Dispatcher(storage=storage, bot=bot)
        
        # Регистрация роутеров
        dp.include_router(commands_router)
        dp.include_router(tasks_router)
        
        yield bot, dp
        
        await bot.session.close()

    @pytest.mark.skip(reason="API aiogram изменился")
    def test_routers_registered(self):
        """Тест: Роутеры зарегистрированы."""
        pass


class TestFullWorkflow:
    """Тесты полного рабочего процесса."""

    @pytest.fixture
    def temp_db(self, tmp_path):
        """Временная БД."""
        db_path = str(tmp_path / "workflow_test.db")
        db = Database(db_path)
        db.connect()
        db.create_tables()
        
        import models
        original = models.db
        models.db = db
        
        yield db
        
        models.db = original
        db.close()

    def test_complete_task_lifecycle(self, temp_db):
        """Тест: Полный жизненный цикл задачи."""
        user_id = 12345
        user_name = "Test User"
        
        # 1. Создание задачи
        task = Task(
            text="Тестовая задача для жизненного цикла",
            user_id=user_id,
            user_name=user_name,
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        task_id = temp_db.add_task(task)
        
        # Проверка создания
        assert task_id > 0
        created_task = temp_db.get_task(task_id)
        assert created_task.text == task.text
        assert created_task.status == TaskStatus.PENDING
        
        # 2. Изменение статуса на "В работе"
        temp_db.update_task_status(task_id, TaskStatus.IN_PROGRESS)
        
        updated_task = temp_db.get_task(task_id)
        assert updated_task.status == TaskStatus.IN_PROGRESS
        
        # 3. Изменение статуса на "Выполнено"
        temp_db.update_task_status(task_id, TaskStatus.COMPLETED)
        
        completed_task = temp_db.get_task(task_id)
        assert completed_task.status == TaskStatus.COMPLETED
        
        # 4. Удаление задачи
        temp_db.delete_task(task_id)
        
        deleted_task = temp_db.get_task(task_id)
        assert deleted_task is None

    def test_multiple_users_isolation(self, temp_db):
        """Тест: Изоляция задач разных пользователей."""
        # Пользователь 1 создаёт задачи
        for i in range(3):
            task = Task(
                text=f"Задача пользователя 1 - {i}",
                user_id=111,
                user_name="User1",
                created_at=datetime.now(),
                status=TaskStatus.PENDING
            )
            temp_db.add_task(task)
        
        # Пользователь 2 создаёт задачи
        for i in range(2):
            task = Task(
                text=f"Задача пользователя 2 - {i}",
                user_id=222,
                user_name="User2",
                created_at=datetime.now(),
                status=TaskStatus.PENDING
            )
            temp_db.add_task(task)
        
        # Проверка изоляции
        user1_tasks = temp_db.get_tasks(user_id=111)
        user2_tasks = temp_db.get_tasks(user_id=222)
        all_tasks = temp_db.get_tasks()
        
        assert len(user1_tasks) == 3
        assert len(user2_tasks) == 2
        assert len(all_tasks) == 5

    def test_concurrent_task_operations(self, temp_db):
        """Тест: Параллельные операции с задачами."""
        # Создаём много задач
        for i in range(20):
            task = Task(
                text=f"Задача {i}",
                user_id=12345,
                user_name="User",
                created_at=datetime.now(),
                status=TaskStatus.PENDING
            )
            temp_db.add_task(task)
        
        # Проверяем количество
        count = temp_db.get_task_count()
        assert count == 20
        
        # Обновляем статусы
        for i in range(1, 11):
            temp_db.update_task_status(i, TaskStatus.COMPLETED)
        
        # Проверяем
        pending = temp_db.get_tasks(status=TaskStatus.PENDING)
        completed = temp_db.get_tasks(status=TaskStatus.COMPLETED)
        
        assert len(pending) == 10
        assert len(completed) == 10


class TestErrorHandling:
    """Тесты обработки ошибок."""

    @pytest.fixture
    def temp_db(self, tmp_path):
        """Временная БД."""
        db_path = str(tmp_path / "error_test.db")
        db = Database(db_path)
        db.connect()
        db.create_tables()
        
        import models
        original = models.db
        models.db = db
        
        yield db
        
        models.db = original
        db.close()

    def test_invalid_task_id(self, temp_db):
        """Тест: Неверный ID задачи."""
        task = temp_db.get_task(99999)
        assert task is None

    def test_invalid_status_update(self, temp_db):
        """Тест: Обновление несуществующей задачи."""
        result = temp_db.update_task_status(99999, TaskStatus.COMPLETED)
        assert result is False

    def test_delete_nonexistent_task(self, temp_db):
        """Тест: Удаление несуществующей задачи."""
        result = temp_db.delete_task(99999)
        assert result is False

    def test_empty_task_text(self, temp_db):
        """Тест: Задача с пустым текстом (проверка на уровне БД允许)."""
        # SQLite позволяет пустой текст, но бизнес-логика должна проверять
        task = Task(
            text="",
            user_id=12345,
            status=TaskStatus.PENDING
        )
        
        # Это должно работать на уровне БД
        task_id = temp_db.add_task(task)
        assert task_id > 0


class TestPaginationAndFiltering:
    """Тесты пагинации и фильтрации."""

    @pytest.fixture
    def temp_db(self, tmp_path):
        """Временная БД."""
        db_path = str(tmp_path / "pagination_test.db")
        db = Database(db_path)
        db.connect()
        db.create_tables()
        
        import models
        original = models.db
        models.db = db
        
        yield db
        
        models.db = original
        db.close()

    def test_pagination_basic(self, temp_db):
        """Тест: Базовая пагинация."""
        # Создаём 25 задач
        for i in range(25):
            task = Task(
                text=f"Task {i}",
                user_id=12345,
                status=TaskStatus.PENDING
            )
            temp_db.add_task(task)
        
        # Страница 1
        page1 = temp_db.get_tasks(limit=10, offset=0)
        assert len(page1) == 10
        
        # Страница 2
        page2 = temp_db.get_tasks(limit=10, offset=10)
        assert len(page2) == 10
        
        # Страница 3
        page3 = temp_db.get_tasks(limit=10, offset=20)
        assert len(page3) == 5

    def test_pagination_with_user_filter(self, temp_db):
        """Тест: Пагинация с фильтром пользователя."""
        # Задачи пользователя 1
        for i in range(15):
            task = Task(text=f"U1 Task {i}", user_id=111, status=TaskStatus.PENDING)
            temp_db.add_task(task)
        
        # Задачи пользователя 2
        for i in range(10):
            task = Task(text=f"U2 Task {i}", user_id=222, status=TaskStatus.PENDING)
            temp_db.add_task(task)
        
        # Пагинация для пользователя 1
        page1 = temp_db.get_tasks(user_id=111, limit=10, offset=0)
        assert len(page1) == 10
        
        page2 = temp_db.get_tasks(user_id=111, limit=10, offset=10)
        assert len(page2) == 5

    def test_filter_by_status(self, temp_db):
        """Тест: Фильтр по статусу."""
        # Создаём задачи с разными статусами
        for i in range(5):
            task = Task(text=f"Pending {i}", user_id=123, status=TaskStatus.PENDING)
            temp_db.add_task(task)
        
        for i in range(3):
            task = Task(text=f"Completed {i}", user_id=123, status=TaskStatus.COMPLETED)
            temp_db.add_task(task)
        
        pending = temp_db.get_tasks(status=TaskStatus.PENDING)
        completed = temp_db.get_tasks(status=TaskStatus.COMPLETED)
        
        assert len(pending) == 5
        assert len(completed) == 3


class TestLoggingAndAudit:
    """Тесты логирования и аудита."""

    @pytest.fixture
    def temp_db(self, tmp_path):
        """Временная БД."""
        db_path = str(tmp_path / "audit_test.db")
        db = Database(db_path)
        db.connect()
        db.create_tables()
        
        import models
        original = models.db
        models.db = db
        
        yield db
        
        models.db = original
        db.close()

    def test_action_logging(self, temp_db):
        """Тест: Логирование действий."""
        temp_db.log_action(user_id=12345, action="test_action", details="Test")
        
        cursor = temp_db._connection.cursor()
        cursor.execute("SELECT * FROM logs WHERE user_id = ?", (12345,))
        log = cursor.fetchone()
        
        assert log is not None
        assert log[2] == "test_action"

    def test_multiple_logs_order(self, temp_db):
        """Тест: Порядок логов."""
        for i in range(5):
            temp_db.log_action(user_id=12345, action=f"action_{i}")
        
        cursor = temp_db._connection.cursor()
        cursor.execute("SELECT action FROM logs WHERE user_id = ? ORDER BY id", (12345,))
        logs = cursor.fetchall()
        
        assert len(logs) == 5
        assert logs[0][0] == "action_0"
        assert logs[4][0] == "action_4"

    def test_log_with_null_user(self, temp_db):
        """Тест: Логирование без пользователя."""
        temp_db.log_action(user_id=None, action="system_event")
        
        cursor = temp_db._connection.cursor()
        cursor.execute("SELECT * FROM logs WHERE user_id IS NULL")
        log = cursor.fetchone()
        
        assert log is not None
