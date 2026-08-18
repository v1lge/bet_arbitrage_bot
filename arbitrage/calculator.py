from database.models import ArbitrageOpportunity, Event


def calculate_arbitrage(events: list[Event]) -> list[ArbitrageOpportunity]:
    """Найти вилки среди событий от разных букмекеров.

    Вилка — ситуация, когда можно поставить на ВСЕ возможные исходы события
    в разных конторах и гарантированно получить прибыль.
    Сумма обратных коэффициентов <= 1 (при сумме = 1 прибыль нулевая,
    но это тоже допустимая вилка).
    """
    opportunities: list[ArbitrageOpportunity] = []

    for event in events:
        # Собираем все рынки по всем букмекерам
        # Ключ рынка -> список (букмекер, исход, коэффициент)
        market_outcomes: dict[str, list[tuple[str, str, float]]] = {}

        for bookmaker, markets in event.bookmakers.items():
            for market in markets:
                if market.key not in market_outcomes:
                    market_outcomes[market.key] = []
                for outcome in market.outcomes:
                    market_outcomes[market.key].append(
                        (bookmaker, outcome.name, outcome.price)
                    )

        for market_key, outcomes in market_outcomes.items():
            # Группируем исходы по имени (например, "Team A", "Team B", "Draw")
            by_name: dict[str, list[tuple[str, float]]] = {}
            for bookmaker, name, price in outcomes:
                if name not in by_name:
                    by_name[name] = []
                by_name[name].append((bookmaker, price))

            # Для вилки нужно минимум 2 исхода
            if len(by_name) < 2:
                continue

            # Для каждого исхода выбираем лучший коэффициент
            best: list[tuple[str, str, float]] = []
            bookmakers_used: set[str] = set()
            inverse_sum = 0.0
            for name in by_name:
                best_outcome = max(by_name[name], key=lambda x: x[1])
                bookmaker, price = best_outcome
                best.append((bookmaker, name, price))
                bookmakers_used.add(bookmaker)
                inverse_sum += 1.0 / price

            # Вилка должна быть между РАЗНЫМИ букмекерами
            if len(bookmakers_used) < 2:
                continue

            if inverse_sum <= 1.0:
                profit = (1.0 - inverse_sum) * 100

                # Расчёт сумм ставок при общем банке 1000
                # Формула: stake_i = (bank / inverse_sum) / price_i
                bank = 1000.0
                stakes = []
                for _, _, price in best:
                    stake = (bank / inverse_sum) / price
                    stakes.append(round(stake, 2))

                # Ссылка на событие (поиск в Google)
                query = f"{event.home_team} {event.away_team} {event.sport_title}"
                event_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"

                opportunities.append(
                    ArbitrageOpportunity(
                        event_id=event.id,
                        sport_title=event.sport_title,
                        home_team=event.home_team,
                        away_team=event.away_team,
                        commence_time=event.commence_time,
                        market_key=market_key,
                        market_name=_market_name(market_key),
                        outcomes=best,
                        profit_percent=round(profit, 2),
                        stakes=stakes,
                        event_url=event_url,
                    )
                )

    # Сортируем по убыванию прибыли
    opportunities.sort(key=lambda x: x.profit_percent, reverse=True)
    return opportunities


def _market_name(key: str) -> str:
    """Человекочитаемое название рынка."""
    names = {
        "h2h": "Победа в матче (1X2)",
        "spreads": "Фора",
        "totals": "Тотал",
    }
    return names.get(key, key)