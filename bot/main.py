import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession

from bot.handlers import router
from bot.proxy_finder import find_working_proxy
from config.settings import settings

logging.basicConfig(level=logging.INFO)


async def main() -> None:
    """Запуск Telegram-бота."""
    if not settings.BOT_TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN в файле .env")

    # Если прокси не задан вручную — ищем бесплатный автоматически
    proxy_url = settings.PROXY_URL
    if not proxy_url:
        logging.info("PROXY_URL не задан, ищем бесплатный прокси автоматически...")
        proxy_url = await find_working_proxy()
        if proxy_url:
            logging.info(f"Найден рабочий прокси: {proxy_url}")
        else:
            logging.warning("Не удалось найти рабочий прокси, пробуем подключиться напрямую")

    if proxy_url:
        session = AiohttpSession(proxy=proxy_url)
        bot = Bot(token=settings.BOT_TOKEN, session=session)
    else:
        bot = Bot(token=settings.BOT_TOKEN)

    dp = Dispatcher()
    dp.include_router(router)

    logging.info("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())