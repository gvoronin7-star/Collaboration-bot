# Makefile для Collaboration Bot

.PHONY: help install test test-run test-coverage test-db test-handlers test-utils test-all lint clean run

# Цвета
GREEN = \033[0;32m
YELLOW = \033[0;33m
BLUE = \033[0;34m
NC = \033[0m # No Color

help:
	@echo "$(BLUE)========================================$(NC)"
	@echo "$(GREEN)Collaboration Bot - Команды управления$(NC)"
	@echo "$(BLUE)========================================$(NC)"
	@echo ""
	@echo "$(YELLOW)Установка и запуск:$(NC)"
	@echo "  make install    - Установить зависимости"
	@echo "  make run        - Запустить бота"
	@echo ""
	@echo "$(YELLOW)Тестирование:$(NC)"
	@echo "  make test          - Запустить все тесты"
	@echo "  make test-run      - Запустить тесты (кратко)"
	@echo "  make test-coverage - Запустить с покрытием"
	@echo "  make test-db       - Тесты базы данных"
	@echo "  make test-handlers - Тесты обработчиков"
	@echo "  make test-utils    - Тесты утилит"
	@echo "  make test-keyboards- Тесты клавиатур"
	@echo "  make test-integration - Интеграционные тесты"
	@echo "  make test-reports  - Запустить тесты и сгенерировать отчёты"
	@echo "  make test-e2e-reports - E2E тесты с отчётами"
	@echo ""
	@echo "$(YELLOW)Качество кода:$(NC)"
	@echo "  make lint       - Проверить линтером"
	@echo "  make clean      - Очистить временные файлы"
	@echo ""

install:
	@echo "$(GREEN)Установка зависимостей...$(NC)"
	pip install -r requirements.txt
	pip install pytest pytest-asyncio pytest-cov flake8
	@echo "$(GREEN)Зависимости установлены!$(NC)"

test: test-coverage

test-run:
	@echo "$(GREEN)Запуск тестов...$(NC)"
	pytest tests/ -v

test-coverage:
	@echo "$(GREEN)Запуск тестов с покрытием...$(NC)"
	pytest tests/ -v --cov=. --cov-report=term-missing --cov-report=html
	@echo "$(GREEN)Отчёт покрытия в htmlcov/index.html$(NC)"

test-db:
	@echo "$(GREEN)Тесты базы данных...$(NC)"
	pytest tests/test_database.py tests/test_database_extended.py -v

test-handlers:
	@echo "$(GREEN)Тесты обработчиков...$(NC)"
	pytest tests/test_handlers.py -v

test-utils:
	@echo "$(GREEN)Тесты утилит...$(NC)"
	pytest tests/test_utils.py -v

test-keyboards:
	@echo "$(GREEN)Тесты клавиатур...$(NC)"
	pytest tests/test_keyboards.py -v

test-integration:
	@echo "$(GREEN)Интеграционные тесты...$(NC)"
	pytest tests/test_integration.py -v

test-reports:
	@echo "$(GREEN)Запуск тестов с генерацией отчётов...$(NC)"
	pytest tests/ -v --generate-reports --reports-dir=reports
	@echo ""
	@echo "$(GREEN)Отчёты сохранены в папке reports/$(NC)"

test-e2e-reports:
	@echo "$(GREEN)Запуск E2E тестов с генерацией отчётов...$(NC)"
	pytest tests/e2e/ -v --generate-reports --reports-dir=reports
	@echo ""
	@echo "$(GREEN)Отчёты E2E сохранены в папке reports/$(NC)"

test-all: test-db test-handlers test-utils test-keyboards test-integration

lint:
	@echo "$(GREEN)Проверка линтером...$(NC)"
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
	@echo "$(GREEN)Проверка завершена!$(NC)"

clean:
	@echo "$(GREEN)Очистка временных файлов...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	rm -rf exports/*.csv 2>/dev/null || true
	@echo "$(GREEN)Очистка завершена!$(NC)"

run:
	@echo "$(GREEN)Запуск бота...$(NC)"
	python main.py
