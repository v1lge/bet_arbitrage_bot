from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения."""

    ODDS_API_KEY: str = ""
    # Букмекерские конторы, поддерживаемые The Odds API в регионе "eu"
    # (российские БК не поддерживаются API, поэтому используем европейские)
    BOOKMAKERS: list[str] = [
        "marathonbet",
        "onexbet",
        "pinnacle",
        "betfair_ex_eu",
        "williamhill",
        "betsson",
        "nordicbet",
        "coolbet",
        "unibet_fr",
        "unibet_se",
        "unibet_nl",
        "betclic_fr",
        "sport888",
        "tipico_de",
        "winamax_de",
        "winamax_fr",
        "leovegas_se",
        "codere_it",
        "everygame",
        "betonlineag",
        "mybookieag",
        "matchbook",
        "gtbets",
        "pmu_fr",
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