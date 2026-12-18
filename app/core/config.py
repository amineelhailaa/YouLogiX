"""Application settings, loaded from environment variables and the .env file."""

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    """Typed application configuration.

    Environment variables take priority over .env. Fields without a default are
    required: the application fails at startup if one is missing.
    """

    # hide_input_in_errors keeps the password out of validation error messages.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)

    postgres_user: str
    postgres_password: SecretStr
    postgres_db: str
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    # Signs the access tokens: whoever has it can log in as anyone.
    jwt_secret_key: SecretStr = Field(min_length=32)
    access_token_minutes: int = Field(default=30, gt=0)

    @property
    def database_url(self) -> URL:
        """SQLAlchemy connection URL, built from the postgres_* fields."""
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


@lru_cache
def get_settings() -> Settings:
    """Return the shared Settings instance, created on the first call.

    Use this instead of calling Settings() directly. Because the result is
    cached, restart the application after changing .env.
    """
    return Settings()




# password = SecretStr("amine")
# print("password") => "*********"
# password.get_secret_value() "amine"
