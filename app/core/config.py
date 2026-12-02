
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Deribit Price Tracker"
    app_env: str = "development"


    database_url: str = "postgresql+asyncpg://postgres:password@localhost:5432/deribit"

    redis_url: str = "redis://localhost:6379/0"
    deribit_api_url: str = "https://www.deribit.com/api/v2"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
