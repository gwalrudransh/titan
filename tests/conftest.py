"""Shared fixtures.

Integration tests skip when Postgres is unreachable, unless TITAN_REQUIRE_DB=1 (set in CI).
"""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import Engine, text
from sqlalchemy.exc import OperationalError

from titan.config import get_settings
from titan.db.engine import make_engine

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def test_db_url() -> str:
    return get_settings().test_database_url


@pytest.fixture(scope="session")
def db_engine(test_db_url: str) -> Iterator[Engine]:
    engine = make_engine(test_db_url)
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except OperationalError as exc:
        engine.dispose()
        if os.environ.get("TITAN_REQUIRE_DB") == "1":
            raise
        pytest.skip(f"Postgres not reachable at TEST_DATABASE_URL: {exc.orig}")
    yield engine
    engine.dispose()


@pytest.fixture
def alembic_config(test_db_url: str) -> Config:
    cfg = Config(str(REPO_ROOT / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", test_db_url)
    cfg.attributes["configure_logger"] = False
    return cfg
