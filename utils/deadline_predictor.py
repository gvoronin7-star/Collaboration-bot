"""ML-предсказатель дедлайнов на основе истории задач."""

import logging
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Optional

from models import Task, TaskStatus, TaskPriority, db

logger = logging.getLogger(__name__)


class DeadlinePredictor:
    """Предсказатель дедлайнов на основе истории задач.
    
    Использует простую статистическую модель для предсказания
    реалистичного времени выполнения задачи на основе категории
    и приоритета.
    """
    
    def __init__(self):
        self.category_stats: dict[str, dict] = {}
        self.priority_stats: dict[int, dict] = {}
        self.global_avg_hours: float = 24.0  # Базовое значение - 24 часа
        self.is_trained: bool = False
    
    def train(self) -> None:
        """Обучение модели на исторических данных."""
        logger.info("Начало обучения модели предсказания дедлайнов")
        
        try:
            # Получаем завершённые задачи
            completed_tasks = [
                t for t in db.get_all_tasks_for_export()
                if t.status == TaskStatus.COMPLETED 
                and t.created_at 
                and t.deadline
            ]
            
            if not completed_tasks:
                logger.warning("Нет завершённых задач для обучения")
                self.is_trained = False
                return
            
            # Статистика по категориям
            category_times: defaultdict[str, list] = defaultdict(list)
            # Статистика по приоритетам
            priority_times: defaultdict[int, list] = defaultdict(list)
            # Общее время
            all_times: list[float] = []
            
            for task in completed_tasks:
                # Вычисляем время выполнения в часах
                if task.created_at and task.deadline:
                    delta = task.deadline - task.created_at
                    hours = delta.total_seconds() / 3600
                    
                    if hours > 0:  # Только положительные значения
                        all_times.append(hours)
                        
                        if task.category:
                            category_times[task.category].append(hours)
                        
                        priority_times[task.priority].append(hours)
            
            # Вычисление статистики по категориям
            for category, times in category_times.items():
                if times:
                    self.category_stats[category] = {
                        "avg": sum(times) / len(times),
                        "min": min(times),
                        "max": max(times),
                        "count": len(times),
                    }
            
            # Вычисление статистики по приоритетам
            for priority, times in priority_times.items():
                if times:
                    self.priority_stats[priority] = {
                        "avg": sum(times) / len(times),
                        "min": min(times),
                        "max": max(times),
                        "count": len(times),
                    }
            
            # Глобальное среднее
            if all_times:
                self.global_avg_hours = sum(all_times) / len(all_times)
            
            self.is_trained = True
            logger.info(
                f"Модель обновлена. Категорий: {len(self.category_stats)}, "
                f"Приоритетов: {len(self.priority_stats)}, "
                f"Среднее время: {self.global_avg_hours:.1f}ч"
            )
            
        except Exception as e:
            logger.error(f"Ошибка при обучении модели: {e}")
            self.is_trained = False
    
    def predict(self, category: Optional[str] = None, priority: int = TaskPriority.NORMAL) -> datetime:
        """Предсказание дедлайна для новой задачи.
        
        Args:
            category: Категория задачи.
            priority: Приоритет задачи (1-5).
            
        Returns:
            Предсказанная дата дедлайна.
        """
        if not self.is_trained:
            self.train()
        
        hours = self.global_avg_hours
        
        # Корректировка на основе категории
        if category and category in self.category_stats:
            cat_avg = self.category_stats[category]["avg"]
            # Взвешенное среднее между глобальным и категорийным
            weight = min(self.category_stats[category]["count"] / 10, 0.7)
            hours = hours * (1 - weight) + cat_avg * weight
        
        # Корректировка на основе приоритета
        if priority in self.priority_stats:
            pri_avg = self.priority_stats[priority]["avg"]
            weight = min(self.priority_stats[priority]["count"] / 10, 0.5)
            hours = hours * (1 - weight) + pri_avg * weight
        
        # Корректировка приоритета (выший приоритет = меньше времени)
        if priority == TaskPriority.CRITICAL:
            hours *= 0.5
        elif priority == TaskPriority.URGENT:
            hours *= 0.7
        elif priority == TaskPriority.HIGH:
            hours *= 0.85
        elif priority == TaskPriority.LOW:
            hours *= 1.3
        
        # Минимальное время - 1 час, максимальное - 30 дней
        hours = max(1, min(hours, 720))
        
        return datetime.now() + timedelta(hours=hours)
    
    def get_confidence(self, category: Optional[str] = None) -> float:
        """Получение уверенности модели для заданных параметров.
        
        Args:
            category: Категория задачи.
            
        Returns:
            Значение уверенности от 0 до 1.
        """
        if not self.is_trained:
            return 0.0
        
        confidence = 0.3  # Базовая уверенность
        
        if category and category in self.category_stats:
            count = self.category_stats[category]["count"]
            confidence += min(count / 50, 0.4)
        
        return min(confidence, 1.0)
    
    def get_statistics(self) -> dict:
        """Получение статистики модели.
        
        Returns:
            Словарь со статистикой.
        """
        return {
            "is_trained": self.is_trained,
            "global_avg_hours": self.global_avg_hours,
            "categories_count": len(self.category_stats),
            "priorities_count": len(self.priority_stats),
            "category_stats": self.category_stats,
            "priority_stats": self.priority_stats,
        }


# Глобальный экземпляр предиктора
_predictor: Optional[DeadlinePredictor] = None


def get_predictor() -> DeadlinePredictor:
    """Получение глобального экземпляра предиктора."""
    global _predictor
    if _predictor is None:
        _predictor = DeadlinePredictor()
    return _predictor


def predict_deadline(category: Optional[str] = None, priority: int = TaskPriority.NORMAL) -> datetime:
    """Удобная функция для предсказания дедлайна.
    
    Args:
        category: Категория задачи.
        priority: Приоритет задачи.
        
    Returns:
        Предсказанная дата дедлайна.
    """
    return get_predictor().predict(category, priority)


def train_model() -> None:
    """Обучение модели на актуальных данных."""
    get_predictor().train()


def get_model_stats() -> dict:
    """Получение статистики модели."""
    return get_predictor().get_statistics()
