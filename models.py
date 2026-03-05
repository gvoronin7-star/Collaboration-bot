"""ORM модели для базы данных бота."""

import sqlite3
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional


class TaskStatus:
    """Константы статусов задач."""
    NEW = "new"
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

    ALL_STATUSES = [NEW, PENDING, IN_PROGRESS, COMPLETED, CANCELLED]


class TaskPriority:
    """Константы приоритетов задач."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4
    CRITICAL = 5

    @staticmethod
    def get_display(priority: int) -> str:
        """Получение отображаемого названия приоритета."""
        names = {
            TaskPriority.LOW: "Низкий",
            TaskPriority.NORMAL: "Обычный",
            TaskPriority.HIGH: "Высокий",
            TaskPriority.URGENT: "Срочный",
            TaskPriority.CRITICAL: "Критический",
        }
        return names.get(priority, "Обычный")


@dataclass
class Category:
    """Модель категории задач."""
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    color: str = "#3498db"
    created_at: Optional[datetime] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "color": self.color,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_row(cls, row: tuple) -> "Category":
        return cls(
            id=row[0],
            name=row[1],
            description=row[2] if len(row) > 2 else "",
            color=row[3] if len(row) > 3 else "#3498db",
            created_at=datetime.fromisoformat(row[4]) if row[4] and len(row) > 4 else None,
        )


@dataclass
class Topic:
    """Модель топика."""
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    category_id: Optional[int] = None
    created_at: Optional[datetime] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category_id": self.category_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_row(cls, row: tuple) -> "Topic":
        return cls(
            id=row[0],
            name=row[1],
            description=row[2] if len(row) > 2 else "",
            category_id=row[3] if len(row) > 3 else None,
            created_at=datetime.fromisoformat(row[4]) if row[4] and len(row) > 4 else None,
        )
        

@dataclass
class Comment:
    """Модель комментария к задаче."""
    id: Optional[int] = None
    task_id: int = 0
    user_id: int = 0
    user_name: str = ""
    text: str = ""
    created_at: Optional[datetime] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "task_id": self.task_id,
            "user_id": self.user_id,
            "user_name": self.user_name,
            "text": self.text,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_row(cls, row: tuple) -> "Comment":
        return cls(
            id=row[0],
            task_id=row[1],
            user_id=row[2],
            user_name=row[3] if len(row) > 3 else "",
            text=row[4] if len(row) > 4 else "",
            created_at=datetime.fromisoformat(row[5]) if row[5] and len(row) > 5 else None,
        )


@dataclass
class Attachment:
    """Модель вложения к задаче."""
    id: Optional[int] = None
    task_id: int = 0
    file_id: str = ""
    file_type: str = ""
    file_name: Optional[str] = None
    uploaded_by: int = 0
    uploaded_at: Optional[datetime] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "task_id": self.task_id,
            "file_id": self.file_id,
            "file_type": self.file_type,
            "file_name": self.file_name,
            "uploaded_by": self.uploaded_by,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
        }

    @classmethod
    def from_row(cls, row: tuple) -> "Attachment":
        return cls(
            id=row[0],
            task_id=row[1],
            file_id=row[2],
            file_type=row[3] if len(row) > 3 else "",
            file_name=row[4] if len(row) > 4 else None,
            uploaded_by=row[5] if len(row) > 5 else 0,
            uploaded_at=datetime.fromisoformat(row[6]) if row[6] and len(row) > 6 else None,
        )


@dataclass
class Reminder:
    """Модель напоминания."""
    id: Optional[int] = None
    task_id: int = 0
    remind_at: Optional[datetime] = None
    is_sent: bool = False
    created_at: Optional[datetime] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "task_id": self.task_id,
            "remind_at": self.remind_at.isoformat() if self.remind_at else None,
            "is_sent": self.is_sent,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_row(cls, row: tuple) -> "Reminder":
        return cls(
            id=row[0],
            task_id=row[1],
            remind_at=datetime.fromisoformat(row[2]) if row[2] else None,
            is_sent=bool(row[3]) if len(row) > 3 else False,
            created_at=datetime.fromisoformat(row[4]) if row[4] and len(row) > 4 else None,
        )


@dataclass
class Task:
    """Модель задачи."""
    id: Optional[int] = None
    text: str = ""
    user_id: int = 0
    user_name: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    status: str = TaskStatus.NEW
    
    # Новые поля
    category: Optional[str] = None
    assignee_id: Optional[int] = None
    assignee_name: Optional[str] = None
    deadline: Optional[datetime] = None
    estimated_hours: Optional[float] = None
    topic_id: Optional[int] = None
    priority: int = TaskPriority.NORMAL

    def to_dict(self) -> dict[str, Any]:
        """Преобразование задачи в словарь."""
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

    @classmethod
    def from_row(cls, row: tuple) -> "Task":
        """Создание задачи из строки БД.
        
        Поддерживает обратную совместимость со старыми записями (6 колонок)
        и новой расширенной структурой (14 колонок).
        """
        # Базовая структура - 6 колонок: id, text, user_id, user_name, created_at, status
        task = cls(
            id=row[0],
            text=row[1],
            user_id=row[2],
            user_name=row[3] if len(row) > 3 else "",
            created_at=datetime.fromisoformat(row[4]) if row[4] else None,
            status=row[5] if len(row) > 5 else TaskStatus.NEW,
        )
        
        # Расширенная структура (14 колонок):
        # id, text, user_id, user_name, created_at, updated_at, status,
        # category, assignee_id, assignee_name, deadline, estimated_hours, topic_id, priority
        if len(row) >= 14:
            task.updated_at = datetime.fromisoformat(row[5]) if row[5] else None
            task.status = row[6] if row[6] else TaskStatus.NEW
            task.category = row[7]
            task.assignee_id = row[8]
            task.assignee_name = row[9]
            task.deadline = datetime.fromisoformat(row[10]) if row[10] else None
            task.estimated_hours = row[11]
            task.topic_id = row[12]
            task.priority = row[13] if row[13] else TaskPriority.NORMAL
        
        return task


class Database:
    """Класс для работы с базой данных."""

    def __init__(self, db_path: str = "bot.db"):
        """Инициализация базы данных.
        
        Args:
            db_path: Путь к файлу базы данных.
        """
        self.db_path = db_path
        self._connection: Optional[sqlite3.Connection] = None

    def connect(self) -> None:
        """Установка соединения с БД."""
        self._connection = sqlite3.connect(self.db_path)
        self._connection.row_factory = sqlite3.Row

    def close(self) -> None:
        """Закрытие соединения с БД."""
        if self._connection:
            self._connection.close()
            self._connection = None

    def create_tables(self) -> None:
        """Создание таблиц в БД."""
        cursor = self._connection.cursor()
        
        # Таблица задач (расширенная)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                user_name TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT,
                status TEXT DEFAULT 'new',
                category TEXT,
                assignee_id INTEGER,
                assignee_name TEXT,
                deadline TEXT,
                estimated_hours REAL,
                topic_id INTEGER,
                priority INTEGER DEFAULT 2
            )
        """)

        # Таблица пользователей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                created_at TEXT NOT NULL,
                is_admin INTEGER DEFAULT 0
            )
        """)

        # Таблица логов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                timestamp TEXT NOT NULL
            )
        """)

        # Таблица категорий
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                color TEXT DEFAULT '#3498db',
                created_at TEXT NOT NULL
            )
        """)

        # Таблица топиков
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                category_id INTEGER,
                created_at TEXT NOT NULL,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)

        # Таблица комментариев
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                user_name TEXT,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
            )
        """)

        # Таблица вложений
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                file_id TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_name TEXT,
                uploaded_by INTEGER NOT NULL,
                uploaded_at TEXT NOT NULL,
                FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
            )
        """)

        # Таблица напоминаний
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                remind_at TEXT NOT NULL,
                is_sent INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
            )
        """)

        self._connection.commit()

        # Создание индексов
        self.create_indexes()

    # === Категории ===

    def add_category(self, category: Category) -> int:
        """Добавление категории."""
        cursor = self._connection.cursor()
        created_at = category.created_at or datetime.now()
        cursor.execute(
            "INSERT INTO categories (name, description, color, created_at) VALUES (?, ?, ?, ?)",
            (category.name, category.description, category.color, created_at.isoformat())
        )
        self._connection.commit()
        return cursor.lastrowid

    def get_categories(self) -> list[Category]:
        """Получение всех категорий."""
        cursor = self._connection.cursor()
        cursor.execute("SELECT id, name, description, color, created_at FROM categories ORDER BY name")
        return [Category.from_row(row) for row in cursor.fetchall()]
        
    def get_category(self, category_id: int) -> Optional[Category]:
        """Получение категории по ID."""
        cursor = self._connection.cursor()
        cursor.execute("SELECT id, name, description, color, created_at FROM categories WHERE id = ?",
                       (category_id,))
        row = cursor.fetchone()
        return Category.from_row(row) if row else None
        
    def delete_category(self, category_id: int) -> bool:
        """Удаление категории."""
        cursor = self._connection.cursor()
        cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self._connection.commit()
        return cursor.rowcount > 0

    # === Топики ===

    def add_topic(self, topic: Topic) -> int:
        """Добавление топика."""
        cursor = self._connection.cursor()
        created_at = topic.created_at or datetime.now()
        cursor.execute(
            "INSERT INTO topics (name, description, category_id, created_at) VALUES (?, ?, ?, ?)",
            (topic.name, topic.description, topic.category_id, created_at.isoformat())
        )
        self._connection.commit()
        return cursor.lastrowid

    def get_topics(self, category_id: Optional[int] = None) -> list[Topic]:
        """Получение топиков."""
        cursor = self._connection.cursor()
        if category_id:
            cursor.execute(
                "SELECT id, name, description, category_id, created_at FROM topics WHERE category_id = ? ORDER BY name",
                (category_id,)
            )
        else:
            cursor.execute("SELECT id, name, description, category_id, created_at FROM topics ORDER BY name")
        return [Topic.from_row(row) for row in cursor.fetchall()]

    def delete_topic(self, topic_id: int) -> bool:
        """Удаление топика."""
        cursor = self._connection.cursor()
        cursor.execute("DELETE FROM topics WHERE id = ?", (topic_id,))
        self._connection.commit()
        return cursor.rowcount > 0

    # === Расширенные методы задач ===

    def add_task(self, task: Task) -> int:
        """Добавление задачи в БД."""
        cursor = self._connection.cursor()
        created_at = task.created_at or datetime.now()
        
        cursor.execute(
            """
            INSERT INTO tasks (text, user_id, user_name, created_at, updated_at, status, 
                              category, assignee_id, assignee_name, deadline, estimated_hours, 
                              topic_id, priority)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (task.text, task.user_id, task.user_name, created_at.isoformat(),
             created_at.isoformat(), task.status, task.category, task.assignee_id,
             task.assignee_name, task.deadline.isoformat() if task.deadline else None,
             task.estimated_hours, task.topic_id, task.priority)
        )
        
        self._connection.commit()
        return cursor.lastrowid

    def update_task(self, task: Task) -> bool:
        """Обновление задачи."""
        cursor = self._connection.cursor()
        task.updated_at = datetime.now()
        
        cursor.execute(
            """
            UPDATE tasks SET text = ?, status = ?, category = ?, assignee_id = ?, 
                           assignee_name = ?, deadline = ?, estimated_hours = ?, 
                           topic_id = ?, priority = ?, updated_at = ?
            WHERE id = ?
            """,
            (task.text, task.status, task.category, task.assignee_id, task.assignee_name,
             task.deadline.isoformat() if task.deadline else None, task.estimated_hours,
             task.topic_id, task.priority, task.updated_at.isoformat(), task.id)
        )
        self._connection.commit()
        return cursor.rowcount > 0

    def assign_task(self, task_id: int, assignee_id: int, assignee_name: str) -> bool:
        """Назначение ответственного за задачу."""
        cursor = self._connection.cursor()
        cursor.execute(
            "UPDATE tasks SET assignee_id = ?, assignee_name = ?, updated_at = ? WHERE id = ?",
            (assignee_id, assignee_name, datetime.now().isoformat(), task_id)
        )
        self._connection.commit()
        return cursor.rowcount > 0

    def set_deadline(self, task_id: int, deadline: datetime) -> bool:
        """Установка срока выполнения задачи."""
        cursor = self._connection.cursor()
        cursor.execute(
            "UPDATE tasks SET deadline = ?, updated_at = ? WHERE id = ?",
            (deadline.isoformat(), datetime.now().isoformat(), task_id)
        )
        self._connection.commit()
        return cursor.rowcount > 0

    def get_tasks(self, user_id: Optional[int] = None, 
                  status: Optional[str] = None,
                  category: Optional[str] = None,
                  assignee_id: Optional[int] = None,
                  topic_id: Optional[int] = None,
                  limit: int = 50, 
                  offset: int = 0) -> list[Task]:
        """Получение списка задач с расширенными фильтрами."""
        cursor = self._connection.cursor()
        
        query = """SELECT id, text, user_id, user_name, created_at, updated_at, status,
                          category, assignee_id, assignee_name, deadline, estimated_hours,
                          topic_id, priority 
                   FROM tasks WHERE 1=1"""
        params = []
        
        if user_id is not None:
            query += " AND user_id = ?"
            params.append(user_id)
        
        if status is not None:
            query += " AND status = ?"
            params.append(status)
        
        if category is not None:
            query += " AND category = ?"
            params.append(category)
        
        if assignee_id is not None:
            query += " AND assignee_id = ?"
            params.append(assignee_id)
        
        if topic_id is not None:
            query += " AND topic_id = ?"
            params.append(topic_id)
        
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        return [Task.from_row(row) for row in rows]

    def get_task(self, task_id: int) -> Optional[Task]:
        """Получение задачи по ID."""
        cursor = self._connection.cursor()
        cursor.execute(
            """SELECT id, text, user_id, user_name, created_at, updated_at, status,
                      category, assignee_id, assignee_name, deadline, estimated_hours,
                      topic_id, priority 
               FROM tasks WHERE id = ?""",
            (task_id,)
        )
        row = cursor.fetchone()

        return Task.from_row(row) if row else None

    def get_all_tasks_for_export(self) -> list[Task]:
        """Получение всех задач для экспорта."""
        cursor = self._connection.cursor()
        cursor.execute(
            """SELECT id, text, user_id, user_name, created_at, updated_at, status,
                      category, assignee_id, assignee_name, deadline, estimated_hours,
                      topic_id, priority 
               FROM tasks ORDER BY created_at DESC"""
        )
        rows = cursor.fetchall()
        return [Task.from_row(row) for row in rows]

    # === Комментарии ===

    def add_comment(self, comment: Comment) -> int:
        """Добавление комментария."""
        cursor = self._connection.cursor()
        created_at = comment.created_at or datetime.now()
        cursor.execute(
            "INSERT INTO comments (task_id, user_id, user_name, text, created_at) VALUES (?, ?, ?, ?, ?)",
            (comment.task_id, comment.user_id, comment.user_name, comment.text, created_at.isoformat())
        )
        self._connection.commit()
        return cursor.lastrowid

    def get_comments(self, task_id: int) -> list[Comment]:
        """Получение комментариев к задаче."""
        cursor = self._connection.cursor()
        cursor.execute(
            "SELECT id, task_id, user_id, user_name, text, created_at FROM comments WHERE task_id = ? ORDER BY created_at",
            (task_id,)
        )
        return [Comment.from_row(row) for row in cursor.fetchall()]

    def delete_comment(self, comment_id: int) -> bool:
        """Удаление комментария."""
        cursor = self._connection.cursor()
        cursor.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
        self._connection.commit()
        return cursor.rowcount > 0

    # === Вложения ===

    def add_attachment(self, attachment: Attachment) -> int:
        """Добавление вложения."""
        cursor = self._connection.cursor()
        uploaded_at = attachment.uploaded_at or datetime.now()
        cursor.execute(
            "INSERT INTO attachments (task_id, file_id, file_type, file_name, uploaded_by, uploaded_at) VALUES (?, ?, ?, ?, ?, ?)",
            (attachment.task_id, attachment.file_id, attachment.file_type, attachment.file_name,
             attachment.uploaded_by, uploaded_at.isoformat())
        )
        self._connection.commit()
        return cursor.lastrowid

    def get_attachments(self, task_id: int) -> list[Attachment]:
        """Получение вложений задачи."""
        cursor = self._connection.cursor()
        cursor.execute(
            "SELECT id, task_id, file_id, file_type, file_name, uploaded_by, uploaded_at FROM attachments WHERE task_id = ?",
            (task_id,)
        )
        return [Attachment.from_row(row) for row in cursor.fetchall()]

    def delete_attachment(self, attachment_id: int) -> bool:
        """Удаление вложения."""
        cursor = self._connection.cursor()
        cursor.execute("DELETE FROM attachments WHERE id = ?", (attachment_id,))
        self._connection.commit()
        return cursor.rowcount > 0

    # === Напоминания ===

    def add_reminder(self, reminder: Reminder) -> int:
        """Добавление напоминания."""
        cursor = self._connection.cursor()
        created_at = reminder.created_at or datetime.now()
        cursor.execute(
            "INSERT INTO reminders (task_id, remind_at, is_sent, created_at) VALUES (?, ?, ?, ?)",
            (reminder.task_id, reminder.remind_at.isoformat(), int(reminder.is_sent), created_at.isoformat())
        )
        self._connection.commit()
        return cursor.lastrowid

    def get_pending_reminders(self) -> list[Reminder]:
        """Получение неотправленных напоминаний."""
        cursor = self._connection.cursor()
        cursor.execute(
            "SELECT id, task_id, remind_at, is_sent, created_at FROM reminders WHERE is_sent = 0 ORDER BY remind_at"
        )
        return [Reminder.from_row(row) for row in cursor.fetchall()]

    def mark_reminder_sent(self, reminder_id: int) -> bool:
        """Отметка напоминания как отправленного."""
        cursor = self._connection.cursor()
        cursor.execute("UPDATE reminders SET is_sent = 1 WHERE id = ?", (reminder_id,))
        self._connection.commit()
        return cursor.rowcount > 0

    def delete_reminder(self, reminder_id: int) -> bool:
        """Удаление напоминания."""
        cursor = self._connection.cursor()
        cursor.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
        self._connection.commit()
        return cursor.rowcount > 0

    # === Базовые методы (для обратной совместимости) ===

    def update_task_status(self, task_id: int, status: str) -> bool:
        """Обновление статуса задачи."""
        cursor = self._connection.cursor()
        cursor.execute(
            "UPDATE tasks SET status = ?, updated_at = ? WHERE id = ?",
            (status, datetime.now().isoformat(), task_id)
        )
        self._connection.commit()
        return cursor.rowcount > 0

    def delete_task(self, task_id: int) -> bool:
        """Удаление задачи."""
        cursor = self._connection.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self._connection.commit()
        return cursor.rowcount > 0

    def get_task_count(self, user_id: Optional[int] = None) -> int:
        """Получение количества задач."""
        cursor = self._connection.cursor()
        
        if user_id is not None:
            cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id = ?", (user_id,))
        else:
            cursor.execute("SELECT COUNT(*) FROM tasks")
        
        return cursor.fetchone()[0]

    def add_user(self, user_id: int, username: str = "", 
                 first_name: str = "", last_name: str = "") -> None:
        """Добавление/обновление пользователя."""
        cursor = self._connection.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO users (user_id, username, first_name, last_name, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, username, first_name, last_name, datetime.now().isoformat())
        )
        self._connection.commit()

    def log_action(self, user_id: Optional[int], action: str, 
                   details: str = "") -> None:
        """Логирование действия пользователя."""
        cursor = self._connection.cursor()
        cursor.execute(
            "INSERT INTO logs (user_id, action, details, timestamp) VALUES (?, ?, ?, ?)",
            (user_id, action, details, datetime.now().isoformat())
        )
        self._connection.commit()

    def create_indexes(self) -> None:
        """Создание индексов для оптимизации запросов."""
        cursor = self._connection.cursor()
        
        # Индексы для таблицы задач
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_user_id ON tasks(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_category ON tasks(category)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_assignee_id ON tasks(assignee_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_created_at ON tasks(created_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_deadline ON tasks(deadline)")
        
        # Индексы для таблицы комментариев
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_comments_task_id ON comments(task_id)")
        
        # Индексы для таблицы напоминаний
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_reminders_task_id ON reminders(task_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_reminders_remind_at ON reminders(remind_at)")
        
        # Индексы для таблицы пользователей
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_user_id ON users(user_id)")
        
        self._connection.commit()


# Глобальный экземпляр базы данных
db = Database()
