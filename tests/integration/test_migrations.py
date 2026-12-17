from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, text

from app.core.database import get_engine


def user_profile_exists() -> bool:
    with get_engine().connect() as connection:
        return connection.scalar(
            text("SELECT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'user_profile')")
        )


def test_downgrade_removes_everything_and_upgrade_restores_it(alembic_config: Config):
    try:
        command.downgrade(alembic_config, "base")
        assert not inspect(get_engine()).has_table("app_user")
        assert not user_profile_exists()
    finally:
        command.upgrade(alembic_config, "head")
    assert inspect(get_engine()).has_table("app_user")
    assert user_profile_exists()


def test_models_match_the_migrations(alembic_config: Config):
    command.check(alembic_config)
