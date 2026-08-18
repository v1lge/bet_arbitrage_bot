import aiohttp
import ssl
from datetime import datetime
from typing import Any

from config.settings import settings
from database.models import Event, Market, Outcome
from parsers.base import BaseParser


class OddsApiParser(BaseParser):
    """Парсер коэффициентов через The Odds API.

    The Odds API — агрегатор коэффициентов, поддерживающий российские
    букмекерские конторы (fonbet, winline, betboom, pari, olimpbet и др.).
    """

    bookmaker = "odds_api"

    BASE_URL = "https://api.the-odds-api.com/v4"

    # Рынки, которые считаем однозначными (без разных правил расчёта)
    # h2h — победа в матче (1X2), однозначный исход
    SUPPORTED_MARKETS = ["h2h"]

    # Регион для получения коэффициентов.
    # "ru" не поддерживается The Odds API для большинства видов спорта,
    # поэтому используем "eu" (Европа), который включает российские БК.
    REGION = "eu"

    def __init__(self) -> None:
        self.api_key = settings.ODDS_API_KEY
        self.bookmakers = settings.BOOKMAKERS
        self._ssl_ctx = ssl.create_default_context()
        self._ssl_ctx.check_hostname = False
        self._ssl_ctx.verify_mode = ssl.CERT_NONE

    async def _get(self, session: aiohttp.ClientSession, path: str, params: dict[str, Any] | None = None) -> Any:
        """Выполнить GET-запрос к API."""
        url = f"{self.BASE_URL}{path}"
        query = {"apiKey": self.api_key}
        if params:
            query.update(params)
        async with session.get(url, params=query, ssl=self._ssl_ctx, timeout=30) as resp:
            if resp.status == 401:
                raise RuntimeError(
                    "Неверный API-ключ The Odds API. Получите ключ на https://the-odds-api.com"
                )
            if resp.status == 429:
                raise RuntimeError("Превышен лимит запросов The Odds API")
            if resp.status == 422:
                raise RuntimeError(
                    f"Регион '{self.REGION}' не поддерживается для этого вида спорта"
                )
            resp.raise_for_status()
            return await resp.json()

    async def get_sports(self, session: aiohttp.ClientSession) -> list[dict]:
        """Получить список доступных видов спорта."""
        return await self._get(session, "/sports/")

    async def get_odds(
        self,
        session: aiohttp.ClientSession,
        sport_key: str,
        regions: str | None = None,
        markets: str = "h2h",
    ) -> list[dict]:
        """Получить коэффициенты для конкретного вида спорта."""
        return await self._get(
            session,
            f"/sports/{sport_key}/odds/",
            {
                "regions": regions or self.REGION,
                "markets": markets,
                "oddsFormat": "decimal",
            },
        )

    def _parse_event(self, raw: dict) -> Event | None:
        """Преобразовать сырые данные API в объект Event."""
        try:
            event_id = raw["id"]
            sport_key = raw["sport_key"]
            sport_title = raw.get("sport_title", "")
            commence_time = datetime.fromisoformat(raw["commence_time"].replace("Z", "+00:00"))
            home_team = raw.get("home_team", "")
            away_team = raw.get("away_team", "")

            event = Event(
                id=event_id,
                sport_key=sport_key,
                sport_title=sport_title,
                commence_time=commence_time,
                home_team=home_team,
                away_team=away_team,
            )

            for bm in raw.get("bookmakers", []):
                bm_key = bm.get("key", "")
                if bm_key not in self.bookmakers:
                    continue

                markets: list[Market] = []
                for m in bm.get("markets", []):
                    m_key = m.get("key", "")
                    if m_key not in self.SUPPORTED_MARKETS:
                        continue

                    outcomes = []
                    for o in m.get("outcomes", []):
                        price = o.get("price", 0)
                        if price <= 1.0:
                            continue
                        outcomes.append(
                            Outcome(
                                name=o.get("name", ""),
                                price=float(price),
                                point=o.get("point"),
                            )
                        )
                    if outcomes:
                        markets.append(Market(key=m_key, outcomes=outcomes))

                if markets:
                    event.bookmakers[bm_key] = markets

            # Пропускаем события без нужных букмекеров
            if not event.bookmakers:
                return None

            return event
        except (KeyError, ValueError) as e:
            print(f"Ошибка парсинга события: {e}")
            return None

    async def get_events(self) -> list[Event]:
        """Получить события только по разрешённым видам спорта (футбол, единоборства)."""
        if not self.api_key:
            raise RuntimeError(
                "Не задан ODDS_API_KEY. Получите бесплатный ключ на https://the-odds-api.com "
                "и добавьте его в файл .env"
            )

        events: list[Event] = []
        async with aiohttp.ClientSession() as session:
            sports = await self.get_sports(session)
            for sport in sports:
                sport_key = sport.get("key", "")
                if not sport_key:
                    continue

                # Фильтруем: только футбол и единоборства
                if not any(sport_key.startswith(p) for p in settings.ALLOWED_SPORT_PREFIXES):
                    continue

                print(f" Обрабатываю вид спорта: {sport_key} ({sport.get('title', '')})")
                try:
                    raw_events = await self.get_odds(session, sport_key)
                    for raw in raw_events:
                        event = self._parse_event(raw)
                        if event:
                            events.append(event)
                except Exception as e:
                    print(f"Ошибка получения коэффициентов для {sport_key}: {e}")
                    continue

        return events
