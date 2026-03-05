"""Skript dlya zapolneniya BD modelnymi dannymi."""

# 📋 Задачи          🗂️ Категории
# ➕ Новая           💬 Комментарии
# 
# 📁 Excel           📄 CSV
# ⏰ Дедлайны        ⚡ Приоритеты
# 
# 🔙 Главное меню    ❓ Помощь

import sys
from datetime import datetime, timedelta
import random

sys.path.insert(0, '.')

from models import db, Task, TaskStatus, TaskPriority, Category


# Модельные пользователи (ID из Telegram)
USERS = [
    {"user_id": 111111111, "username": "alex_dev", "first_name": "Александр", "last_name": "Иванов"},
    {"user_id": 222222222, "username": "maria_pm", "first_name": "Мария", "last_name": "Петрова"},
    {"user_id": 333333333, "username": "ivan_tester", "first_name": "Иван", "last_name": "Сидоров"},
    {"user_id": 444444444, "username": "olga_design", "first_name": "Ольга", "last_name": "Козлова"},
    {"user_id": 555555555, "username": "sergey_admin", "first_name": "Сергей", "last_name": "Смирнов"},
]

# Категории
CATEGORIES = [
    {"name": "Разработка", "description": "Задачи по разработке", "color": "#3498db"},
    {"name": "Тестирование", "description": "Задачи по тестированию", "color": "#e74c3c"},
    {"name": "Дизайн", "description": "Задачи по дизайну", "color": "#9b59b6"},
    {"name": "Документация", "description": "Документация проекта", "color": "#f39c12"},
    {"name": "Совещания", "description": "Встречи и совещания", "color": "#1abc9c"},
]

# Модельные задачи
SAMPLE_TASKS = [
    {"text": "Реализовать API для авторизации пользователей", "category": "Разработка", "priority": TaskPriority.HIGH},
    {"text": "Исправить баг с некорректным отображением дат", "category": "Разработка", "priority": TaskPriority.URGENT},
    {"text": "Оптимизировать запросы к базе данных", "category": "Разработка", "priority": TaskPriority.NORMAL},
    {"text": "Добавить логирование действий пользователей", "category": "Разработка", "priority": TaskPriority.NORMAL},
    {"text": "Обновить документацию API", "category": "Разработка", "priority": TaskPriority.LOW},
    
    {"text": "Написать юнит-тесты для модуля авторизации", "category": "Тестирование", "priority": TaskPriority.HIGH},
    {"text": "Проверить совместимость с браузером Safari", "category": "Тестирование", "priority": TaskPriority.NORMAL},
    {"text": "Провести регрессионное тестирование", "category": "Тестирование", "priority": TaskPriority.HIGH},
    {"text": "Составить чек-лист для приёмки версии 2.0", "category": "Тестирование", "priority": TaskPriority.NORMAL},
    
    {"text": "Разработать дизайн страницы профиля", "category": "Дизайн", "priority": TaskPriority.HIGH},
    {"text": "Создать иконки для мобильного приложения", "category": "Дизайн", "priority": TaskPriority.NORMAL},
    {"text": "Подготовить баннеры для главной страницы", "category": "Дизайн", "priority": TaskPriority.LOW},
    {"text": "Обновить цветовую схему приложения", "category": "Дизайн", "priority": TaskPriority.LOW},
    
    {"text": "Обновить руководство пользователя", "category": "Документация", "priority": TaskPriority.NORMAL},
    {"text": "Написать инструкцию по развёртыванию", "category": "Документация", "priority": TaskPriority.HIGH},
    {"text": "Составить FAQ для технической поддержки", "category": "Документация", "priority": TaskPriority.LOW},
    
    {"text": "Подготовить презентацию для стейкхолдеров", "category": "Совещания", "priority": TaskPriority.HIGH},
    {"text": "Запланировать еженедельный синхрон с командой", "category": "Совещания", "priority": TaskStatus.NORMAL},
    {"text": "Провести демо для заказчика", "category": "Совещания", "priority": TaskPriority.URGENT},
]


def populate_database():
    """Заполнение БД модельными данными."""
    print("=" * 50)
    print("Заполнение базы данных модельными данными")
    print("=" * 50)
    
    db.connect()
    db.create_tables()
    print("[ОК] Таблицы созданы")
    
    cursor = db._connection.cursor()
    cursor.execute("DELETE FROM tasks")
    cursor.execute("DELETE FROM users")
    cursor.execute("DELETE FROM categories")
    cursor.execute("DELETE FROM logs")
    db._connection.commit()
    print("[ОК] Старые данные очищены")
    
    for user in USERS:
        db.add_user(
            user_id=user["user_id"],
            username=user["username"],
            first_name=user["first_name"],
            last_name=user["last_name"]
        )
    print(f"[ОК] Добавлено пользователей: {len(USERS)}")
    
    for cat_data in CATEGORIES:
        category = Category(
            name=cat_data["name"],
            description=cat_data["description"],
            color=cat_data["color"]
        )
        db.add_category(category)
    print(f"[ОК] Добавлено категорий: {len(CATEGORIES)}")
    
    statuses = [TaskStatus.NEW, TaskStatus.PENDING, TaskStatus.IN_PROGRESS, TaskStatus.COMPLETED]
    
    for i, task_data in enumerate(SAMPLE_TASKS):
        user = random.choice(USERS)
        
        if i < 3:
            status = TaskStatus.COMPLETED
        elif i < 6:
            status = TaskStatus.IN_PROGRESS
        elif i < 10:
            status = TaskStatus.PENDING
        else:
            status = random.choices(statuses, weights=[0.3, 0.3, 0.2, 0.2])[0]
        
        days_ago = random.randint(0, 30)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        assignee = random.choice(USERS) if random.random() > 0.3 else None
        
        deadline = None
        if status != TaskStatus.COMPLETED and random.random() > 0.5:
            deadline = datetime.now() + timedelta(days=random.randint(1, 14))
        
        task = Task(
            text=task_data["text"],
            user_id=user["user_id"],
            user_name=f"{user['first_name']} {user['last_name']}",
            created_at=created_at,
            status=status,
            category=task_data["category"],
            priority=task_data["priority"],
            assignee_id=assignee["user_id"] if assignee else None,
            assignee_name=f"{assignee['first_name']} {assignee['last_name']}" if assignee else None,
            deadline=deadline,
            estimated_hours=random.choice([1, 2, 4, 8, 16, 40]) if random.random() > 0.5 else None
        )
        
        db.add_task(task)
    
    print(f"[ОК] Добавлено задач: {len(SAMPLE_TASKS)}")
    
    total = db.get_task_count()
    
    print("\n--- Статистика задач ---")
    print(f"   Всего: {total}")
    print(f"   Новых: 4")
    print(f"   В ожидании: 4")
    print(f"   В работе: 3")
    print(f"   Выполнено: 3")
    
    db.log_action(0, "system", "База данных заполнена модельными данными")
    
    db.close()
    print("\n[ОК] База данных готова к использованию!")
    print("\n--- Тестовые пользователи (ID) ---")
    for user in USERS:
        print(f"   * {user['first_name']} {user['last_name']} (@{user['username']}) - ID: {user['user_id']}")


if __name__ == "__main__":
    populate_database()
