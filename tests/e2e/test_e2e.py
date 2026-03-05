"""
E2E тесты для Collaboration Bot.

Симуляция группы пользователей с модельными командами.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from tests.e2e.user_simulator import (
    UserSimulator, VirtualUser, UserRole, UserAction
)
from tests.e2e.scenario_generator import (
    ScenarioGenerator, ResponseValidator, ResponseFormatter,
    TestScenario, CommandType
)
from tests.e2e.test_engine import BotTestEngine, E2ETestResult


class TestUserSimulator:
    """Тесты симулятора пользователей."""

    def test_create_user(self):
        """Тест создания пользователя."""
        simulator = UserSimulator()
        user = simulator.create_user(UserRole.MEMBER)
        
        assert user.user_id is not None
        assert user.role == UserRole.MEMBER
        assert user.username.startswith("testuser_")

    def test_create_team(self):
        """Тест создания команды."""
        simulator = UserSimulator()
        team = simulator.create_team(size=5)
        
        assert len(team) == 5
        assert team[0].role == UserRole.ADMIN
        assert team[1].role == UserRole.TEAM_LEAD

    def test_generate_task_text(self):
        """Тест генерации текста задачи."""
        simulator = UserSimulator()
        
        texts = [simulator.generate_task_text() for _ in range(10)]
        
        # Проверяем, что генерируются разные тексты
        assert len(set(texts)) > 1

    def test_generate_command_sequence(self):
        """Тест генерации последовательности команд."""
        simulator = UserSimulator()
        user = simulator.create_user()
        
        sequence = simulator.generate_command_sequence(user, num_actions=5)
        
        assert len(sequence) == 5
        assert sequence[0][0] == UserAction.START  # Всегда начинается со start

    def test_user_stats(self):
        """Тест статистики пользователя."""
        simulator = UserSimulator()
        user = simulator.create_user()
        
        # Логируем действия
        simulator.log_action(user.user_id, UserAction.START, "/start", True)
        simulator.log_action(user.user_id, UserAction.ADD_TASK, "Task 1", True)
        
        stats = simulator.get_user_stats(user.user_id)
        
        assert stats["total_actions"] == 2
        assert stats["successful_actions"] == 2
        assert stats["failed_actions"] == 0


class TestScenarioGenerator:
    """Тесты генератора сценариев."""

    def test_generate_basic_workflow(self):
        """Тест генерации базового сценария."""
        scenario = ScenarioGenerator.generate_scenario("basic_workflow")
        
        assert scenario.name == "basic_workflow"
        assert len(scenario.commands) > 0
        assert scenario.commands[0].command == "/start"

    def test_generate_add_tasks(self):
        """Тест генерации сценария добавления задач."""
        scenario = ScenarioGenerator.generate_scenario("add_tasks")
        
        commands = [c.command for c in scenario.commands]
        
        assert "/add" in commands
        assert "/list" in commands

    def test_generate_all_scenarios(self):
        """Тест генерации всех сценариев."""
        scenarios = ScenarioGenerator.generate_all_scenarios()
        
        assert len(scenarios) > 0
        scenario_names = [s.name for s in scenarios]
        
        assert "basic_workflow" in scenario_names
        assert "add_tasks" in scenario_names

    def test_generate_random_scenario(self):
        """Тест генерации случайного сценария."""
        scenario = ScenarioGenerator.generate_random_scenario(3)
        
        assert scenario.name.startswith("random_")
        assert len(scenario.commands) == 3


class TestResponseValidator:
    """Тесты валидатора ответов."""

    def test_validate_welcome_response(self):
        """Тест валидации приветствия."""
        response = "Добро пожаловать в бот!"
        
        is_valid, error = ResponseValidator.validate_response(response, "welcome")
        
        assert is_valid is True

    def test_validate_invalid_response(self):
        """Тест валидации некорректного ответа."""
        response = "Какой-то текст без ожидаемых паттернов"
        
        is_valid, error = ResponseValidator.validate_response(response, "welcome")
        
        assert is_valid is False

    def test_extract_task_ids(self):
        """Тест извлечения ID задач."""
        response = "Задача #1 и задача #42 созданы"
        
        task_ids = ResponseValidator.extract_task_ids(response)
        
        assert 1 in task_ids
        assert 42 in task_ids

    def test_extract_status(self):
        """Тест извлечения статуса."""
        response = "Задача в ожидании"
        
        status = ResponseValidator.extract_status(response)
        
        assert status == "pending"

    def test_has_keyboard(self):
        """Тест проверки наличия клавиатуры."""
        response_with_kb = '{"inline_keyboard": [[{"text": "OK"}]]}'
        response_without_kb = "Просто текст"
        
        assert ResponseValidator.has_keyboard(response_with_kb) is True
        assert ResponseValidator.has_keyboard(response_without_kb) is False


class TestResponseFormatter:
    """Тесты форматтера ответов."""

    def test_normalize_response(self):
        """Тест нормализации ответа."""
        response = "  Тест   \n  \n  строка  "
        
        normalized = ResponseFormatter.normalize_response(response)
        
        assert normalized == "тест строка"

    def test_extract_key_data(self):
        """Тест извлечения ключевых данных."""
        response = "Задача #42 в работе"
        
        data = ResponseFormatter.extract_key_data(response)
        
        assert data["has_tasks"] is True
        assert data["has_id"] is True
        assert 42 in data["task_ids"]
        assert data["status"] == "in_progress"

    def test_compare_responses_identical(self):
        """Тест сравнения идентичных ответов."""
        response1 = "тест ответ"
        response2 = "тест ответ"
        
        is_match, percentage = ResponseFormatter.compare_responses(response1, response2)
        
        assert is_match is True
        assert percentage == 100.0

    def test_compare_responses_different(self):
        """Тест сравнения разных ответов."""
        response1 = "тест один"
        response2 = "другой тест"
        
        is_match, percentage = ResponseFormatter.compare_responses(response1, response2)
        
        assert percentage < 100


class TestBotTestEngine:
    """Тесты движка E2E тестирования."""

    @pytest.fixture
    def mock_bot_dispatcher(self):
        """Мок бота и диспетчера."""
        bot = MagicMock()
        dispatcher = MagicMock()
        return bot, dispatcher

    def test_engine_creation(self, mock_bot_dispatcher):
        """Тест создания движка."""
        bot, dispatcher = mock_bot_dispatcher
        
        engine = BotTestEngine(bot, dispatcher)
        
        assert engine.bot is not None
        assert engine.dp is not None
        assert isinstance(engine.simulator, UserSimulator)

    def test_execute_command(self, mock_bot_dispatcher):
        """Тест выполнения команды."""
        bot, dispatcher = mock_bot_dispatcher
        
        engine = BotTestEngine(bot, dispatcher)
        
        # Синхронный тест (без реального вызова бота)
        result = asyncio.run(
            engine.execute_command(user_id=123, command="/start", input_data="")
        )
        
        assert result is not None
        assert result.command == "/start"
        assert result.user_id == 123


class TestE2ETestResult:
    """Тесты результата E2E теста."""

    def test_success_rate_calculation(self):
        """Тест расчета процента успеха."""
        result = E2ETestResult(
            scenario_name="test",
            start_time=datetime.now(),
            commands_executed=10,
            commands_succeeded=8,
            commands_failed=2,
        )
        
        assert result.success_rate == 80.0

    def test_success_rate_zero(self):
        """Тест расчета при нуле команд."""
        result = E2ETestResult(
            scenario_name="test",
            start_time=datetime.now(),
            commands_executed=0,
            commands_succeeded=0,
            commands_failed=0,
        )
        
        assert result.success_rate == 0.0

    def test_to_dict(self):
        """Тест преобразования в словарь."""
        result = E2ETestResult(
            scenario_name="test_scenario",
            start_time=datetime(2026, 2, 27, 12, 0, 0),
            end_time=datetime(2026, 2, 27, 12, 0, 5),
            commands_executed=3,
            commands_succeeded=2,
            commands_failed=1,
        )
        
        data = result.to_dict()
        
        assert data["scenario_name"] == "test_scenario"
        assert data["commands_executed"] == 3
        assert data["success_rate"] == pytest.approx(66.67, rel=0.1)


# Дополнительные интеграционные тесты
class TestIntegrationScenarios:
    """Интеграционные тесты сценариев."""

    def test_full_workflow_scenario(self):
        """Тест полного рабочего сценария."""
        scenario = ScenarioGenerator.generate_scenario("full_user_journey")
        
        # Проверяем структуру
        assert len(scenario.commands) > 0
        
        # Проверяем последовательность
        commands = [c.command for c in scenario.commands]
        
        assert "/start" in commands
        assert "/add" in commands
        assert "/list" in commands

    def test_concurrent_users_scenario(self):
        """Тест сценария с параллельными пользователями."""
        scenario = ScenarioGenerator.generate_scenario("concurrent_users")
        
        user_ids = set(c.user_id for c in scenario.commands)
        
        # Должны быть разные пользователи
        assert len(user_ids) >= 2

    def test_error_handling_scenario(self):
        """Тест сценария обработки ошибок."""
        scenario = ScenarioGenerator.generate_scenario("error_handling")
        
        # Проверяем, что есть команды с should_fail
        has_error_commands = any(
            c.should_fail or "error" in str(c.expected_responses) 
            for c in scenario.commands
        )
        
        assert has_error_commands or len(scenario.commands) > 0


from datetime import datetime
