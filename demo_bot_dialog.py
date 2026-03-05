"""
Демонстрация диалога пользователя с ботом.

Показывает реальный сценарий взаимодействия:
- Команды пользователя
- Ответы бота
- Создание и изменение задач
- Экспорт в CSV
"""

from datetime import datetime
from dataclasses import dataclass
from typing import Optional
import csv
from pathlib import Path


# Утилиты для вывода (без эмодзи) - определены ПЕРЕД использованием
STATUS_MARKS = {
    "pending": "[...]",
    "in_progress": "[-->]",
    "completed": "[OK]",
    "cancelled": "[X]",
}

STATUS_NAMES = {
    "pending": "Ожидание",
    "in_progress": "В работе",
    "completed": "Выполнено",
    "cancelled": "Отменено",
}


# Модель задачи (как в реальном боте)
class TaskStatus:
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    
    DISPLAY = {
        PENDING: STATUS_NAMES["pending"],
        IN_PROGRESS: STATUS_NAMES["in_progress"],
        COMPLETED: STATUS_NAMES["completed"],
        CANCELLED: STATUS_NAMES["cancelled"],
    }


@dataclass
class Task:
    id: int
    text: str
    user_id: int
    username: str
    status: str
    created_at: str
    updated_at: str


class BotDemo:
    """Демонстрация работы бота."""
    
    def __init__(self):
        self.tasks: list[Task] = []
        self.next_id = 1
        self.chat_history: list[dict] = []
    
    def add_message(self, role: str, text: str):
        """Добавить сообщение в историю чата."""
        self.chat_history.append({
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "role": role,
            "text": text
        })
    
    def process_start(self, user_id: int, name: str) -> str:
        """Обработать команду /start"""
        response = (
            f"Привет, {name}!\n\n"
            "Добро пожаловать в бот управления задачами!\n\n"
            "Доступные команды:\n"
            "- /start - Перезапустить бота\n"
            "- /help - Показать справку\n"
            "- /add <текст> - Добавить задачу\n"
            "- /list - Показать все задачи\n"
            "- /my_tasks - Мои задачи\n"
            "- /delete <номер> - Удалить задачу\n"
            "- /list_csv - Экспорт в CSV\n"
            "- /cancel - Отменить действие"
        )
        self.add_message("user", "/start")
        self.add_message("bot", response)
        return response
    
    def process_help(self, user_id: int) -> str:
        """Обработать команду /help"""
        response = (
            "СПРАВКА:\n\n"
            "- /start - Перезапустить бота\n"
            "- /help - Показать справку\n"
            "- /cancel - Отменить действие\n"
            "- /add <текст> - Создать задачу\n"
            "- /list - Все задачи\n"
            "- /my_tasks - Мои задачи\n"
            "- /delete <номер> - Удалить задачу\n"
            "- /status <номер> <статус> - Изменить статус\n"
            "- /list_csv - Экспорт в CSV"
        )
        self.add_message("user", "/help")
        self.add_message("bot", response)
        return response
    
    def process_add(self, user_id: int, username: str, text: str) -> str:
        """Обработать команду /add"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        task = Task(
            id=self.next_id,
            text=text,
            user_id=user_id,
            username=username,
            status=TaskStatus.PENDING,
            created_at=now,
            updated_at=now
        )
        self.tasks.append(task)
        
        response = (
            f"[OK] Задача добавлена!\n\n"
            f"Номер задачи: #{task.id}\n"
            f"Текст: {text}\n"
            f"Статус: {TaskStatus.DISPLAY[task.status]}\n"
            f"Создана: {now}"
        )
        self.add_message(f"user", f"/add {text}")
        self.add_message("bot", response)
        
        self.next_id += 1
        return response
    
    def process_list(self, user_id: int) -> str:
        """Обработать команду /list"""
        if not self.tasks:
            response = "Задач пока нет. Создайте первую командой /add <текст>"
        else:
            response = f"Всего задач: {len(self.tasks)}\n\n"
            
            for task in self.tasks:
                status_mark = STATUS_MARKS.get(task.status, "[...]")
                
                response += (
                    f"{status_mark} #{task.id} {task.text}\n"
                    f"   Автор: {task.username} | {TaskStatus.DISPLAY[task.status]}\n\n"
                )
        
        self.add_message("user", "/list")
        self.add_message("bot", response)
        return response
    
    def process_my_tasks(self, user_id: int) -> str:
        """Обработать команду /my_tasks"""
        user_tasks = [t for t in self.tasks if t.user_id == user_id]
        
        if not user_tasks:
            response = "У вас пока нет задач. Создайте первую командой /add <текст>"
        else:
            response = f"Ваши задачи: {len(user_tasks)}\n\n"
            
            for task in user_tasks:
                status_mark = STATUS_MARKS.get(task.status, "[...]")
                
                response += (
                    f"{status_mark} #{task.id} {task.text}\n"
                    f"   Статус: {TaskStatus.DISPLAY[task.status]}\n\n"
                )
        
        self.add_message("user", "/my_tasks")
        self.add_message("bot", response)
        return response
    
    def process_status(self, user_id: int, task_id: int, new_status: str) -> str:
        """Обработать изменение статуса задачи."""
        task = next((t for t in self.tasks if t.id == task_id), None)
        
        if not task:
            response = f"[X] Задача #{task_id} не найдена"
        elif task.user_id != user_id:
            response = f"[X] Нельзя изменить задачу #{task_id} - она принадлежит другому пользователю"
        else:
            # Валидация статуса
            status_map = {
                "pending": TaskStatus.PENDING,
                "ожидание": TaskStatus.PENDING,
                "progress": TaskStatus.IN_PROGRESS,
                "работа": TaskStatus.IN_PROGRESS,
                "done": TaskStatus.COMPLETED,
                "выполнено": TaskStatus.COMPLETED,
                "completed": TaskStatus.COMPLETED,
                "cancel": TaskStatus.CANCELLED,
                "отменено": TaskStatus.CANCELLED,
            }
            
            status_key = new_status.lower().strip()
            if status_key in status_map:
                task.status = status_map[status_key]
                task.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                response = (
                    f"[OK] Статус обновлен!\n\n"
                    f"Задача: #{task.id}\n"
                    f"Новый статус: {TaskStatus.DISPLAY[task.status]}"
                )
            else:
                response = (
                    f"[X] Неверный статус. Доступные:\n"
                    f"- pending (ожидание)\n"
                    f"- progress (в работе)\n"
                    f"- done (выполнено)\n"
                    f"- cancel (отменено)"
                )
        
        self.add_message("user", f"/status {task_id} {new_status}")
        self.add_message("bot", response)
        return response
    
    def process_delete(self, user_id: int, task_id: int) -> str:
        """Обработать удаление задачи."""
        task = next((t for t in self.tasks if t.id == task_id), None)
        
        if not task:
            response = f"[X] Задача #{task_id} не найдена"
        elif task.user_id != user_id:
            response = f"[X] Нельзя удалить задачу #{task_id} - она принадлежит другому пользователю"
        else:
            self.tasks.remove(task)
            response = f"[OK] Задача #{task_id} удалена"
        
        self.add_message("user", f"/delete {task_id}")
        self.add_message("bot", response)
        return response
    
    def process_list_csv(self, user_id: int) -> str:
        """Экспорт задач в CSV."""
        filename = self.export_to_csv()
        
        response = (
            f"Экспорт в CSV\n\n"
            f"Файл: {filename}\n"
            f"Всего задач: {len(self.tasks)}\n\n"
            f"Содержимое файла:"
        )
        
        # Показать первые строки CSV
        csv_preview = self.get_csv_preview()
        response += f"\n\n{csv_preview}"
        
        self.add_message("user", "/list_csv")
        self.add_message("bot", response)
        return response
    
    def export_to_csv(self) -> str:
        """Экспорт задач в CSV файл."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reports/tasks_export_{timestamp}.csv"
        
        Path("reports").mkdir(exist_ok=True)
        
        with open(filename, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            
            # Заголовок
            writer.writerow([
                "ID", "Текст задачи", "Пользователь", "Статус", 
                "Статус (отображение)", "Создана", "Обновлена"
            ])
            
            # Данные
            for task in self.tasks:
                writer.writerow([
                    task.id,
                    task.text,
                    task.username,
                    task.status,
                    TaskStatus.DISPLAY[task.status],
                    task.created_at,
                    task.updated_at
                ])
        
        return filename
    
    def get_csv_preview(self) -> str:
        """Получить превью CSV содержимого."""
        if not self.tasks:
            return "(нет данных)"
        
        lines = ["```"]
        lines.append("ID | Текст | Пользователь | Статус")
        lines.append("-" * 60)
        
        for task in self.tasks[:5]:  # Первые 5
            status_short = STATUS_MARKS.get(task.status, "[...]")
            lines.append(f"{task.id} | {task.text[:25]} | {task.username} | {status_short}")
        
        if len(self.tasks) > 5:
            lines.append(f"... и еще {len(self.tasks) - 5} задач")
        
        lines.append("```")
        return "\n".join(lines)


def print_chat_history(bot: BotDemo):
    """Вывести историю чата в красивом формате."""
    print("\n" + "=" * 70)
    print("ИСТОРИЯ ДИАЛОГА ПОЛЬЗОВАТЕЛЯ С БОТОМ")
    print("=" * 70)
    
    for msg in bot.chat_history:
        time = msg["timestamp"]
        role = msg["role"]
        text = msg["text"]
        
        if role == "user":
            print(f"\nПОЛЬЗОВАТЕЛЬ [{time}] -> Команда:")
            print(f"   {text}")
        else:
            print(f"\nБОТ           [{time}] <- Ответ:")
            # Ограничиваем вывод для длинных сообщений
            if len(text) > 500:
                print(f"   {text[:500]}...")
            else:
                print(f"   {text.replace(chr(10), chr(10) + '   ')}")


def run_demo():
    """Запустить демонстрацию диалога."""
    print("\n" + "=" * 70)
    print("\n   ДЕМОНСТРАЦИЯ COLLABORATION BOT")
    print("   Реальный сценарий взаимодействия пользователя\n")
    print("=" * 70)
    
    bot = BotDemo()
    user_id = 12345
    username = "ivan_ivanov"
    user_name = "Иван"
    
    # === НАЧАЛО ДИАЛОГА ===
    print("\n" + "-" * 70)
    print("ПОЛЬЗОВАТЕЛЬ НАЧИНАЕТ РАБОТУ С БОТОМ")
    print("-" * 70)
    
    # 1. Пользователь запускает бота
    print("\n[1] Пользователь отправляет: /start")
    bot.process_start(user_id, user_name)
    
    # 2. Пользователь читает справку
    print("\n[2] Пользователь отправляет: /help")
    bot.process_help(user_id)
    
    # 3. Создаём задачи
    print("\n[3] Пользователь создает задачи:")
    
    tasks_to_create = [
        "Подготовить квартальный отчет по продажам",
        "Провести совещание с отделом маркетинга",
        "Обновить документацию по API",
        "Исправить баг в модуле авторизации",
        "Подготовить презентацию для клиента"
    ]
    
    for i, task_text in enumerate(tasks_to_create, 1):
        print(f"   /add {task_text}")
        bot.process_add(user_id, username, task_text)
    
    # 4. Просмотр всех задач
    print("\n[4] Пользователь смотрит все задачи: /list")
    bot.process_list(user_id)
    
    # 5. Просмотр своих задач
    print("\n[5] Пользователь смотрит свои задачи: /my_tasks")
    bot.process_my_tasks(user_id)
    
    # 6. Изменяем статус задач
    print("\n[6] Пользователь изменяет статусы задач:")
    
    print("   /status 1 progress")
    bot.process_status(user_id, 1, "progress")
    
    print("   /status 2 done")
    bot.process_status(user_id, 2, "done")
    
    print("   /status 3 progress")
    bot.process_status(user_id, 3, "progress")
    
    # 7. Смотрим задачи после изменений
    print("\n[7] После изменения статусов: /list")
    bot.process_list(user_id)
    
    # 8. Экспорт в CSV
    print("\n[8] Пользователь экспортирует в CSV: /list_csv")
    bot.process_list_csv(user_id)
    
    # 9. Удаляем задачу
    print("\n[9] Пользователь удаляет задачу: /delete 5")
    bot.process_delete(user_id, 5)
    
    # 10. Финальный просмотр
    print("\n[10] Финальный просмотр: /list")
    bot.process_list(user_id)
    
    # === ВЫВОД ИСТОРИИ ЧАТА ===
    print_chat_history(bot)
    
    # === ВЫВОД СОДЕРЖИМОГО БАЗЫ ДАННЫХ ===
    print("\n" + "=" * 70)
    print("СОДЕРЖИМОЕ БАЗЫ ДАННЫХ (CSV)")
    print("=" * 70)
    
    # Показываем экспортированный файл
    filename = bot.export_to_csv()
    print(f"\nФайл: {filename}\n")
    
    with open(filename, "r", encoding="utf-8-sig") as f:
        print(f.read())
    
    print("\n" + "=" * 70)
    print("ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
    print("=" * 70)
    print("\nВ этом примере мы увидели:")
    print("  1. Регистрация пользователя (/start, /help)")
    print("  2. Создание задач (/add)")
    print("  3. Просмотр задач (/list, /my_tasks)")
    print("  4. Изменение статуса (/status)")
    print("  5. Удаление задач (/delete)")
    print("  6. Экспорт в CSV (/list_csv)")
    print("  7. Историю диалога и содержимое БД")


if __name__ == "__main__":
    run_demo()
