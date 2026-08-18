"""Консольный поиск букмекерских вилок.

Использование:
    python run.py              # найти топ-10 вилок
    python run.py --top 20     # найти топ-20 вилок
    python run.py --min-profit 0.5  # только вилки с прибылью >= 0.5%
"""

import argparse
import asyncio
import sys
from datetime import datetime

from arbitrage.calculator import calculate_arbitrage
from config.settings import settings
from parsers.odds_api import OddsApiParser


def validate_api_key() -> str | None:
    """Проверить наличие API-ключа, вернуть сообщение об ошибке или None."""
    if not settings.ODDS_API_KEY or settings.ODDS_API_KEY in (
        "your_odds_api_key_here",
        "ваш_ключ_The_Odds_API",
    ):
        return (
            "ODDS_API_KEY не задан или используется заглушка.\n\n"
            "1. Зайдите на https://the-odds-api.com\n"
            "2. Зарегистрируйтесь (бесплатно)\n"
            "3. Скопируйте API-ключ\n"
            "4. Вставьте его в файл .env в переменную ODDS_API_KEY"
        )
    return None


def format_arbitrage(opp, index: int) -> str:
    """Отформатировать вилку для вывода в консоль."""
    lines = [
        f"{'=' * 60}",
        f"🎯 Вилка #{index}",
        f"📊 Прибыль: {opp.profit_percent:.2f}%",
        f"🏆 {opp.sport_title}",
        f"⚽ {opp.home_team} vs {opp.away_team}",
        f"📅 {opp.commence_time.strftime('%d.%m.%Y %H:%M')}",
        f"📋 Рынок: {opp.market_name}",
        "",
        "Ставки (при банке 1000):",
    ]
    for i, (bookmaker, name, price) in enumerate(opp.outcomes):
        stake = opp.stakes[i] if i < len(opp.stakes) else 0
        lines.append(f"  • {name} @ {price:.2f} ({bookmaker}) — ставка {stake:.2f}")
    lines.append(f"\n🔗 Событие: {opp.event_url}")
    return "\n".join(lines)


async def main() -> None:
    """Точка входа консольного приложения."""
    parser = argparse.ArgumentParser(description="Поиск букмекерских вилок")
    parser.add_argument(
        "--top",
        type=int,
        default=settings.TOP_N,
        help=f"Количество вилок для показа (по умолчанию: {settings.TOP_N})",
    )
    parser.add_argument(
        "--min-profit",
        type=float,
        default=settings.MIN_PROFIT,
        help=f"Минимальная прибыль вилки в % (по умолчанию: {settings.MIN_PROFIT})",
    )
    args = parser.parse_args()

    # Проверяем API-ключ
    key_error = validate_api_key()
    if key_error:
        print(f"❌ {key_error}\n")
        sys.exit(1)

    print("⏳ Получаю коэффициенты от букмекерских контор...")

    try:
        parser_api = OddsApiParser()
        events = await parser_api.get_events()
    except Exception as e:
        print(f"❌ Ошибка при получении коэффициентов: {e}")
        sys.exit(1)

    if not events:
        print("⚠️ Не получено ни одного события с коэффициентами.")
        print("   Проверьте ODDS_API_KEY и список букмекеров в config/settings.py")
        sys.exit(0)

    print(f"✅ Получено событий: {len(events)}")

    # Ищем вилки
    all_opps = calculate_arbitrage(events)

    # Фильтруем по минимальной прибыли
    opportunities = [
        opp for opp in all_opps
        if opp.profit_percent >= settings.MIN_PROFIT
    ]

    if not opportunities:
        print("\n😔 Вилок не найдено.")
        print("   Попробуйте позже или уменьшите MIN_PROFIT в .env")
        sys.exit(0)

    print(f"\n✅ Найдено вилок: {len(opportunities)}")

    # Показываем топ-N
    top = opportunities[: args.top]
    print(f"\n📊 Топ-{len(top)} самых выгодных вилок:\n")

    for i, opp in enumerate(top, 1):
        print(format_arbitrage(opp, i))
        print()

    print(f"Время поиска: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")


if __name__ == "__main__":
    asyncio.run(main())