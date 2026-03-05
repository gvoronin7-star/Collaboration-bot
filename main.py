"""
Точка входа в приложение Telegram-бота.

Collaboration Bot - бот для командной работы с задачами.
"""

import asyncio
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from database import init_database, close_database
from handlers import commands_router, tasks_router, extended_router


# Загрузка переменных окружения
load_dotenv()


def setup_logging() -> None:
    """Настройка системы логирования."""
    # Создание директории для логов
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Настройка формата логов
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(
                log_dir / "bot.log",
                encoding="utf-8"
            ),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Уменьшение уровня логирования для aiogram
    logging.getLogger("aiogram").setLevel(logging.WARNING)
    logging.getLogger("aiogram.bot").setLevel(logging.INFO)


async def on_startup(bot: Bot) -> None:
    """Действия при запуске бота."""
    logging.info("Запуск бота...")
    
    # Инициализация БД
    await init_database()
    logging.info("База данных инициализирована")
    
    # Регистрация команд в BotFather
    from aiogram.types import BotCommand
    
    commands = [
        # Основные команды
        BotCommand(command="start", description="Запуск бота"),
        BotCommand(command="help", description="Справка"),
        BotCommand(command="add", description="Добавить задачу"),
        BotCommand(command="tasks", description="Мои задачи"),
        BotCommand(command="list", description="Все задачи"),
        BotCommand(command="done", description="Отметить выполненной"),
        BotCommand(command="delete", description="Удалить задачу"),
        BotCommand(command="list_csv", description="Экспорт в CSV"),
        
        # Расширенные команды
        BotCommand(command="category", description="Список категорий"),
        BotCommand(command="addcategory", description="Добавить категорию"),
        BotCommand(command="edit", description="Редактировать задачу"),
        BotCommand(command="assign", description="Назначить ответственного"),
        BotCommand(command="deadline", description="Установить дедлайн"),
        BotCommand(command="priority", description="Установить приоритет"),
        BotCommand(command="comment", description="Добавить комментарий"),
        BotCommand(command="comments", description="Показать комментарии"),
        BotCommand(command="predict", description="Предсказать дедлайн"),
        BotCommand(command="list_excel", description="Экспорт в Excel"),
        BotCommand(command="full_report", description="Полный отчёт"),
        BotCommand(command="extended_help", description="Справка по расширенным"),
    ]
    
    await bot.set_my_commands(commands)
    logging.info("Команды зарегистрированы в BotFather")
    
    # Отправка сообщения администратору (опционально)
    # await bot.send_message(ADMIN_ID, "Бот запущен!")


async def on_shutdown(bot: Bot) -> None:
    """Действия при остановке бота."""
    logging.info("Остановка бота...")
    
    # Закрытие БД
    await close_database()
    logging.info("Соединение с БД закрыто")
    
    # Закрытие сессии бота
    await bot.session.close()
    logging.info("Сессия бота закрыта")


def create_bot() -> tuple[Bot, Dispatcher]:
    """Создание экземпляров бота и диспетчера.
    
    Returns:
        Кортеж (Bot, Dispatcher).
    """
    from os import getenv
    
    # Получение токена бота
    bot_token = getenv("BOT_TOKEN")
    if not bot_token:
        logging.error("BOT_TOKEN не найден в переменных окружения!")
        sys.exit(1)
    
    # Создание бота
    bot = Bot(
        token=bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    # Выбор хранилища состояний
    # Для простого бота используем MemoryStorage
    # Для продакшена рекомендуется RedisStorage
    storage = MemoryStorage()
    
    # Создание диспетчера
    dp = Dispatcher(
        storage=storage,
        bot=bot
    )
    
    return bot, dp


def register_handlers(dp: Dispatcher) -> None:
    """Регистрация обработчиков команд.
    
    Args:
        dp: Диспетчер бота.
    """
    # Подключение роутеров
    dp.include_router(commands_router)
    dp.include_router(tasks_router)
    dp.include_router(extended_router)
    
    logging.info("Обработчики зарегистрированы")


async def main() -> None:
    """Главная функция запуска бота."""
    # Настройка логирования
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 50)
    logger.info("Запуск Collaboration Bot")
    logger.info("=" * 50)
    
    # Создание бота и диспетчера
    bot, dp = create_bot()
    
    # Регистрация обработчиков
    register_handlers(dp)
    
    # Регистрация хуков запуска/остановки
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    # Запуск polling
    logger.info("Начало запуска polling...")
    try:
        logger.info("Bot: %s", bot.token[:10] + "...")
        await dp.start_polling(bot)
        logger.info("Polling успешно запущен!")
    except KeyboardInterrupt:
        logger.info("Получение прерывания от пользователя (Ctrl+C)")
    except Exception as e:
        logger.exception(f"Критическая ошибка: {e}")
    finally:
        logger.info("Бот остановлен")


if __name__ == "__main__":
    # Запуск приложения
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nБот остановлен.")
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        sys.exit(1)
