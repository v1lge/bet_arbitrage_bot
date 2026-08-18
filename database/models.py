from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Outcome:
    """Исход события (например, победа команды 1)."""

    name: str
    price: float
    point: float | None = None


@dataclass
class Market:
    """Рынок ставок (например, победа в матче)."""

    key: str
    outcomes: list[Outcome] = field(default_factory=list)


@dataclass
class Event:
    """Событие (матч)."""

    id: str
    sport_key: str
    sport_title: str
    commence_time: datetime
    home_team: str
    away_team: str
    bookmakers: dict[str, list[Market]] = field(default_factory=dict)


@dataclass
class ArbitrageOpportunity:
    """Найденная вилка."""

    event_id: str
    sport_title: str
    home_team: str
    away_team: str
    commence_time: datetime
    market_key: str
    market_name: str
    outcomes: list[tuple[str, str, float]]  # (bookmaker, outcome_name, price)
    profit_percent: float
    # Суммы ставок для каждого исхода при общем банке 1000 (в условных единицах)
    stakes: list[float] = field(default_factory=list)
    # Ссылка на событие (поиск в Google)
    event_url: str = ""