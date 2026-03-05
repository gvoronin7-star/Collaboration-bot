"""Скрипт для обновления команд бота в BotFather."""
import asyncio
import logging
from aiogram import Bot
from aiogram.types import BotCommand

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Загружаем токен из .env
from dotenv import load_dotenv
load_dotenv()
from os import getenv

BOT_TOKEN = getenv("BOT_TOKEN")


async def main():
    """Обновление команд бота."""
    bot = Bot(token=BOT_TOKEN)
    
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
    
    try:
        await bot.set_my_commands(commands)
        logger.info("✅ Команды успешно обновлены в BotFather!")
        
        # Проверим какие команды сейчас установлены
        current_commands = await bot.get_my_commands()
        logger.info(f"Текущие команды: {len(current_commands)}")
        for cmd in current_commands:
            logger.info(f"  /{cmd.command} - {cmd.description}")
            
    except Exception as e:
        logger.error(f"Ошибка: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
