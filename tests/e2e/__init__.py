"""E2E тестирование Collaboration Bot."""

from tests.e2e.user_simulator import (
    UserSimulator,
    VirtualUser,
    UserRole,
    UserAction,
    simulator,
)
from tests.e2e.scenario_generator import (
    TestScenario,
    TestCommand,
    TestResult,
    ResponseValidator,
    ScenarioGenerator,
    ResponseFormatter,
    CommandType,
)
from tests.e2e.test_engine import (
    BotTestEngine,
    E2ETestResult,
    run_e2e_tests,
)

__all__ = [
    "UserSimulator",
    "VirtualUser",
    "UserRole", 
    "UserAction",
    "simulator",
    "TestScenario",
    "TestCommand",
    "TestResult",
    "ResponseValidator",
    "ScenarioGenerator",
    "ResponseFormatter",
    "CommandType",
    "BotTestEngine",
    "E2ETestResult",
    "run_e2e_tests",
]
