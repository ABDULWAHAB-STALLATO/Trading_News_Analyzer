from pydantic_settings import BaseSettings
from typing import List
import json
import logging

logger = logging.getLogger(__name__)

_INSECURE_DEFAULT = "super-secret-key-change-in-production"


class Settings(BaseSettings):
    DATABASE_URL: str = "mysql+aiomysql://trading_user:trading_pass123@localhost:3306/trading_news_analyzer_db"
    REDIS_URL: str = "redis://localhost:6379/0"
    JWT_SECRET_KEY: str = "super-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    CORS_ORIGINS: str = '["http://localhost:3000","http://localhost:3001"]'
    LOG_LEVEL: str = "INFO"

    TWITTER_API_KEY: str = ""
    TWITTER_API_SECRET: str = ""
    TWITTER_BEARER_TOKEN: str = ""
    TWITTER_ACCESS_TOKEN: str = ""
    TWITTER_ACCESS_SECRET: str = ""

    FINNHUB_API_KEY: str = ""
    FRED_API_KEY: str = ""
    GNEWS_API_KEY: str = ""
    ALPHA_VANTAGE_API_KEY: str = ""
    TWELVEDATA_API_KEY: str = ""

    NEXT_PUBLIC_API_URL: str = ""
    TWIKIT_USERNAME: str = ""
    TWIKIT_EMAIL: str = ""
    TWIKIT_PASSWORD: str = ""

    model_config = {"env_file": ".env", "case_sensitive": True, "extra": "ignore"}

    @property
    def cors_origins_list(self) -> List[str]:
        return json.loads(self.CORS_ORIGINS)


settings = Settings()

if settings.JWT_SECRET_KEY == _INSECURE_DEFAULT:
    logger.critical("JWT_SECRET_KEY is set to the insecure default.")
