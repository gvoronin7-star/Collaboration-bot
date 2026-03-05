"""
Симулятор пользователей для E2E тестирования бота.

Создает виртуальных пользователей с разными ролями и сценариями поведения.
"""

import random
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum


class UserRole(Enum):
    """Роли пользователей в системе."""
    ADMIN = "admin"           # Может все
    TEAM_LEAD = "team_lead"   # Может управлять задачами команды
    MEMBER = "member"         # Обычный участник
    GUEST = "guest"           # Только просмотр


class UserAction(Enum):
    """Типы действий пользователей."""
    START = "start"
    ADD_TASK = "add_task"
    LIST_TASKS = "list_tasks"
    MY_TASKS = "my_tasks"
    DELETE_TASK = "delete_task"
    CHANGE_STATUS = "change_status"
    EXPORT_CSV = "export_csv"
    HELP = "help"
    CANCEL = "cancel"


@dataclass
class VirtualUser:
    """Виртуальный пользователь для тестирования."""
    user_id: int
    username: str
    first_name: str
    role: UserRole = UserRole.MEMBER
    action_history: list = field(default_factory=list)
    created_tasks: list = field(default_factory=list)
    
    def __post_init__(self):
        """Генерация данных после инициализации."""
        if not self.username:
            self.username = f"user_{self.user_id}"
        if not self.first_name:
            self.first_name = f"User{self.user_id}"


@dataclass
class UserActionLog:
    """Лог действия пользователя."""
    timestamp: datetime
    user_id: int
    action: UserAction
    input_data: str
    success: bool
    response_preview: str = ""


class UserSimulator:
    """Симулятор группы пользователей."""
    
    # Типичные тексты задач для генерации
    TASK_TEMPLATES = [
        "Подготовить отчёт по проекту",
        "Провести совещание команды",
        "Написать документацию",
        "Исправить баг в системе",
        "Обновить зависимости проекта",
        "Провести ревью кода",
        "Создать презентацию",
        "Запустить автоматические тесты",
        "Обновить конфигурацию",
        "Подготовить релиз",
        "Проверить безопасность",
        "Оптимизировать производительность",
        "Добавить новую функцию",
        "Удалить устаревший код",
        "Обновить README",
    ]
    
    # Ожидаемые ответы для разных команд
    EXPECTED_RESPONSES = {
        "/start": ["добро пожаловать", "привет", "доступные команды"],
        "/help": ["справка", "команд", "help"],
        "/list": ["задач", "список", "id"],
        "/my_tasks": ["мои задачи", "задач"],
        "/list_csv": ["экспорт", "csv", "файл"],
    }
    
    def __init__(self):
        """Инициализация симулятора."""
        self.users: dict[int, VirtualUser] = {}
        self.action_logs: list[UserActionLog] = []
        self.next_user_id = 1000
    
    def create_user(self, role: UserRole = UserRole.MEMBER) -> VirtualUser:
        """Создать виртуального пользователя."""
        user = VirtualUser(
            user_id=self.next_user_id,
            username=f"testuser_{self.next_user_id}",
            first_name=f"Test{self.next_user_id}",
            role=role
        )
        self.users[user.user_id] = user
        self.next_user_id += 1
        return user
    
    def create_team(self, size: int = 5) -> list[VirtualUser]:
        """Создать команду пользователей."""
        # 1 админ, 1 тимлид, остальные участники
        users = []
        
        admin = self.create_user(UserRole.ADMIN)
        users.append(admin)
        
        if size > 1:
            team_lead = self.create_user(UserRole.TEAM_LEAD)
            users.append(team_lead)
        
        for _ in range(size - len(users)):
            users.append(self.create_user(UserRole.MEMBER))
        
        return users
    
    def generate_task_text(self) -> str:
        """Генерировать случайный текст задачи."""
        template = random.choice(self.TASK_TEMPLATES)
        # Добавить вариативность
        suffixes = ["", " #1", " - срочно", " (RFC)", " - до конца дня"]
        return template + random.choice(suffixes)
    
    def generate_command_sequence(self, user: VirtualUser, 
                                   num_actions: int = 5) -> list[tuple[UserAction, str]]:
        """Генерировать последовательность действий для пользователя."""
        sequence = []
        
        # Всегда начинаем со /start
        sequence.append((UserAction.START, "/start"))
        
        available_actions = [
            UserAction.ADD_TASK,
            UserAction.LIST_TASKS,
            UserAction.MY_TASKS,
            UserAction.HELP,
        ]
        
        # Добавляем случайные действия
        for _ in range(num_actions - 1):
            action = random.choice(available_actions)
            
            if action == UserAction.ADD_TASK:
                input_data = self.generate_task_text()
            elif action == UserAction.DELETE_TASK:
                input_data = str(random.randint(1, 100))
            else:
                input_data = ""
            
            sequence.append((action, input_data))
        
        return sequence
    
    def log_action(self, user_id: int, action: UserAction, 
                   input_data: str, success: bool, response_preview: str = ""):
        """Записать действие в лог."""
        log = UserActionLog(
            timestamp=datetime.now(),
            user_id=user_id,
            action=action,
            input_data=input_data,
            success=success,
            response_preview=response_preview[:100] if response_preview else ""
        )
        self.action_logs.append(log)
        
        # Обновить историю пользователя
        if user_id in self.users:
            self.users[user_id].action_history.append(action)
    
    def get_user_stats(self, user_id: int) -> dict:
        """Получить статистику пользователя."""
        if user_id not in self.users:
            return {}
        
        user = self.users[user_id]
        user_logs = [log for log in self.action_logs if log.user_id == user_id]
        
        return {
            "user_id": user_id,
            "username": user.username,
            "role": user.role.value,
            "total_actions": len(user_logs),
            "successful_actions": sum(1 for log in user_logs if log.success),
            "failed_actions": sum(1 for log in user_logs if not log.success),
            "tasks_created": len(user.created_tasks),
        }
    
    def get_team_stats(self) -> dict:
        """Получить статистику всей команды."""
        return {
            "total_users": len(self.users),
            "total_actions": len(self.action_logs),
            "successful_actions": sum(1 for log in self.action_logs if log.success),
            "failed_actions": sum(1 for log in self.action_logs if not log.success),
            "success_rate": (
                sum(1 for log in self.action_logs if log.success) / 
                len(self.action_logs) * 100 
                if self.action_logs else 0
            ),
        }


# Глобальный экземпляр
simulator = UserSimulator()
