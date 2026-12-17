import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from typer.testing import CliRunner

from app.cli import app
from app.core.dependencies import get_current_user
from app.core.errors import SingleUserNotFound
from app.core.models import AppUser
from app.seed import seed


def test_seed_twice_keeps_a_single_user(session: Session):
    assert seed(session) is True
    assert seed(session) is False
    assert session.scalar(select(func.count()).select_from(AppUser)) == 1


def test_current_user_is_the_seeded_user(session: Session):
    seed(session)
    assert get_current_user(session).user_id == session.scalar(select(AppUser.user_id))


def test_current_user_fails_without_seed(session: Session):
    with pytest.raises(SingleUserNotFound, match="postulatrack seed"):
        get_current_user(session)


def test_seed_command(session: Session):
    first = CliRunner().invoke(app, ["seed"])
    second = CliRunner().invoke(app, ["seed"])
    assert (first.exit_code, second.exit_code) == (0, 0)
    assert "Usuario creado" in first.output
    assert "ya existía" in second.output
    assert session.scalar(select(func.count()).select_from(AppUser)) == 1
