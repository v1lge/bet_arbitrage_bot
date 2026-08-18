from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения."""

    ODDS_API_KEY: str = ""
    # Букмекерские конторы, поддерживаемые The Odds API и работающие в РФ
    # (onexbet и marathonbet — единственные российские БК, доступные через API;
    # fonbet/winline/betboom/pari/olimpbet не поддерживаются The Odds API)
    BOOKMAKERS: list[str] = [
        "onexbet",
        "marathonbet",
    ]
    # Только футбол и единоборства (ММА, бокс)
    # Остальные виды спорта игнорируются
    ALLOWED_SPORT_PREFIXES: list[str] = [
        "soccer_",   # все футбольные лиги
        "mma_",      # смешанные единоборства
        "boxing_",   # бокс
    ]
    # Минимальная прибыль вилки (в %)
    MIN_PROFIT: float = 0.0
    # Количество вилок в топе
    TOP_N: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()