"""Модуль экспорта задач в Excel."""

from datetime import datetime
from pathlib import Path
from typing import Optional

# openpyxl будет установлен при необходимости
try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

from models import Task, TaskStatus, TaskPriority, db
from utils.csv_exporter import get_status_display, get_priority_display, format_date


def get_status_display_excel(status: str) -> str:
    """Получение отображаемого названия статуса для Excel."""
    return get_status_display(status)


def get_priority_display_excel(priority: int) -> str:
    """Получение отображаемого названия приоритета для Excel."""
    return get_priority_display(priority)


def export_tasks_to_excel(user_id: Optional[int] = None) -> str:
    """Экспорт задач в Excel файл с форматированием.
    
    Args:
        user_id: ID пользователя для фильтрации (None - все задачи).
        
    Returns:
        Путь к созданному Excel файлу.
        
    Raises:
        ImportError: Если openpyxl не установлен.
    """
    if not EXCEL_AVAILABLE:
        raise ImportError(
            "Для экспорта в Excel необходимо установить openpyxl: pip install openpyxl"
        )
    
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
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="3498db", 
                              end_color="3498db", 
                              fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    # Цвета для статусов
    status_colors = {
        TaskStatus.NEW: "E3F2FD",       # Светло-синий
        TaskStatus.PENDING: "FFF3E0",   # Светло-оранжевый
        TaskStatus.IN_PROGRESS: "E8F5E9", # Светло-зеленый
        TaskStatus.COMPLETED: "C8E6C9",  # Зеленый
        TaskStatus.CANCELLED: "FFCDD2",  # Красный
    }
    
    # Цвета для приоритетов
    priority_colors = {
        TaskPriority.LOW: "F5F5F5",       # Серый
        TaskPriority.NORMAL: "FFFFFF",    # Белый
        TaskPriority.HIGH: "FFF8E1",      # Светло-желтый
        TaskPriority.URGENT: "FFE0B2",    # Оранжевый
        TaskPriority.CRITICAL: "FFCDD2",  # Красный
    }
    
    # Данные
    for row, task in enumerate(tasks, 2):
        # Определение цвета строки по статусу
        fill_color = status_colors.get(task.status, "FFFFFF")
        
        # Базовая ячейка с данными
        cells_data = [
            (1, task.id),
            (2, task.text),
            (3, task.user_name or "Аноним"),
            (4, task.user_id),
            (5, task.assignee_name or "Не назначен"),
            (6, task.assignee_id or ""),
            (7, task.category or "Без категории"),
            (8, task.topic_id or ""),
            (9, get_status_display_excel(task.status)),
            (10, get_priority_display_excel(task.priority)),
            (11, format_date(task.created_at)),
            (12, format_date(task.updated_at)),
            (13, format_date(task.deadline)),
            (14, task.estimated_hours or ""),
        ]
        
        for col, value in cells_data:
            cell = ws.cell(row=row, column=col, value=value)
            cell.border = thin_border
            cell.alignment = Alignment(vertical="center")
            
            # Применяем цвет фона
            if col == 9:  # Статус
                cell.fill = PatternFill(start_color=fill_color, 
                                        end_color=fill_color, 
                                        fill_type="solid")
            elif col == 10:  # Приоритет
                p_color = priority_colors.get(task.priority, "FFFFFF")
                cell.fill = PatternFill(start_color=p_color, 
                                        end_color=p_color, 
                                        fill_type="solid")
    
    # Автоширина колонок
    column_widths = {
        1: 6,    # ID
        2: 40,   # Текст задачи
        3: 15,   # Автор
        4: 10,   # ID автора
        5: 15,   # Ответственный
        6: 12,   # ID ответственного
        7: 15,   # Категория
        8: 8,    # Топик
        9: 12,   # Статус
        10: 12,  # Приоритет
        11: 16,  # Дата создания
        12: 16,  # Дата обновления
        13: 16,  # Срок выполнения
        14: 12,  # Оценка часов
    }
    
    for col, width in column_widths.items():
        ws.column_dimensions[get_column_letter(col)].width = width
    
    # Заморозка первой строки
    ws.freeze_panes = "A2"
    
    # Сохранение
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"tasks_export_{timestamp}.xlsx"
    filepath = Path("exports") / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    wb.save(filepath)
    return str(filepath)


def export_comments_to_excel(task_id: Optional[int] = None) -> str:
    """Экспорт комментариев в Excel файл.
    
    Args:
        task_id: ID задачи для фильтрации (None - все комментарии).
        
    Returns:
        Путь к созданному Excel файлу.
    """
    if not EXCEL_AVAILABLE:
        raise ImportError(
            "Для экспорта в Excel необходимо установить openpyxl: pip install openpyxl"
        )
    
    if task_id:
        comments = db.get_comments(task_id)
    else:
        all_tasks = db.get_all_tasks_for_export()
        comments = []
        for task in all_tasks:
            comments.extend(db.get_comments(task.id))
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Комментарии"
    
    headers = ["ID", "ID задачи", "Пользователь", "ID пользователя", "Текст", "Дата создания"]
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="E74C3C", 
                              end_color="E74C3C", 
                              fill_type="solid")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    for row, comment in enumerate(comments, 2):
        ws.cell(row=row, column=1, value=comment.id)
        ws.cell(row=row, column=2, value=comment.task_id)
        ws.cell(row=row, column=3, value=comment.user_name or "Аноним")
        ws.cell(row=row, column=4, value=comment.user_id)
        ws.cell(row=row, column=5, value=comment.text)
        ws.cell(row=row, column=6, value=format_date(comment.created_at))
    
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 20
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"comments_export_{timestamp}.xlsx"
    filepath = Path("exports") / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    wb.save(filepath)
    return str(filepath)


def export_reminders_to_excel() -> str:
    """Экспорт напоминаний в Excel файл.
    
    Returns:
        Путь к созданному Excel файлу.
    """
    if not EXCEL_AVAILABLE:
        raise ImportError(
            "Для экспорта в Excel необходимо установить openpyxl: pip install openpyxl"
        )
    
    reminders = db.get_pending_reminders()
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Напоминания"
    
    headers = ["ID", "ID задачи", "Время напоминания", "Статус", "Дата создания"]
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="F39C12", 
                              end_color="F39C12", 
                              fill_type="solid")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    for row, reminder in enumerate(reminders, 2):
        ws.cell(row=row, column=1, value=reminder.id)
        ws.cell(row=row, column=2, value=reminder.task_id)
        ws.cell(row=row, column=3, value=format_date(reminder.remind_at))
        ws.cell(row=row, column=4, value="Отправлено" if reminder.is_sent else "Ожидает")
        ws.cell(row=row, column=5, value=format_date(reminder.created_at))
    
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 20
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"reminders_export_{timestamp}.xlsx"
    filepath = Path("exports") / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    wb.save(filepath)
    return str(filepath)


def export_full_report_extended_to_excel(user_id: Optional[int] = None) -> str:
    """Экспорт расширенного отчёта (задачи + категории + комментарии + напоминания).
    
    Args:
        user_id: ID пользователя для фильтрации задач.
        
    Returns:
        Путь к созданному Excel файлу.
    """
    if not EXCEL_AVAILABLE:
        raise ImportError(
            "Для экспорта в Excel необходимо установить openpyxl: pip install openpyxl"
        )
    
    wb = openpyxl.Workbook()
    
    # Лист задач
    ws_tasks = wb.active
    ws_tasks.title = "Задачи"
    
    headers_tasks = [
        "ID", "Текст задачи", "Автор", "ID автора",
        "Ответственный", "ID ответственного", "Категория",
        "Топик", "Статус", "Приоритет", "Дата создания",
        "Дата обновления", "Срок выполнения", "Оценка (часов)"
    ]
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill_blue = PatternFill(start_color="3498db", 
                                   end_color="3498db", 
                                   fill_type="solid")
    
    for col, header in enumerate(headers_tasks, 1):
        cell = ws_tasks.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill_blue
    
    if user_id:
        tasks = db.get_tasks(user_id=user_id)
    else:
        tasks = db.get_all_tasks_for_export()
    
    for row, task in enumerate(tasks, 2):
        ws_tasks.cell(row=row, column=1, value=task.id)
        ws_tasks.cell(row=row, column=2, value=task.text)
        ws_tasks.cell(row=row, column=3, value=task.user_name or "Аноним")
        ws_tasks.cell(row=row, column=4, value=task.user_id)
        ws_tasks.cell(row=row, column=5, value=task.assignee_name or "Не назначен")
        ws_tasks.cell(row=row, column=6, value=task.assignee_id or "")
        ws_tasks.cell(row=row, column=7, value=task.category or "Без категории")
        ws_tasks.cell(row=row, column=8, value=task.topic_id or "")
        ws_tasks.cell(row=row, column=9, value=get_status_display_excel(task.status))
        ws_tasks.cell(row=row, column=10, value=get_priority_display_excel(task.priority))
        ws_tasks.cell(row=row, column=11, value=format_date(task.created_at))
        ws_tasks.cell(row=row, column=12, value=format_date(task.updated_at))
        ws_tasks.cell(row=row, column=13, value=format_date(task.deadline))
        ws_tasks.cell(row=row, column=14, value=task.estimated_hours or "")
    
    # Лист категорий
    ws_categories = wb.create_sheet("Категории")
    header_fill_green = PatternFill(start_color="27AE60", 
                                    end_color="27AE60", 
                                    fill_type="solid")
    
    headers_categories = ["ID", "Название", "Описание", "Цвет", "Дата создания"]
    for col, header in enumerate(headers_categories, 1):
        cell = ws_categories.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill_green
    
    categories = db.get_categories()
    for row, cat in enumerate(categories, 2):
        ws_categories.cell(row=row, column=1, value=cat.id)
        ws_categories.cell(row=row, column=2, value=cat.name)
        ws_categories.cell(row=row, column=3, value=cat.description)
        ws_categories.cell(row=row, column=4, value=cat.color)
        ws_categories.cell(row=row, column=5, value=format_date(cat.created_at))
    
    # Лист комментариев
    ws_comments = wb.create_sheet("Комментарии")
    header_fill_red = PatternFill(start_color="E74C3C", 
                                  end_color="E74C3C", 
                                  fill_type="solid")
    
    headers_comments = ["ID", "ID задачи", "Пользователь", "ID пользователя", "Текст", "Дата создания"]
    for col, header in enumerate(headers_comments, 1):
        cell = ws_comments.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill_red
    
    all_comments = []
    for task in tasks:
        all_comments.extend(db.get_comments(task.id))
    
    for row, comment in enumerate(all_comments, 2):
        ws_comments.cell(row=row, column=1, value=comment.id)
        ws_comments.cell(row=row, column=2, value=comment.task_id)
        ws_comments.cell(row=row, column=3, value=comment.user_name or "Аноним")
        ws_comments.cell(row=row, column=4, value=comment.user_id)
        ws_comments.cell(row=row, column=5, value=comment.text)
        ws_comments.cell(row=row, column=6, value=format_date(comment.created_at))
    
    # Лист напоминаний
    ws_reminders = wb.create_sheet("Напоминания")
    header_fill_orange = PatternFill(start_color="F39C12", 
                                     end_color="F39C12", 
                                     fill_type="solid")
    
    headers_reminders = ["ID", "ID задачи", "Время напоминания", "Статус", "Дата создания"]
    for col, header in enumerate(headers_reminders, 1):
        cell = ws_reminders.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill_orange
    
    reminders = db.get_pending_reminders()
    for row, reminder in enumerate(reminders, 2):
        ws_reminders.cell(row=row, column=1, value=reminder.id)
        ws_reminders.cell(row=row, column=2, value=reminder.task_id)
        ws_reminders.cell(row=row, column=3, value=format_date(reminder.remind_at))
        ws_reminders.cell(row=row, column=4, value="Отправлено" if reminder.is_sent else "Ожидает")
        ws_reminders.cell(row=row, column=5, value=format_date(reminder.created_at))
    
    # Сохранение
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"full_extended_report_{timestamp}.xlsx"
    filepath = Path("exports") / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    wb.save(filepath)
    return str(filepath)


def export_categories_to_excel() -> str:
    """Экспорт категорий в Excel файл.
    
    Returns:
        Путь к созданному Excel файлу.
    """
    if not EXCEL_AVAILABLE:
        raise ImportError(
            "Для экспорта в Excel необходимо установить openpyxl: pip install openpyxl"
        )
    
    categories = db.get_categories()
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Категории"
    
    # Заголовки
    headers = ["ID", "Название", "Описание", "Цвет", "Дата создания"]
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="27AE60", 
                              end_color="27AE60", 
                              fill_type="solid")
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    # Данные
    for row, cat in enumerate(categories, 2):
        ws.cell(row=row, column=1, value=cat.id)
        ws.cell(row=row, column=2, value=cat.name)
        ws.cell(row=row, column=3, value=cat.description)
        ws.cell(row=row, column=4, value=cat.color)
        ws.cell(row=row, column=5, value=format_date(cat.created_at))
    
    # Автоширина
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 20
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"categories_export_{timestamp}.xlsx"
    filepath = Path("exports") / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    wb.save(filepath)
    return str(filepath)


def export_full_report_to_excel(user_id: Optional[int] = None) -> str:
    """Экспорт полного отчёта (задачи + категории) в Excel.
    
    Args:
        user_id: ID пользователя для фильтрации задач.
        
    Returns:
        Путь к созданному Excel файлу.
    """
    if not EXCEL_AVAILABLE:
        raise ImportError(
            "Для экспорта в Excel необходимо установить openpyxl: pip install openpyxl"
        )
    
    wb = openpyxl.Workbook()
    
    # Лист задач
    ws_tasks = wb.active
    ws_tasks.title = "Задачи"
    
    headers_tasks = [
        "ID", "Текст задачи", "Автор", "ID автора",
        "Ответственный", "ID ответственного", "Категория",
        "Топик", "Статус", "Приоритет", "Дата создания",
        "Дата обновления", "Срок выполнения", "Оценка (часов)"
    ]
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="3498db", 
                              end_color="3498db", 
                              fill_type="solid")
    
    for col, header in enumerate(headers_tasks, 1):
        cell = ws_tasks.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
    
    # Получение задач
    if user_id:
        tasks = db.get_tasks(user_id=user_id)
    else:
        tasks = db.get_all_tasks_for_export()
    
    for row, task in enumerate(tasks, 2):
        ws_tasks.cell(row=row, column=1, value=task.id)
        ws_tasks.cell(row=row, column=2, value=task.text)
        ws_tasks.cell(row=row, column=3, value=task.user_name or "Аноним")
        ws_tasks.cell(row=row, column=4, value=task.user_id)
        ws_tasks.cell(row=row, column=5, value=task.assignee_name or "Не назначен")
        ws_tasks.cell(row=row, column=6, value=task.assignee_id or "")
        ws_tasks.cell(row=row, column=7, value=task.category or "Без категории")
        ws_tasks.cell(row=row, column=8, value=task.topic_id or "")
        ws_tasks.cell(row=row, column=9, value=get_status_display_excel(task.status))
        ws_tasks.cell(row=row, column=10, value=get_priority_display_excel(task.priority))
        ws_tasks.cell(row=row, column=11, value=format_date(task.created_at))
        ws_tasks.cell(row=row, column=12, value=format_date(task.updated_at))
        ws_tasks.cell(row=row, column=13, value=format_date(task.deadline))
        ws_tasks.cell(row=row, column=14, value=task.estimated_hours or "")
    
    # Лист категорий
    ws_categories = wb.create_sheet("Категории")
    
    headers_categories = ["ID", "Название", "Описание", "Цвет", "Дата создания"]
    
    for col, header in enumerate(headers_categories, 1):
        cell = ws_categories.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = PatternFill(start_color="27AE60", 
                                end_color="27AE60", 
                                fill_type="solid")
    
    categories = db.get_categories()
    for row, cat in enumerate(categories, 2):
        ws_categories.cell(row=row, column=1, value=cat.id)
        ws_categories.cell(row=row, column=2, value=cat.name)
        ws_categories.cell(row=row, column=3, value=cat.description)
        ws_categories.cell(row=row, column=4, value=cat.color)
        ws_categories.cell(row=row, column=5, value=format_date(cat.created_at))
    
    # Сохранение
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"full_report_{timestamp}.xlsx"
    filepath = Path("exports") / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    wb.save(filepath)
    return str(filepath)
