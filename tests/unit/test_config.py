import pytest
from pydantic import ValidationError

from app.core.config import Settings


def make_settings(**values: str) -> Settings:
    return Settings(_env_file=None, database_url="postgresql+psycopg://db/app", **values)


def test_accepts_a_known_timezone():
    assert make_settings(app_timezone="Europe/Madrid").app_timezone == "Europe/Madrid"


@pytest.mark.parametrize("value", ["Mars/Olympus", "", "../etc/passwd"])
def test_rejects_an_unknown_timezone(value: str):
    with pytest.raises(ValidationError, match="app_timezone"):
        make_settings(app_timezone=value)


def test_rejects_an_unknown_environment():
    with pytest.raises(ValidationError, match="environment"):
        make_settings(environment="staging")


def test_requires_a_database_url(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("DATABASE_URL")
    with pytest.raises(ValidationError, match="database_url"):
        Settings(_env_file=None)
