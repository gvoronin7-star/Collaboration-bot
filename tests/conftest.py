"""Конфигурация pytest для Collaboration Bot."""

import pytest
import os
import sys
import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

# Добавление корневой директории в путь
sys.path.insert(0, str(Path(__file__).parent.parent))


def pytest_addoption(parser):
    """Добавить опцию командной строки для генерации отчётов."""
    parser.addoption(
        "--generate-reports",
        action="store_true",
        default=False,
        help="Генерировать отчёты после прогона тестов"
    )
    parser.addoption(
        "--reports-dir",
        action="store",
        default="reports",
        help="Директория для сохранения отчётов"
    )


@pytest.fixture(scope="session")
def event_loop():
    """Создание event loop для асинхронных тестов."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_bot():
    """Фикстура мок-бота."""
    bot = AsyncMock()
    bot.token = "test_token"
    bot.send_message = AsyncMock()
    bot.send_photo = AsyncMock()
    bot.send_document = AsyncMock()
    return bot


@pytest.fixture
def mock_dispatcher():
    """Фикстура мок-диспетчера."""
    dispatcher = MagicMock()
    dispatcher.message = MagicMock()
    dispatcher.callback_query = MagicMock()
    return dispatcher


@pytest.fixture
def temp_db_path(tmp_path):
    """Фикстура временного пути к БД."""
    return str(tmp_path / "test_bot.db")


# Настройка окружения для тестов
os.environ["BOT_TOKEN"] = "test_token_for_testing"

# Глобальные переменные для замера времени
_test_start_time = None


# Глобальное хранилище результатов
_test_results = []


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Хук для сбора результатов каждого теста."""
    global _test_results
    outcome = yield
    rep = outcome.get_result()
    
    # Сохраняем результат только из фазы call
    if rep.when == "call":
        result = {
            "nodeid": item.nodeid,
            "outcome": str(rep.outcome),
            "duration": rep.duration or 0,
            "message": str(rep.longreprtext) if rep.longreprtext else "",
        }
        _test_results.append(result)


def pytest_sessionstart(session):
    """Запоминаем время старта сессии."""
    global _test_start_time
    import time
    _test_start_time = time.time()


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """Добавить отчёты в конец тестов."""
    import time
    import sys
    
    global _test_results, _test_start_time
    
    # Проверяем, нужна ли генерация отчётов
    generate_reports = config.getoption("--generate-reports", default=False)
    reports_dir = config.getoption("--reports-dir", default="reports")
    
    if not generate_reports:
        return
    
    # Вычисляем длительность
    duration = time.time() - _test_start_time if _test_start_time else 0
    
    # Используем собранные результаты
    test_results = _test_results
    
    # Подсчитываем статистику (case-insensitive)
    total = len(test_results)
    passed = sum(1 for r in test_results if r.get("outcome", "").upper() == "PASSED")
    failed = sum(1 for r in test_results if r.get("outcome", "").upper() == "FAILED")
    skipped = sum(1 for r in test_results if r.get("outcome", "").upper() == "SKIPPED")
    
    # Импортируем генератор отчётов
    try:
        from reports.reports_generator import ReportsGenerator, ReportConfig
        
        # Создаём генератор
        config_obj = ReportConfig(
            output_dir=Path(reports_dir),
            include_timestamp=True,
            generate_csv=True,
            generate_html=True,
            generate_json=True,
        )
        
        generator = ReportsGenerator(config_obj)
        
        # Генерируем отчёты
        files = generator.generate_from_test_results(
            test_results=test_results,
            total_tests=total,
            passed=passed,
            failed=failed,
            skipped=skipped,
            duration=duration,
        )
        
        # Выводим информацию в консоль
        print("\n" + "=" * 50, file=sys.stderr)
        print("TEST REPORTS GENERATED", file=sys.stderr)
        print("=" * 50, file=sys.stderr)
        print(f"Directory: {reports_dir}/", file=sys.stderr)
        for name, path in files.items():
            print(f"  - {name.upper()}: {Path(path).name}", file=sys.stderr)
        
    except Exception as e:
        import traceback
        print(f"\nERROR generating reports: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
