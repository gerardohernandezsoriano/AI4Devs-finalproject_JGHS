from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.core.errors import SingleUserNotFound
from app.core.models import AppUser

SessionDep = Annotated[Session, Depends(get_session)]


def get_current_user(session: SessionDep) -> AppUser:
    """Return the single MVP user. The post-MVP auth module will replace this."""
    user = session.scalars(select(AppUser).order_by(AppUser.user_id).limit(1)).first()
    if user is None:
        raise SingleUserNotFound
    return user


CurrentUserDep = Annotated[AppUser, Depends(get_current_user)]
