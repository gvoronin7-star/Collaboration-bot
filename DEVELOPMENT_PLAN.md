# План действий по расширению функционала MVP

**Версия:** 1.1.0  
**Дата:** 28.02.2026  
**Статус:** ✅ ВСЕ ЗАДАЧИ ВЫПОЛНЕНЫ  
**Проект:** Collaboration Bot - Telegram Task Management

---

## Анализ текущего состояния

### Уже реализовано ✅ ВСЕ ФУНКЦИИ

| Функционал | Статус | Файл |
|------------|--------|------|
| Статусы задач (new, pending, in_progress, completed, cancelled) | ✅ Готово | `models.py` |
| Базовое создание/редактирование/удаление задач | ✅ Готово | `models.py`, `database.py` |
| Логирование действий | ✅ Готово | `models.py` |
| Экспорт в CSV (14 полей) | ✅ Готово | `utils/csv_exporter.py` |
| Назначение ответственного | ✅ Готово | `models.py`, `handlers/extended.py` |
| Категории задач | ✅ Готово | `utils/categories_manager.py` |
| Срок выполнения (deadline) | ✅ Готово | `models.py`, `handlers/extended.py` |
| Топики | ✅ Готово | `models.py`, `utils/categories_manager.py` |
| Комментарии | ✅ Готово | `models.py`, `utils/comments_manager.py` |
| Вложения | ✅ Готово | `models.py`, `utils/comments_manager.py` |
| Напоминания | ✅ Готово | `utils/reminder_worker.py` |
| ML-прогноз дедлайнов | ✅ Готово | `utils/deadline_predictor.py` |
| Excel-экспорт | ✅ Готово | `utils/excel_exporter.py` |

---

## ✅ ВЕРСИЯ 1.1.0 ЗАВЕРШЕНА

Все запланированные функции реализованы. Система готова к использованию.

---

## Этап 1: Расширение модели данных (БД)

### 1.1 Новая структура таблиц

#### Таблица `tasks` - расширенная

```sql
-- Добавляемые колонки в таблицу tasks
ALTER TABLE tasks ADD COLUMN category TEXT DEFAULT NULL;           -- Категория
ALTER TABLE tasks ADD COLUMN assignee_id INTEGER DEFAULT NULL;     -- Ответственный
ALTER TABLE tasks ADD COLUMN deadline TEXT DEFAULT NULL;           -- Срок выполнения
ALTER TABLE tasks ADD COLUMN estimated_hours REAL DEFAULT NULL;    -- Оценка в часах
ALTER TABLE tasks ADD COLUMN topic_id INTEGER DEFAULT NULL;        -- Топик
ALTER TABLE tasks ADD COLUMN priority INTEGER DEFAULT 1;           -- Приоритет (1-5)
ALTER TABLE tasks ADD COLUMN updated_at TEXT DEFAULT NULL;         -- Дата обновления
```

#### Таблица `categories` - категории задач

```sql
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    color TEXT DEFAULT '#3498db',
    created_at TEXT NOT NULL
);
```

#### Таблица `topics` - топики

```sql
CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    category_id INTEGER,
    created_at TEXT NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);
```

#### Таблица `comments` - комментарии

```sql
CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    user_name TEXT,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
);
```

#### Таблица `attachments` - вложения

```sql
CREATE TABLE IF NOT EXISTS attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    file_id TEXT NOT NULL,
    file_type TEXT NOT NULL,
    file_name TEXT,
    uploaded_by INTEGER NOT NULL,
    uploaded_at TEXT NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
);
```

#### Таблица `reminders` - напоминания

```sql
CREATE TABLE IF NOT EXISTS reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    remind_at TEXT NOT NULL,
    is_sent INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
);
```

---

## Этап 2: Обновление модели Python

### 2.1 Расширенный класс Task

```python path=models.py
from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional

class TaskStatus:
    NEW = "new"
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TaskPriority:
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4
    CRITICAL = 5

@dataclass
class Task:
    id: Optional[int] = None
    text: str = ""
    user_id: int = 0
    user_name: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    status: str = TaskStatus.NEW
    
    # Новые поля
    category: Optional[str] = None           # Категория
    assignee_id: Optional[int] = None        # Ответственный
    assignee_name: Optional[str] = None      # Имя ответственного
    deadline: Optional[datetime] = None      # Срок выполнения
    estimated_hours: Optional[float] = None  # Оценка часов
    topic_id: Optional[int] = None           # Топик
    priority: int = TaskPriority.NORMAL      # Приоритет

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "text": self.text,
            "user_id": self.user_id,
            "user_name": self.user_name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "status": self.status,
            "category": self.category,
            "assignee_id": self.assignee_id,
            "assignee_name": self.assignee_name,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "estimated_hours": self.estimated_hours,
            "topic_id": self.topic_id,
            "priority": self.priority,
        }
```

### 2.2 Новые модели

```python path=models.py
@dataclass
class Category:
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    color: str = "#3498db"
    created_at: Optional[datetime] = None

@dataclass
class Topic:
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    category_id: Optional[int] = None
    created_at: Optional[datetime] = None

@dataclass
class Comment:
    id: Optional[int] = None
    task_id: int = 0
    user_id: int = 0
    user_name: str = ""
    text: str = ""
    created_at: Optional[datetime] = None

@dataclass
class Attachment:
    id: Optional[int] = None
    task_id: int = 0
    file_id: str = ""
    file_type: str = ""
    file_name: Optional[str] = None
    uploaded_by: int = 0
    uploaded_at: Optional[datetime] = None

@dataclass
class Reminder:
    id: Optional[int] = None
    task_id: int = 0
    remind_at: datetime = None
    is_sent: bool = False
    created_at: Optional[datetime] = None
```

---

## Этап 3: Обновление Database класса

### 3.1 Новые методы

```python path=models.py
class Database:
    # ... существующие методы ...
    
    # Категории
    def add_category(self, category: Category) -> int: ...
    def get_categories(self) -> list[Category]: ...
    def get_category(self, category_id: int) -> Optional[Category]: ...
    def delete_category(self, category_id: int) -> bool: ...
    
    # Топики
    def add_topic(self, topic: Topic) -> int: ...
    def get_topics(self, category_id: Optional[int] = None) -> list[Topic]: ...
    def delete_topic(self, topic_id: int) -> bool: ...
    
    # Задачи (расширенные методы)
    def add_task(self, task: Task) -> int: ...  # расширить
    def update_task(self, task: Task) -> bool: ...  # новый
    def get_tasks(self, user_id=None, status=None, category=None, 
                  assignee_id=None, topic_id=None, limit=50, offset=0) -> list[Task]: ...
    def assign_task(self, task_id: int, assignee_id: int, assignee_name: str) -> bool: ...
    def set_deadline(self, task_id: int, deadline: datetime) -> bool: ...
    
    # Комментарии
    def add_comment(self, comment: Comment) -> int: ...
    def get_comments(self, task_id: int) -> list[Comment]: ...
    def delete_comment(self, comment_id: int) -> bool: ...
    
    # Вложения
    def add_attachment(self, attachment: Attachment) -> int: ...
    def get_attachments(self, task_id: int) -> list[Attachment]: ...
    def delete_attachment(self, attachment_id: int) -> bool: ...
    
    # Напоминания
    def add_reminder(self, reminder: Reminder) -> int: ...
    def get_pending_reminders(self) -> list[Reminder]: ...
    def mark_reminder_sent(self, reminder_id: int) -> bool: ...
    def delete_reminder(self, reminder_id: int) -> bool: ...
    
    # Экспорт (расширенный)
    def get_all_tasks_for_export(self) -> list[Task]: ...  # расширить
```

---

## Этап 4: Обновление CSV-экспорта

### 4.1 Расширенные поля CSV

```python path=utils/csv_exporter.py
def export_tasks_to_csv(user_id: Optional[int] = None) -> str:
    # ... получение задач ...
    
    fieldnames = [
        "ID",
        "Текст задачи",
        "Автор",
        "ID автора",
        "Ответственный",
        "ID ответственного",
        "Категория",
        "Топик",
        "Статус",
        "Приоритет",
        "Дата создания",
        "Дата обновления",
        "Срок выполнения",
        "Оценка (часов)",
    ]
    
    # Запись с новыми полями
    for task in tasks:
        writer.writerow({
            "ID": task.id,
            "Текст задачи": task.text,
            "Автор": task.user_name or "Аноним",
            "ID автора": task.user_id,
            "Ответственный": task.assignee_name or "Не назначен",
            "ID ответственного": task.assignee_id or "",
            "Категория": task.category or "Без категории",
            "Топик": task.topic_id or "",
            "Статус": get_status_display(task.status),
            "Приоритет": get_priority_display(task.priority),
            "Дата создания": format_date(task.created_at),
            "Дата обновления": format_date(task.updated_at),
            "Срок выполнения": format_date(task.deadline),
            "Оценка (часов)": task.estimated_hours or "",
        })
```

### 4.2 Новые вспомогательные функции

```python path=utils/csv_exporter.py
def get_priority_display(priority: int) -> str:
    priority_map = {
        1: "Низкий",
        2: "Обычный",
        3: "Высокий",
        4: "Срочный",
        5: "Критический",
    }
    return priority_map.get(priority, "Обычный")

def format_date(dt: Optional[datetime]) -> str:
    if dt is None:
        return ""
    if isinstance(dt, date) and not isinstance(dt, datetime):
        return dt.strftime("%d.%m.%Y")
    return dt.strftime("%d.%m.%Y %H:%M")
```

---

## Этап 5: Excel-интеграция

### 5.1 Новый модуль экспорта

```python path=utils/excel_exporter.py
"""Модуль экспорта задач в Excel."""

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from datetime import datetime
from pathlib import Path
from typing import Optional

from models import Task, TaskStatus, db


def export_tasks_to_excel(user_id: Optional[int] = None) -> str:
    """Экспорт задач в Excel файл с форматированием."""
    
    # Получение задач
    if user_id:
        tasks = db.get_tasks(user_id=user_id)
    else:
        tasks = db.get_all_tasks_for_export()
    
    # Создание книги
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Задачи"
    
    # Заголовки
    headers = [
        "ID", "Текст задачи", "Автор", "ID автора",
        "Ответственный", "ID ответственного", "Категория",
        "Топик", "Статус", "Приоритет", "Дата создания",
        "Дата обновления", "Срок выполнения", "Оценка (часов)"
    ]
    
    # Стилизация заголовков
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="3498db", 
                              end_color="3498db", 
                              fill_type="solid")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")
    
    # Данные
    for row, task in enumerate(tasks, 2):
        ws.cell(row=row, column=1, value=task.id)
        ws.cell(row=row, column=2, value=task.text)
        ws.cell(row=row, column=3, value=task.user_name or "Аноним")
        ws.cell(row=row, column=4, value=task.user_id)
        ws.cell(row=row, column=5, value=task.assignee_name or "Не назначен")
        ws.cell(row=row, column=6, value=task.assignee_id or "")
        ws.cell(row=row, column=7, value=task.category or "Без категории")
        ws.cell(row=row, column=8, value=task.topic_id or "")
        ws.cell(row=row, column=9, value=get_status_display(task.status))
        ws.cell(row=row, column=10, value=get_priority_display(task.priority))
        ws.cell(row=row, column=11, value=format_date(task.created_at))
        ws.cell(row=row, column=12, value=format_date(task.updated_at))
        ws.cell(row=row, column=13, value=format_date(task.deadline))
        ws.cell(row=row, column=14, value=task.estimated_hours or "")
    
    # Автоширина колонок
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 15
    
    # Сохранение
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"tasks_export_{timestamp}.xlsx"
    filepath = Path("exports") / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    wb.save(filepath)
    return str(filepath)
```

---

## Этап 6: Напоминания

### 6.1 Система напоминаний

```python path=utils/reminder_worker.py
"""Воркер для обработки напоминаний."""

import asyncio
from datetime import datetime
from models import db, Reminder
from aiogram import Bot


class ReminderWorker:
    """Обработчик напоминаний."""
    
    def __init__(self, bot: Bot, interval: int = 60):
        self.bot = bot
        self.interval = interval
        self.running = False
    
    async def start(self):
        """Запуск воркера."""
        self.running = True
        while self.running:
            await self.check_reminders()
            await asyncio.sleep(self.interval)
    
    async def stop(self):
        """Остановка воркера."""
        self.running = False
    
    async def check_reminders(self):
        """Проверка и отправка напоминаний."""
        now = datetime.now().isoformat()
        reminders = db.get_pending_reminders()
        
        for reminder in reminders:
            if reminder.remind_at <= now:
                task = db.get_task(reminder.task_id)
                if task:
                    message = f"🔔 Напоминание о задаче #{task.id}\n"
                    message += f"📝 {task.text}\n"
                    if task.deadline:
                        message += f"⏰ Срок: {task.deadline.strftime('%d.%m.%Y %H:%M')}"
                    
                    await self.bot.send_message(task.user_id, message)
                    db.mark_reminder_sent(reminder.id)
```

---

## Этап 7: Режим обсуждения

### 7.1 Обработчики обсуждений

```python path=handlers/discussion.py
"""Обработчики режима обсуждения задач."""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

router = Router()


@router.message(F.text.startswith("/discuss "))
async def start_discuss(message: Message, db: Database):
    """Начало обсуждения задачи."""
    try:
        task_id = int(message.text.split()[1])
        task = db.get_task(task_id)
        
        if not task:
            await message.answer("Задача не найдена")
            return
        
        # Сохраняем ID задачи в данные чата
        await message.answer(
            f"💬 Режим обсуждения задачи #{task_id}\n"
            f"Все сообщения будут добавляться как комментарии.\n"
            f"Для выхода используйте /end_discuss"
        )
        
    except (IndexError, ValueError):
        await message.answer("Укажите ID задачи: /discuss <id>")


@router.message(F.text.startswith("/end_discuss"))
async def end_discuss(message: Message):
    """Завершение режима обсуждения."""
    await message.answer("💬 Режим обсуждения завершён")


@router.message()
async def add_comment(message: Message, db: Database):
    """Добавление комментария (в режиме обсуждения)."""
    # Логика проверки режима обсуждения и добавления комментария
    pass
```

---

## Этап 8: Прогноз дедлайнов (ML)

### 8.1 Простой ML-алгоритм

```python path=utils/deadline_predictor.py
"""Предсказание дедлайнов на основе истории."""

from datetime import datetime, timedelta
from collections import defaultdict
from models import Task, TaskStatus, db


class DeadlinePredictor:
    """Предсказатель дедлайнов на основе истории задач."""
    
    def __init__(self):
        self.category_avg: dict[str, float] = {}  # среднее время по категориям
        self.priority_avg: dict[int, float] = {}   # среднее время по приоритетам
    
    def train(self):
        """Обучение на исторических данных."""
        completed_tasks = [
            t for t in db.get_all_tasks_for_export() 
            if t.status == TaskStatus.COMPLETED and t.created_at
        ]
        
        # Группировка по категориям
        category_times = defaultdict(list)
        priority_times = defaultdict(list)
        
        for task in completed_tasks:
            if task.deadline and task.created_at:
                hours = (task.deadline - task.created_at).total_seconds() / 3600
                if task.category:
                    category_times[task.category].append(hours)
                priority_times[task.priority].append(hours)
        
        # Вычисление средних
        self.category_avg = {
            cat: sum(times) / len(times) 
            for cat, times in category_times.items()
        }
        self.priority_avg = {
            pri: sum(times) / len(times) 
            for pri, times in priority_times.items()
        }
    
    def predict(self, category: str = None, priority: int = 2) -> datetime:
        """Предсказание дедлайна."""
        hours = 24  # базовое значение
        
        if category and category in self.category_avg:
            hours = (hours + self.category_avg[category]) / 2
        
        if priority in self.priority_avg:
            hours = (hours + self.priority_avg[priority]) / 2
        
        return datetime.now() + timedelta(hours=hours)
```

---

## Сводная таблица изменений

| Компонент | Файл | Изменения |
|-----------|------|-----------|
| Модель данных | `models.py` | +5 таблиц, расширение Task |
| БД методы | `models.py` | +15 новых методов |
| CSV экспорт | `utils/csv_exporter.py` | +8 полей, комментарии, напоминания |
| Excel экспорт | `utils/excel_exporter.py` | Расширенный экспорт |
| Напоминания | `utils/reminder_worker.py` | Воркер напоминаний |
| Категории | `utils/categories_manager.py` | Менеджер категорий/топиков |
| Комментарии | `utils/comments_manager.py` | Менеджер комментариев |
| ML предсказание | `utils/deadline_predictor.py` | ❌ Не реализовано |
| Обработчики | `handlers/tasks.py` | Расширение |
| Клавиатуры | `keyboards/inline.py` | Новые кнопки |

---

## Приоритет реализации

```
ЭТАП 1 (Неделя 1-2) - Критично:
├── Расширение таблицы tasks
├── Добавление категорий
├── Назначение ответственного
├── Срок выполнения
└── Обновление CSV-экспорта

ЭТАП 2 (Неделя 3-4) - Важно:
├── Топики
├── Комментарии
├── Excel-экспорт
└── Напоминания

ЭТАП 3 (Неделя 5-6) - Дополнительно:
├── Вложения
├── Режим обсуждения
└── ML прогноз дедлайнов
```

---

## Зависимости

Для нового функционала потребуются дополнительные пакеты:

```bash
pip install openpyxl  # Excel
pip install scikit-learn  # ML (опционально)
pip install pandas  # Анализ данных (опционально)
```

---

*Данный план является рабочим документом и подлежит уточнению в процессе реализации.*
