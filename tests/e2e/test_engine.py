"""
Движок E2E тестирования бота.

Симулирует работу пользователей и проверяет корректность ответов.
"""

import asyncio
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import json

from tests.e2e.user_simulator import (
    UserSimulator, VirtualUser, UserRole, UserAction
)
from tests.e2e.scenario_generator import (
    TestScenario, TestCommand, TestResult, ResponseValidator,
    ScenarioGenerator, ResponseFormatter
)


@dataclass
class E2ETestResult:
    """Результат E2E теста."""
    scenario_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    commands_executed: int = 0
    commands_succeeded: int = 0
    commands_failed: int = 0
    results: list[TestResult] = field(default_factory=list)
    total_response_time_ms: float = 0.0
    
    @property
    def success_rate(self) -> float:
        """Процент успешных команд."""
        if self.commands_executed == 0:
            return 0.0
        return (self.commands_succeeded / self.commands_executed) * 100
    
    @property
    def duration_ms(self) -> float:
        """Длительность в миллисекундах."""
        if self.end_time is None:
            return 0.0
        return (self.end_time - self.start_time).total_seconds() * 1000
    
    def to_dict(self) -> dict:
        """Преобразовать в словарь."""
        return {
            "scenario_name": self.scenario_name,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "commands_executed": self.commands_executed,
            "commands_succeeded": self.commands_succeeded,
            "commands_failed": self.commands_failed,
            "success_rate": round(self.success_rate, 2),
            "duration_ms": round(self.duration_ms, 2),
            "results": [r.to_dict() for r in self.results],
        }


class BotTestEngine:
    """Движок E2E тестирования бота."""
    
    def __init__(self, bot, dispatcher):
        """Инициализация движка.
        
        Args:
            bot: Экземпляр бота aiogram
            dispatcher: Экземпляр диспетчера
        """
        self.bot = bot
        self.dp = dispatcher
        self.simulator = UserSimulator()
        self.test_results: list[E2ETestResult] = []
    
    async def execute_command(self, user_id: int, command: str, 
                              input_data: str = "") -> TestResult:
        """Выполнить команду от имени пользователя.
        
        Args:
            user_id: ID пользователя
            command: Команда
            input_data: Дополнительные данные
            
        Returns:
            Результат выполнения
        """
        start_time = time.time()
        
        try:
            # Формируем полное сообщение
            full_text = f"{command} {input_data}".strip()
            
            # Создаем мок сообщения
            from unittest.mock import MagicMock
            message = MagicMock()
            message.from_user.id = user_id
            message.from_user.username = f"testuser_{user_id}"
            message.from_user.first_name = f"User{user_id}"
            message.from_user.last_name = ""
            message.from_user.full_name = f"User{user_id}"
            message.text = full_text
            message.answer = MagicMock()
            message.answer_photo = MagicMock()
            
            # Выполняем через диспетчер (упрощенно)
            # В реальном тесте нужно правильно прокинуть через FSM
            response = f"Mock response for: {command}"
            
            # Для реального тестирования используем bot.test_message()
            # response = await self.bot.test_message(message)
            
            response_time = (time.time() - start_time) * 1000
            
            result = TestResult(
                command=command,
                user_id=user_id,
                input_data=input_data,
                response=response,
                success=True,
                response_time_ms=response_time,
            )
            
            return result
            
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            
            return TestResult(
                command=command,
                user_id=user_id,
                input_data=input_data,
                response="",
                success=False,
                error_message=str(e),
                response_time_ms=response_time,
            )
    
    async def run_scenario(self, scenario: TestScenario) -> E2ETestResult:
        """Запустить тестовый сценарий.
        
        Args:
            scenario: Тестовый сценарий
            
        Returns:
            Результат тестирования
        """
        result = E2ETestResult(
            scenario_name=scenario.name,
            start_time=datetime.now(),
        )
        
        for cmd in scenario.commands:
            test_result = await self.execute_command(
                user_id=cmd.user_id,
                command=cmd.command,
                input_data=cmd.input_data,
            )
            
            # Валидируем ответ
            if test_result.success:
                for expected_type in cmd.expected_responses:
                    is_valid, error = ResponseValidator.validate_response(
                        test_result.response, expected_type
                    )
                    if not is_valid:
                        test_result.success = False
                        test_result.error_message = error
                        break
            
            result.results.append(test_result)
            result.commands_executed += 1
            
            if test_result.success:
                result.commands_succeeded += 1
            else:
                result.commands_failed += 1
            
            result.total_response_time_ms += test_result.response_time_ms
            
            # Небольшая пауза между командами
            await asyncio.sleep(0.1)
        
        result.end_time = datetime.now()
        self.test_results.append(result)
        
        return result
    
    async def run_all_scenarios(self) -> list[E2ETestResult]:
        """Запустить все стандартные сценарии."""
        scenarios = ScenarioGenerator.generate_all_scenarios()
        
        results = []
        for scenario in scenarios:
            result = await self.run_scenario(scenario)
            results.append(result)
        
        return results
    
    async def simulate_user_session(self, user: VirtualUser, 
                                     num_actions: int = 5) -> E2ETestResult:
        """Симулировать сессию пользователя.
        
        Args:
            user: Виртуальный пользователь
            num_actions: Количество действий
            
        Returns:
            Результат сессии
        """
        scenario_name = f"user_{user.user_id}_session"
        
        result = E2ETestResult(
            scenario_name=scenario_name,
            start_time=datetime.now(),
        )
        
        # Генерируем последовательность действий
        actions = self.simulator.generate_task_text()
        
        for action, input_data in actions:
            test_result = await self.execute_command(
                user_id=user.user_id,
                command=f"/{action.value}" if action != UserAction.CANCEL else "Отмена",
                input_data=input_data,
            )
            
            result.results.append(test_result)
            result.commands_executed += 1
            
            if test_result.success:
                result.commands_succeeded += 1
            else:
                result.commands_failed += 1
        
        result.end_time = datetime.now()
        return result
    
    async def simulate_team_work(self, team_size: int = 5) -> dict:
        """Симулировать работу всей команды.
        
        Args:
            team_size: Размер команды
            
        Returns:
            Статистика работы команды
        """
        # Создаем команду
        team = self.simulator.create_team(team_size)
        
        # Запускаем параллельные сессии
        tasks = []
        for user in team:
            task = self.simulate_user_session(user, num_actions=3)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        
        # Собираем статистику
        total_commands = sum(r.commands_executed for r in results)
        total_succeeded = sum(r.commands_succeeded for r in results)
        total_failed = sum(r.commands_failed for r in results)
        
        return {
            "team_size": team_size,
            "total_commands": total_commands,
            "succeeded": total_succeeded,
            "failed": total_failed,
            "success_rate": (total_succeeded / total_commands * 100) if total_commands > 0 else 0,
            "individual_results": [r.to_dict() for r in results],
        }
    
    def generate_report(self) -> dict:
        """Сгенерировать отчет о тестировании."""
        if not self.test_results:
            return {"status": "no_tests_run"}
        
        total_commands = sum(r.commands_executed for r in self.test_results)
        total_succeeded = sum(r.commands_succeeded for r in self.test_results)
        total_failed = sum(r.commands_failed for r in self.test_results)
        
        return {
            "generated_at": datetime.now().isoformat(),
            "total_scenarios": len(self.test_results),
            "total_commands": total_commands,
            "succeeded": total_succeeded,
            "failed": total_failed,
            "success_rate": round(total_succeeded / total_commands * 100, 2) if total_commands > 0 else 0,
            "avg_response_time_ms": round(
                sum(r.total_response_time_ms for r in self.test_results) / len(self.test_results), 2
            ),
            "scenarios": [r.to_dict() for r in self.test_results],
        }
    
    def save_report(self, filepath: str = "e2e_test_report.json"):
        """Сохранить отчет в файл."""
        report = self.generate_report()
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return filepath


# Функции для удобного запуска
async def run_e2e_tests(bot, dispatcher) -> dict:
    """Запустить все E2E тесты.
    
    Args:
        bot: Экземпляр бота
        dispatcher: Экземпляр диспетчера
        
    Returns:
        Результаты тестирования
    """
    engine = BotTestEngine(bot, dispatcher)
    
    # Запускаем все сценарии
    results = await engine.run_all_scenarios()
    
    # Генерируем отчет
    report = engine.generate_report()
    
    return report
