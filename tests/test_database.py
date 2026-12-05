import pytest
from sqlalchemy import URL
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.db import session as db


def test_settings_read_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "Test shop")
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://localhost/test")
    settings = Settings(_env_file=None)
    assert settings.app_name == "Test shop"
    assert settings.environment == "test"
    assert settings.database_url is not None
    assert settings.database_url.get_secret_value() == "postgresql+psycopg://localhost/test"


@pytest.mark.parametrize("value", ["", "not a URL", "sqlite:///local.db", "postgresql://localhost/test"])
def test_database_url_rejects_invalid_or_wrong_driver(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("DATABASE_URL", value)
    with pytest.raises(ValueError, match="DATABASE_URL"):
        db.database_url()


def test_database_url_preserves_encoded_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    url = URL.create("postgresql+psycopg", "tester", "special@value", "localhost", database="shop")
    monkeypatch.setenv("DATABASE_URL", url.render_as_string(hide_password=False))
    assert db.database_url() == url
    assert db.database_url().password == "special@value"


def test_session_dependency_closes_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    session = Session()
    session.begin()
    monkeypatch.setattr(db, "get_session_factory", lambda: lambda: session)
    generator = db.get_db()
    provided = next(generator)
    assert provided is session
    with pytest.raises(RuntimeError, match="request failed"):
        generator.throw(RuntimeError("request failed"))
    assert not session.in_transaction()


def test_session_dependency_closes_after_use(monkeypatch: pytest.MonkeyPatch) -> None:
    session = Session()
    session.begin()
    monkeypatch.setattr(db, "get_session_factory", lambda: lambda: session)
    generator = db.get_db()
    assert next(generator) is session
    with pytest.raises(StopIteration):
        next(generator)
    assert not session.in_transaction()
