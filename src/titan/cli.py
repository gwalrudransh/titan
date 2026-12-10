"""`titan` command line entry point."""

import typer
from sqlalchemy import text

from titan.db.engine import make_engine

app = typer.Typer(help="TITAN operations command center.", no_args_is_help=True)


@app.callback()
def main() -> None:
    """TITAN command line tools."""


@app.command("db-check")
def db_check() -> None:
    """Connect to the database and print the server version."""
    engine = make_engine()
    try:
        with engine.connect() as conn:
            version = conn.execute(text("SELECT version()")).scalar_one()
    except Exception as exc:
        typer.secho(f"Database connection failed: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc
    finally:
        engine.dispose()
    typer.secho(f"Connected: {version}", fg=typer.colors.GREEN)


if __name__ == "__main__":
    app()
