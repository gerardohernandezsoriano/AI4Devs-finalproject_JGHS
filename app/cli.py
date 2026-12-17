import typer
from sqlalchemy.orm import Session

from app.core.database import get_engine
from app.seed import seed as run_seed

app = typer.Typer(help="PostulaTrack desde la terminal.", no_args_is_help=True)


@app.callback()
def main() -> None:
    """Keep `seed` as a subcommand even while it is the only one."""


@app.command()
def seed() -> None:
    """Crea el usuario único si todavía no existe."""
    with Session(get_engine()) as session:
        created = run_seed(session)
    typer.echo("Usuario creado." if created else "El usuario ya existía; no se cambió nada.")
