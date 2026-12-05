from collections.abc import Iterator
from functools import cache

from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings


def database_url() -> URL:
    value = Settings().database_url
    if value is None or not value.get_secret_value():
        raise ValueError("DATABASE_URL must be set to a PostgreSQL connection URL")
    try:
        url = make_url(value.get_secret_value())
    except ArgumentError:
        raise ValueError("DATABASE_URL must be a valid PostgreSQL connection URL") from None
    if url.drivername != "postgresql+psycopg":
        raise ValueError("DATABASE_URL must use the postgresql+psycopg driver")
    return url


@cache
def get_engine() -> Engine:
    return create_engine(database_url())


@cache
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine())


def get_db() -> Iterator[Session]:
    with get_session_factory()() as session:
        yield session
