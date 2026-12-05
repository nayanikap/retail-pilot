from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "RetailPilot AI"


class DatabaseSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    postgres_user: str = "retailpilot"
    postgres_db: str = "retailpilot"
    postgres_password: SecretStr = Field(min_length=1)
    postgres_host: str = "localhost"
    postgres_port: int = 5432
