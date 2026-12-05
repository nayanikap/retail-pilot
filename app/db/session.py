from collections.abc import Iterator
from functools import cache

from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.orm import Session

from app.core.config import DatabaseSettings


def database_url() -> URL:
    settings = DatabaseSettings()
    return URL.create(
        "postgresql+psycopg",
        settings.postgres_user,
        settings.postgres_password.get_secret_value(),
        host=settings.postgres_host,
        port=settings.postgres_port,
        database=settings.postgres_db,
    )


@cache
def get_engine() -> Engine:
    return create_engine(database_url())


def get_db() -> Iterator[Session]:
    with Session(get_engine()) as session:
        yield session
