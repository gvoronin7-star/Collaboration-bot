"""Утилиты для работы с категориями и топиками."""

from typing import Optional
from datetime import datetime

from models import Category, Topic, db


# Стандартные категории проектов
DEFAULT_CATEGORIES = [
    {"name": "Фронтенд", "description": "Задачи по разработке интерфейса", "color": "#3498db"},
    {"name": "Бэкенд", "description": "Задачи по разработке серверной части", "color": "#2ecc71"},
    {"name": "База данных", "description": "Задачи связанные с базой данных", "color": "#9b59b6"},
    {"name": "Дизайн", "description": "Задачи по дизайну и UX", "color": "#e74c3c"},
    {"name": "Тестирование", "description": "Задачи по тестированию", "color": "#f39c12"},
    {"name": "Документация", "description": "Задачи по документации", "color": "#1abc9c"},
    {"name": "DevOps", "description": "Задачи по развертыванию и инфраструктуре", "color": "#34495e"},
    {"name": "Прочее", "description": "Остальные задачи", "color": "#95a5a6"},
]


def create_default_categories() -> int:
    """Создание стандартных категорий.
    
    Returns:
        Количество созданных категорий.
    """
    count = 0
    for cat_data in DEFAULT_CATEGORIES:
        try:
            category = Category(
                name=cat_data["name"],
                description=cat_data["description"],
                color=cat_data["color"],
                created_at=datetime.now()
            )
            db.add_category(category)
            count += 1
        except Exception:
            pass  # Категория уже существует
    return count


def get_category_by_name(name: str) -> Optional[Category]:
    """Получение категории по названию.
    
    Args:
        name: Название категории.
        
    Returns:
        Категория или None.
    """
    categories = db.get_categories()
    for cat in categories:
        if cat.name.lower() == name.lower():
            return cat
    return None


def get_or_create_category(name: str, description: str = "", color: str = "#3498db") -> Category:
    """Получение или создание категории.
    
    Args:
        name: Название категории.
        description: Описание.
        color: Цвет.
        
    Returns:
        Существующая или новая категория.
    """
    existing = get_category_by_name(name)
    if existing:
        return existing
    
    category = Category(
        name=name,
        description=description,
        color=color,
        created_at=datetime.now()
    )
    category.id = db.add_category(category)
    return category


def get_categories_list() -> list[Category]:
    """Получение списка всех категорий.
    
    Returns:
        Список категорий.
    """
    return db.get_categories()


def delete_category_by_id(category_id: int) -> bool:
    """Удаление категории.
    
    Args:
        category_id: ID категории.
        
    Returns:
        True если удалено успешно.
    """
    return db.delete_category(category_id)


# === Топики ===

def create_default_topics() -> int:
    """Создание стандартных топиков.
    
    Returns:
        Количество созданных топиков.
    """
    # Сначала получаем ID категорий
    categories = db.get_categories()
    category_map = {cat.name: cat.id for cat in categories}
    
    default_topics = [
        {"name": "API", "category": "Бэкенд"},
        {"name": "Авторизация", "category": "Бэкенд"},
        {"name": "База данных", "category": "База данных"},
        {"name": "Миграции", "category": "База данных"},
        {"name": "Компоненты", "category": "Фронтенд"},
        {"name": "Стили", "category": "Фронтенд"},
        {"name": "Пользовательский интерфейс", "category": "Дизайн"},
        {"name": "Мокапы", "category": "Дизайн"},
        {"name": "Unit-тесты", "category": "Тестирование"},
        {"name": "Интеграционные тесты", "category": "Тестирование"},
    ]
    
    count = 0
    for topic_data in default_topics:
        category_id = category_map.get(topic_data["category"])
        if category_id:
            try:
                topic = Topic(
                    name=topic_data["name"],
                    category_id=category_id,
                    created_at=datetime.now()
                )
                db.add_topic(topic)
                count += 1
            except Exception:
                pass
    
    return count


def get_topics_by_category(category_id: Optional[int] = None) -> list[Topic]:
    """Получение топиков по категории.
    
    Args:
        category_id: ID категории (опционально).
        
    Returns:
        Список топиков.
    """
    return db.get_topics(category_id)


def create_topic(name: str, category_id: Optional[int] = None, description: str = "") -> Topic:
    """Создание топика.
    
    Args:
        name: Название топика.
        category_id: ID категории.
        description: Описание.
        
    Returns:
        Созданный топик.
    """
    topic = Topic(
        name=name,
        description=description,
        category_id=category_id,
        created_at=datetime.now()
    )
    topic.id = db.add_topic(topic)
    return topic


def delete_topic_by_id(topic_id: int) -> bool:
    """Удаление топика.
    
    Args:
        topic_id: ID топика.
        
    Returns:
        True если удалено успешно.
    """
    return db.delete_topic(topic_id)
