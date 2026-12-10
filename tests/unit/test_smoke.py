from typer.testing import CliRunner

import titan
from titan.cli import app
from titan.config import Settings
from titan.db.models import Base


def test_package_version() -> None:
    assert titan.__version__ == "0.1.0"


def test_settings_read_environment(monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@db:5432/x")
    settings = Settings(_env_file=None)
    assert settings.database_url == "postgresql+psycopg://u:p@db:5432/x"


def test_metadata_uses_naming_convention() -> None:
    assert Base.metadata.naming_convention["pk"] == "pk_%(table_name)s"


def test_cli_lists_db_check() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "db-check" in result.output
