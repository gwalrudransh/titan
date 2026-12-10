import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect, text

pytestmark = pytest.mark.integration


def test_connects_to_postgres_16(db_engine: Engine) -> None:
    with db_engine.connect() as conn:
        version = conn.execute(text("SHOW server_version_num")).scalar_one()
    assert int(version) >= 160000


def test_migrations_up_and_down(db_engine: Engine, alembic_config: Config) -> None:
    command.upgrade(alembic_config, "head")
    assert "alembic_version" in inspect(db_engine).get_table_names()
    with db_engine.connect() as conn:
        assert conn.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
    command.downgrade(alembic_config, "base")
    with db_engine.connect() as conn:
        assert conn.execute(text("SELECT count(*) FROM alembic_version")).scalar_one() == 0
