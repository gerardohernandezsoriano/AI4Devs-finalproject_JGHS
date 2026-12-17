from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.models import AppUser


def seed(session: Session) -> bool:
    """Create the single user if it is missing. Return whether it was created."""
    if session.scalars(select(AppUser.user_id).limit(1)).first() is not None:
        return False
    session.add(AppUser(name="Usuario de PostulaTrack"))
    session.commit()
    return True
