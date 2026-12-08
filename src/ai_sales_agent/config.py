
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


    APP_NAME: str = "AI Sales Agent"
    DEBUG: bool = False

    # Filled in later in the course
    LLM_API_KEY: str = ""
    DATABASE_URL: str = ""

    GEMINI_API_KEY: SecretStr = SecretStr("")

    LLM_MODEL: str = "gemini-3.5-flash-lite"
    JWT_SECRET_KEY: SecretStr
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

@lru_cache
def get_settings() -> Settings:
    return Settings()
