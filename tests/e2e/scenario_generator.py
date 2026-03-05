"""
Генератор тестовых сценариев для E2E тестирования бота.

Создает модельные команды, вопросы и проверяет форматы ответов.
"""

import random
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Optional
from enum import Enum


class CommandType(Enum):
    """Типы команд для тестирования."""
    START = "/start"
    HELP = "/help"
    ADD = "/add"
    LIST = "/list"
    MY_TASKS = "/my_tasks"
    DELETE = "/delete"
    LIST_CSV = "/list_csv"
    CANCEL = "Отмена"
    UNKNOWN = "unknown"


@dataclass
class TestCommand:
    """Тестовая команда."""
    command: str
    user_id: int
    input_data: str = ""
    expected_responses: list[str] = field(default_factory=list)
    should_fail: bool = False


@dataclass
class TestScenario:
    """Тестовый сценарий."""
    name: str
    description: str
    commands: list[TestCommand]
    expected_final_state: str = ""


@dataclass
class TestResult:
    """Результат теста команды."""
    command: str
    user_id: int
    input_data: str
    response: str
    success: bool
    error_message: str = ""
    response_time_ms: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        """Преобразовать в словарь."""
        return {
            "command": self.command,
            "user_id": self.user_id,
            "input_data": self.input_data,
            "response_preview": self.response[:200] if self.response else "",
            "success": self.success,
            "error": self.error_message,
            "response_time_ms": self.response_time_ms,
            "timestamp": self.timestamp.isoformat(),
        }


class ResponseValidator:
    """Валидатор ответов бота."""
    
    # Паттерны для проверки форматов ответов
    VALIDATION_PATTERNS = {
        "welcome": [r"привет", r"добро пожаловать", r"добрый"],
        "help": [r"справка", r"help", r"команд"],
        "task_list": [r"задач", r"список", r"#\d+"],
        "task_added": [r"добавлена", r"создана", r"задача.*добавлена"],
        "task_deleted": [r"удалена", r"задача.*удалена"],
        "csv_export": [r"экспорт", r"csv", r"файл"],
        "error": [r"ошибка", r"неверно", r"не найдено"],
        "status": [r"статус", r"в ожидании", r"в работе", r"выполнено", r"отменено"],
        "keyboard": [r"inlinekeyboardmarkup", r"replykeyboardmarkup"],
    }
    
    @classmethod
    def validate_response(cls, response: str, expected_type: str) -> tuple[bool, str]:
        """Валидировать ответ по типу.
        
        Args:
            response: Текст ответа бота
            expected_type: Ожидаемый тип ответа
            
        Returns:
            (валидность, сообщение об ошибке)
        """
        if not response:
            return False, "Пустой ответ"
        
        response_lower = response.lower()
        
        patterns = cls.VALIDATION_PATTERNS.get(expected_type, [])
        if not patterns:
            return True, ""
        
        for pattern in patterns:
            if re.search(pattern, response_lower, re.IGNORECASE):
                return True, ""
        
        return False, f"Ответ не содержит ожидаемые паттерны: {patterns}"
    
    @classmethod
    def extract_task_ids(cls, response: str) -> list[int]:
        """Извлечь ID задач из ответа."""
        # Ищем #номер или id: номер
        patterns = [r"#(\d+)", r"id[:\s]+(\d+)", r"задача\s*#?(\d+)"]
        task_ids = []
        
        for pattern in patterns:
            matches = re.findall(pattern, response, re.IGNORECASE)
            task_ids.extend(int(m) for m in matches)
        
        return list(set(task_ids))
    
    @classmethod
    def extract_status(cls, response: str) -> Optional[str]:
        """Извлечь статус задачи из ответа."""
        status_map = {
            "в ожидании": "pending",
            "ожидание": "pending",
            "в работе": "in_progress",
            "выполнено": "completed",
            "завершено": "completed",
            "отменено": "cancelled",
            "отменена": "cancelled",
        }
        
        response_lower = response.lower()
        for status_text, status_code in status_map.items():
            if status_text in response_lower:
                return status_code
        
        return None
    
    @classmethod
    def has_keyboard(cls, response: str) -> bool:
        """Проверить наличие клавиатуры в ответе."""
        keyboard_markers = ["inlinekeyboardmarkup", "replykeyboardmarkup", "keyboard"]
        response_lower = response.lower()
        return any(marker in response_lower for marker in keyboard_markers)


class ScenarioGenerator:
    """Генератор тестовых сценариев."""
    
    # Шаблоны сценариев
    SCENARIO_TEMPLATES = {
        "basic_workflow": [
            TestCommand("/start", 1, "", ["welcome"]),
            TestCommand("/help", 1, "", ["help"]),
        ],
        "add_tasks": [
            TestCommand("/start", 1, "", ["welcome"]),
            TestCommand("/add", 1, "Первая тестовая задача", ["task_added"]),
            TestCommand("/add", 1, "Вторая тестовая задача", ["task_added"]),
            TestCommand("/list", 1, "", ["task_list"]),
        ],
        "view_and_manage": [
            TestCommand("/start", 1, "", ["welcome"]),
            TestCommand("/my_tasks", 1, "", ["task_list", "мои задачи"]),
            TestCommand("/list", 1, "", ["task_list", "задач"]),
        ],
        "export_csv": [
            TestCommand("/start", 1, "", ["welcome"]),
            TestCommand("/list_csv", 1, "", ["csv_export"]),
        ],
        "error_handling": [
            TestCommand("/delete", 1, "99999", ["error", "не найдено"]),
            TestCommand("/add", 1, "Аб", ["error", "короткий"]),  # Слишком коротко
        ],
        "concurrent_users": [
            TestCommand("/start", 1, "", ["welcome"]),
            TestCommand("/start", 2, "", ["welcome"]),
            TestCommand("/add", 1, "Задача от пользователя 1", ["task_added"]),
            TestCommand("/add", 2, "Задача от пользователя 2", ["task_added"]),
            TestCommand("/list", 1, "", ["task_list"]),
            TestCommand("/my_tasks", 1, "", ["task_list"]),
            TestCommand("/my_tasks", 2, "", ["task_list"]),
        ],
        "full_user_journey": [
            TestCommand("/start", 1, "", ["welcome"]),
            TestCommand("/help", 1, "", ["help"]),
            TestCommand("/add", 1, "Создать документ", ["task_added"]),
            TestCommand("/add", 1, "Отправить отчёт", ["task_added"]),
            TestCommand("/list", 1, "", ["task_list"]),
            TestCommand("/my_tasks", 1, "", ["task_list"]),
            TestCommand("/list_csv", 1, "", ["csv_export"]),
        ],
    }
    
    @classmethod
    def generate_scenario(cls, scenario_name: str) -> TestScenario:
        """Генерировать сценарий по имени."""
        commands = cls.SCENARIO_TEMPLATES.get(scenario_name, [])
        
        return TestScenario(
            name=scenario_name,
            description=f"Автогенерированный сценарий: {scenario_name}",
            commands=commands,
        )
    
    @classmethod
    def generate_random_scenario(cls, num_commands: int = 5) -> TestScenario:
        """Генерировать случайный сценарий."""
        commands_pool = [
            TestCommand("/start", 1, "", ["welcome"]),
            TestCommand("/help", 1, "", ["help"]),
            TestCommand("/list", 1, "", ["task_list"]),
            TestCommand("/my_tasks", 1, "", ["task_list"]),
            TestCommand("/list_csv", 1, "", ["csv_export"]),
        ]
        
        selected = random.sample(commands_pool, min(num_commands, len(commands_pool)))
        
        return TestScenario(
            name=f"random_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            description="Случайно сгенерированный сценарий",
            commands=selected,
        )
    
    @classmethod
    def generate_all_scenarios(cls) -> list[TestScenario]:
        """Генерировать все стандартные сценарии."""
        return [
            cls.generate_scenario(name) 
            for name in cls.SCENARIO_TEMPLATES.keys()
        ]


class ResponseFormatter:
    """Форматтер ответов для сравнения."""
    
    @staticmethod
    def normalize_response(response: str) -> str:
        """Нормализовать ответ для сравнения."""
        if not response:
            return ""
        
        # Удаляем лишние пробелы
        normalized = re.sub(r'\s+', ' ', response)
        # Удаляем спецсимволы клавиатуры
        normalized = re.sub(r'[\[\]\{\}\(\)]', '', normalized)
        # Нижний регистр
        return normalized.lower().strip()
    
    @staticmethod
    def extract_key_data(response: str) -> dict:
        """Извлечь ключевые данные из ответа."""
        return {
            "has_tasks": "задач" in response.lower(),
            "has_id": bool(re.search(r'#\d+', response)),
            "has_keyboard": ResponseValidator.has_keyboard(response),
            "task_ids": ResponseValidator.extract_task_ids(response),
            "status": ResponseValidator.extract_status(response),
        }
    
    @staticmethod
    def compare_responses(expected: str, actual: str) -> tuple[bool, float]:
        """Сравнить два ответа.
        
        Returns:
            (совпадение, процент совпадения)
        """
        exp_norm = ResponseFormatter.normalize_response(expected)
        act_norm = ResponseFormatter.normalize_response(actual)
        
        if exp_norm == act_norm:
            return True, 100.0
        
        # Простое сравнение по словам
        exp_words = set(exp_norm.split())
        act_words = set(act_norm.split())
        
        if not exp_words:
            return True, 100.0
        
        matches = len(exp_words & act_words)
        percentage = (matches / len(exp_words)) * 100
        
        return percentage > 50, percentage
