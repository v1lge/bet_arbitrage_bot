from datetime import datetime

from aiogram import Router, types
from aiogram.filters import Command, CommandStart

from arbitrage.calculator import calculate_arbitrage
from config.settings import settings
from database.models import ArbitrageOpportunity
from parsers.odds_api import OddsApiParser

router = Router()

# Кэш последних найденных вилок
_opportunities_cache: list[ArbitrageOpportunity] = []
_cache_time: datetime | None = None


def _format_opportunity(opp: ArbitrageOpportunity, index: int) -> str:
    """Форматировать вилку для отображения."""
    lines = [
        f"🎯 <b>Вилка #{index}</b>",
        f"📊 Прибыль: <b>{opp.profit_percent:.2f}%</b>",
        f"🏆 {opp.sport_title}",
        f"⚽ {opp.home_team} vs {opp.away_team}",
        f"📅 {opp.commence_time.strftime('%d.%m.%Y %H:%M')}",
        f"📋 Рынок: {opp.market_name}",
        "",
        "Ставки:",
    ]
    for bookmaker, name, price in opp.outcomes:
        lines.append(f"  • {name} @ {price:.2f} ({bookmaker})")
    return "\n".join(lines)


@router.message(CommandStart())
async def cmd_start(message: types.Message):
    """Обработчик команды /start."""
    await message.answer(
        "👋 Привет! Я бот для поиска букмекерских вилок.\n\n"
        "Команды:\n"
        "🔍 /arbitrage — найти вилки прямо сейчас\n"
        "ℹ️ /help — справка"
    )


@router.message(Command("help"))
async def cmd_help(message: types.Message):
    """Обработчик команды /help."""
    await message.answer(
        "ℹ️ <b>Справка</b>\n\n"
        "Этот бот ищет букмекерские вилки среди российских букмекерских контор "
        "(Фонбет, Винлайн, БетБум, Пари, Олимпбет и др.) через The Odds API.\n\n"
        "🔍 <b>/arbitrage</b> — найти вилки прямо сейчас\n\n"
        "Вилка — ситуация, когда можно поставить на все исходы события "
        "в разных конторах и гарантированно получить прибыль.\n\n"
        "Используются только однозначные рынки (победа в матче), "
        "чтобы избежать разных правил расчёта в разных конторах."
    )


@router.message(Command("arbitrage"))
async def cmd_arbitrage(message: types.Message):
    """Обработчик команды /arbitrage — поиск вилок."""
    global _opportunities_cache, _cache_time

    # Проверяем кэш (обновляем не чаще, чем раз в UPDATE_INTERVAL_MIN минут)
    now = datetime.now()
    if _cache_time and (now - _cache_time).total_seconds() < settings.UPDATE_INTERVAL_MIN * 60:
        opportunities = _opportunities_cache
    else:
        await message.answer("⏳ Ищу вилки, это может занять до 30 секунд...")
        try:
            parser = OddsApiParser()
            events = await parser.get_events()
            opportunities = calculate_arbitrage(events)
            _opportunities_cache = opportunities
            _cache_time = now
        except Exception as e:
            await message.answer(f"❌ Ошибка при поиске вилок:\n{e}")
            return

    if not opportunities:
        await message.answer(
            "😔 К сожалению, вилок не найдено.\n\n"
            "Попробуйте позже или проверьте, что в .env задан ODDS_API_KEY."
        )
        return

    # Показываем топ-N вилок
    top = opportunities[: settings.TOP_N]
    for i, opp in enumerate(top, 1):
        text = _format_opportunity(opp, i)
        await message.answer(text, parse_mode="HTML")

    await message.answer(
        f"✅ Найдено вилок: <b>{len(opportunities)}</b>\n"
        f"Показаны лучшие <b>{len(top)}</b>.",
        parse_mode="HTML",
    )