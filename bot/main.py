import asyncio
import logging

from aiogram import Bot, Dispatcher

from bot.handlers import router
from config.settings import settings

logging.basicConfig(level=logging.INFO)


async def main() -> None:
    """Запуск Telegram-бота."""
    if not settings.BOT_TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN в файле .env")

    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)

    logging.info("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())