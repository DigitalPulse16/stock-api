from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    APP_NAME: str = "Stock Market Analysis API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/stockdb"

    # External APIs
    ALPHA_VANTAGE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""

    # Telegram (free morning briefing)
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""
    ENABLE_TELEGRAM: bool = False

    # Briefing
    BRIEFING_TOP_N: int = 10
    BRIEFING_DRY_RUN: bool = False
    ENABLE_SCHEDULER: bool = False
    BRIEFING_TIME: str = "09:18"   # IST

    # Analysis defaults
    DEFAULT_INTRADAY_INTERVAL: str = "5min"
    DEFAULT_SWING_PERIOD: int = 90   # days
    DEFAULT_LONGTERM_PERIOD: int = 365  # days

    class Config:
        env_file = ".env"
        extra = "allow"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
