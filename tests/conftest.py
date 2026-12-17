import os

from sqlalchemy import make_url

LOCAL_URL = "postgresql+psycopg://postulatrack:postulatrack@localhost:5432/postulatrack"

# Tests delete data, so they always run on a separate `*_test` database. This has to happen
# before the application reads its settings.
_url = make_url(os.environ.get("DATABASE_URL", LOCAL_URL))
if not _url.database.endswith("_test"):
    _url = _url.set(database=f"{_url.database}_test")
os.environ["DATABASE_URL"] = _url.render_as_string(hide_password=False)
os.environ["ENVIRONMENT"] = "local"
os.environ["APP_TIMEZONE"] = "America/Mexico_City"
