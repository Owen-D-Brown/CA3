import sqlite3
from pathlib import Path

import pytest
from scripts.seed_db import seed_db

ROOT = Path(__file__).resolve().parents[1]
TEST_DB = ROOT / "database_testing.db"


@pytest.fixture(scope="session")
def test_database():
    TEST_DB.unlink(missing_ok=True)

    with sqlite3.connect(TEST_DB) as db:
        db.executescript((ROOT / "db_init.sql").read_text(encoding="utf-8"))

    seed_db(TEST_DB)

    yield TEST_DB

    TEST_DB.unlink(missing_ok=True)


@pytest.fixture(scope="session")
def test_db_url(test_database):
    return f"sqlite:///{test_database}"


def pytest_collection_modifyitems(config, items):
    items.sort(key=lambda  item: item.path.name.endswith("_pw.py"))
