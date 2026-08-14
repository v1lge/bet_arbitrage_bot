import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession

from bot.handlers import router
from bot.proxy_finder import find_working_proxy
from config.settings import settings

logging.basicConfig(level=logging.INFO)


def _validate_token(token: str) -> tuple[bool, str]:
    """Проверить валидность токена Telegram-бота.

    Валидный токен имеет формат: <число>:<строка> (например, 123456789:ABC-DEF...)
    """
    if not token or token in ("your_telegram_bot_token_here", "ваш_токен_от_BotFather"):
        return False, (
            "BOT_TOKEN не задан или используется заглушка.\n\n"
            "1. Откройте Telegram и найдите @BotFather\n"
            "2. Отправьте команду /newbot и следуйте инструкциям\n"
            "3. Скопируйте полученный токен\n"
            "4. Вставьте его в файл .env в переменную BOT_TOKEN\n\n"
            "Пример: BOT_TOKEN=123456789:AAExAmpLeTokEn123456789"
        )

    # Проверяем формат: число:строка
    if ":" not in token:
        return False, (
            f"BOT_TOKEN имеет неверный формат: {token!r}\n"
            "Ожидается формат: <число>:<строка> (например, 123456789:ABC-DEF...)\n"
            "Проверьте файл .env"
        )

    bot_id = token.split(":", 1)[0]
    if not bot_id.isdigit():
        return False, (
            f"BOT_TOKEN имеет неверный формат: {token!r}\n"
            "Часть до ':' должна быть числом (ID бота)\n"
            "Проверьте файл .env"
        )

    return True, ""


def _validate_odds_key(key: str) -> tuple[bool, str]:
    """Проверить наличие ключа The Odds API."""
    if not key or key in ("your_odds_api_key_here", "ваш_ключ_The_Odds_API"):
        return False, (
            "ODDS_API_KEY не задан или используется заглушка.\n\n"
            "1. Зайдите на https://the-odds-api.com\n"
            "2. Зарегистрируйтесь (бесплатно)\n"
            "3. Скопируйте API-ключ\n"
            "4. Вставьте его в файл .env в переменную ODDS_API_KEY"
        )
    return True, ""


async def main() -> None:
    """Запуск Telegram-бота."""
    # Проверяем токен заранее, чтобы дать понятное сообщение
    token_ok, token_error = _validate_token(settings.BOT_TOKEN)
    if not token_ok:
        logging.error(token_error)
        print(f"\n❌ {token_error}\n")
        return

    # Проверяем ключ The Odds API
    odds_ok, odds_error = _validate_odds_key(settings.ODDS_API_KEY)
    if not odds_ok:
        logging.warning(odds_error)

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