from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.core.dependencies import CurrentUserDep
from app.core.errors import BusinessError, SingleUserNotFound

APP_DIR = Path(__file__).parent

templates = Jinja2Templates(directory=APP_DIR / "templates")

app = FastAPI(title="PostulaTrack API", version="0.1.0")
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")


@app.exception_handler(BusinessError)
def handle_business_error(request: Request, exc: BusinessError) -> Response:
    status_code = 503 if isinstance(exc, SingleUserNotFound) else 400
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": str(exc), "code": exc.code}, status_code)
    return templates.TemplateResponse(
        request, "error.html", {"message": str(exc)}, status_code=status_code
    )


@app.get("/health", include_in_schema=False)
def health() -> dict[str, str]:
    """Liveness only: it neither queries the database nor exposes data."""
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home(request: Request, user: CurrentUserDep) -> Response:
    return templates.TemplateResponse(request, "home.html", {"user": user})
