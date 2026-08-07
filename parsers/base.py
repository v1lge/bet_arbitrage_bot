from abc import ABC, abstractmethod
from database.models import Event


class BaseParser(ABC):
    """Базовый класс парсера."""

    bookmaker: str

    @abstractmethod
    async def get_events(self) -> list[Event]:
        """Получить список событий с коэффициентами."""
        pass