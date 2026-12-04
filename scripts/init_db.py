import sqlite3
from pathlib import Path

from scripts.seed_db import seed_db

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database.db"


def main():
    with sqlite3.connect(DB_PATH) as db:
        db.executescript((ROOT / "db_init.sql").read_text(encoding="utf-8"))
    seed_db(DB_PATH)


if __name__ == "__main__":
    main()