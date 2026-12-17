from logging.config import fileConfig

from alembic import context

# Import every module with models so that autogenerate can see its tables.
import app.core.models  # noqa: F401
from app.core.database import Base, get_engine

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)

if context.is_offline_mode():
    raise SystemExit("Offline mode is not supported: run migrations against a database.")

with get_engine().connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
