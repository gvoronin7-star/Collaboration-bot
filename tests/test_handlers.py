"""Тесты для обработчиков команд бота."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State

from handlers.commands import cmd_start, cmd_help, cmd_list, cmd_my_tasks
from handlers.tasks import (
    validate_task_text,
    extract_task_id,
    process_add_task,
    process_delete_task,
    cmd_add,
    cmd_delete,
)
from models import Task, TaskStatus, Database


class MockMessage:
    """Mock объекта Message для тестирования."""
    
    def __init__(self, user_id=12345, username="testuser", text="/start"):
        self.from_user = MagicMock()
        self.from_user.id = user_id
        self.from_user.username = username
        self.from_user.first_name = "Test"
        self.from_user.last_name = "User"
        self.from_user.full_name = "Test User"
        
        self.text = text
        self.chat = MagicMock()
        self.chat.id = user_id
        self.bot = MagicMock()
        self.bot.send_chat_action = AsyncMock()
        self.answer = AsyncMock()
        self.answer_photo = AsyncMock()


class MockCallback:
    """Mock объекта CallbackQuery для тестирования."""
    
    def __init__(self, user_id=12345, data="main_menu"):
        self.from_user = MagicMock()
        self.from_user.id = user_id
        
        self.data = data
        self.message = MagicMock()
        self.message.edit_text = AsyncMock()
        self.answer = AsyncMock()


class TestValidateTaskText:
    """Тесты для функции валидации текста задачи."""

    def test_valid_text(self):
        """Тест: Валидный текст задачи."""
        is_valid, error = validate_task_text("Тестовая задача")
        assert is_valid is True
        assert error == ""

    def test_empty_text(self):
        """Тест: Пустой текст."""
        is_valid, error = validate_task_text("")
        assert is_valid is False
        assert "пустым" in error.lower()

    def test_whitespace_only(self):
        """Тест: Только пробелы."""
        is_valid, error = validate_task_text("   ")
        assert is_valid is False

    def test_short_text(self):
        """Тест: Слишком короткий текст."""
        is_valid, error = validate_task_text("Аб")
        assert is_valid is False
        assert "короткий" in error.lower()

    def test_long_text(self):
        """Тест: Слишком длинный текст."""
        long_text = "А" * 501
        is_valid, error = validate_task_text(long_text)
        assert is_valid is False
        assert "длинный" in error.lower()

    def test_minimum_valid_length(self):
        """Тест: Минимальная допустимая длина."""
        is_valid, error = validate_task_text("ABC")
        assert is_valid is True

    def test_maximum_valid_length(self):
        """Тест: Максимальная допустимая длина."""
        text = "А" * 500
        is_valid, error = validate_task_text(text)
        assert is_valid is True


class TestExtractTaskId:
    """Тесты для функции извлечения ID задачи."""

    def test_simple_number(self):
        """Тест: Простое число."""
        assert extract_task_id("123") == 123

    def test_number_with_text(self):
        """Тест: Число с текстом."""
        assert extract_task_id("Задача #456") == 456

    def test_no_number(self):
        """Тест: Нет числа в тексте."""
        assert extract_task_id("просто текст") is None

    def test_first_number(self):
        """Тест: Извлечение первого числа."""
        assert extract_task_id("12 и 34") == 12


class TestCmdStart:
    """Тесты для команды /start."""

    @pytest.fixture
    def mock_db(self):
        """Мок базы данных."""
        with patch('handlers.commands.db') as mock:
            yield mock

    @pytest.mark.asyncio
    async def test_start_command(self, mock_db):
        """Тест: Выполнение команды /start."""
        message = MockMessage()
        
        await cmd_start(message)
        
        # Проверяем, что пользователь сохранён
        mock_db.add_user.assert_called_once()
        
        # Проверяем, что отправлено сообщение
        assert message.answer.called or message.answer_photo.called

    @pytest.mark.asyncio
    async def test_start_logs_action(self, mock_db):
        """Тест: Логирование при /start."""
        message = MockMessage()
        
        await cmd_start(message)
        
        mock_db.log_action.assert_called()


class TestCmdHelp:
    """Тесты для команды /help."""

    @pytest.mark.asyncio
    async def test_help_command(self):
        """Тест: Выполнение команды /help."""
        message = MockMessage(text="/help")
        
        await cmd_help(message)
        
        assert message.answer.called
        call_args = message.answer.call_args
        assert "справка" in call_args[1].get("text", "").lower() or "help" in call_args[0][0].lower()


class TestCmdList:
    """Тесты для команды /list."""

    @pytest.fixture
    def mock_db(self):
        """Мок базы данных."""
        with patch('handlers.commands.db') as mock:
            yield mock

    @pytest.mark.asyncio
    async def test_list_empty(self, mock_db):
        """Тест: Пустой список задач."""
        mock_db.get_tasks.return_value = []
        mock_db.get_task_count.return_value = 0
        
        message = MockMessage(text="/list")
        
        await cmd_list(message)
        
        assert message.answer.called

    @pytest.mark.asyncio
    async def test_list_with_tasks(self, mock_db):
        """Тест: Список с задачами."""
        mock_db.get_tasks.return_value = [
            Task(id=1, text="Task 1", user_id=12345, status=TaskStatus.PENDING)
        ]
        mock_db.get_task_count.return_value = 1
        
        message = MockMessage(text="/list")
        
        await cmd_list(message)
        
        assert message.answer.called


class TestCmdMyTasks:
    """Тесты для команды /my_tasks."""

    @pytest.fixture
    def mock_db(self):
        """Мок базы данных."""
        with patch('handlers.commands.db') as mock:
            yield mock

    @pytest.mark.asyncio
    async def test_my_tasks_empty(self, mock_db):
        """Тест: Нет своих задач."""
        mock_db.get_tasks.return_value = []
        mock_db.get_task_count.return_value = 0
        
        message = MockMessage(text="/my_tasks")
        
        await cmd_my_tasks(message)
        
        assert message.answer.called


class TestCmdAdd:
    """Тесты для команды /add."""

    @pytest.fixture
    def mock_state(self):
        """Мок состояния FSM."""
        state = AsyncMock(spec=FSMContext)
        state.set_state = AsyncMock()
        return state

    @pytest.mark.asyncio
    async def test_add_command(self, mock_state):
        """Тест: Запуск команды добавления."""
        message = MockMessage(text="/add")
        
        await cmd_add(message, mock_state)
        
        assert message.answer.called
        mock_state.set_state.assert_called_once()


class TestCmdDelete:
    """Тест для команды /delete."""

    @pytest.fixture
    def mock_state(self):
        """Мок состояния FSM."""
        state = AsyncMock(spec=FSMContext)
        state.set_state = AsyncMock()
        return state

    @pytest.mark.asyncio
    async def test_delete_command(self, mock_state):
        """Тест: Запуск команды удаления."""
        message = MockMessage(text="/delete")
        
        await cmd_delete(message, mock_state)
        
        assert message.answer.called
        mock_state.set_state.assert_called_once()


class TestProcessAddTask:
    """Тесты для обработки добавления задачи."""

    @pytest.fixture
    def mock_state(self):
        """Мок состояния FSM."""
        state = AsyncMock(spec=FSMContext)
        state.set_state = AsyncMock()
        state.clear = AsyncMock()
        return state

    @pytest.fixture
    def mock_db(self):
        """Мок базы данных."""
        with patch('handlers.tasks.db') as mock:
            mock.add_task.return_value = 1
            yield mock

    @pytest.mark.asyncio
    async def test_process_valid_task(self, mock_db, mock_state):
        """Тест: Добавление валидной задачи."""
        message = MockMessage(text="Новая задача")
        
        await process_add_task(message, mock_state)
        
        mock_db.add_task.assert_called_once()
        mock_state.clear.assert_called_once()

    @pytest.mark.asyncio
    async def test_process_invalid_task(self, mock_db, mock_state):
        """Тест: Добавление невалидной задачи."""
        message = MockMessage(text="Аб")  # слишком коротко
        
        await process_add_task(message, mock_state)
        
        mock_db.add_task.assert_not_called()
        mock_state.clear.assert_not_called()


class TestProcessDeleteTask:
    """Тесты для обработки удаления задачи."""

    @pytest.fixture
    def mock_state(self):
        """Мок состояния FSM."""
        state = AsyncMock(spec=FSMContext)
        state.clear = AsyncMock()
        return state

    @pytest.fixture
    def mock_db(self):
        """Мок базы данных."""
        with patch('handlers.tasks.db') as mock:
            yield mock

    @pytest.mark.asyncio
    async def test_delete_own_task(self, mock_db, mock_state):
        """Тест: Удаление своей задачи."""
        mock_db.get_task.return_value = Task(
            id=1, text="Test", user_id=12345, status=TaskStatus.PENDING
        )
        
        message = MockMessage(user_id=12345, text="1")
        
        await process_delete_task(message, mock_state)
        
        mock_db.delete_task.assert_called_once_with(1)
        mock_state.clear.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_others_task(self, mock_db, mock_state):
        """Тест: Попытка удалить чужую задачу."""
        mock_db.get_task.return_value = Task(
            id=1, text="Test", user_id=99999, status=TaskStatus.PENDING
        )
        
        message = MockMessage(user_id=12345, text="1")
        
        await process_delete_task(message, mock_state)
        
        mock_db.delete_task.assert_not_called()
        mock_state.clear.assert_called_once()


class TestButtonHandlers:
    """Тесты для обработчиков кнопок."""

    @pytest.fixture
    def mock_db(self):
        """Мок базы данных."""
        with patch('handlers.commands.db') as mock:
            mock.get_tasks.return_value = []
            mock.get_task_count.return_value = 0
            yield mock

    @pytest.mark.asyncio
    async def test_all_tasks_button(self, mock_db):
        """Тест кнопки 'Все задачи'."""
        from handlers.commands import btn_all_tasks
        
        message = MockMessage(text="📋 Все задачи")
        
        await btn_all_tasks(message)
        
        assert message.answer.called

    @pytest.mark.asyncio
    async def test_my_tasks_button(self, mock_db):
        """Тест кнопки 'Мои задачи'."""
        from handlers.commands import btn_my_tasks
        
        message = MockMessage(text="📝 Мои задачи")
        
        await btn_my_tasks(message)
        
        assert message.answer.called

    @pytest.mark.asyncio
    async def test_help_button(self):
        """Тест кнопки 'Помощь'."""
        from handlers.commands import btn_help
        
        message = MockMessage(text="❓ Помощь")
        
        await btn_help(message)
        
        assert message.answer.called
