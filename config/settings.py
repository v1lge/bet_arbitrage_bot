from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения."""

    BOT_TOKEN: str = ""
    ODDS_API_KEY: str = ""
    # Российские букмекерские конторы, поддерживаемые The Odds API
    BOOKMAKERS: list[str] = ["fonbet", "winline", "betboom", "pari", "olimpbet"]
    # Минимальная маржа для вилки (в %)
    MIN_PROFIT: float = 0.0
    # Количество вилок в топе
    TOP_N: int = 10
    # Интервал обновления данных (в минутах)
    UPDATE_INTERVAL_MIN: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()