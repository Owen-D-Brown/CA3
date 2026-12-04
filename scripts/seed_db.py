import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TABLES = ("pokemon", "moves", "abilities", "natures", "pokemon_moves", "pokemon_abilities")

DB_PATH = ROOT / "database.db"


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = next(reader)

        rows = []
        for row in reader:
            if row:
                rows.append(tuple(value if value != "" else None for value in row))

    return header, rows


def insert_rows(db, table, header, rows):
    columns = ", ".join(header)
    placeholders = ", ".join(["?"] * len(header))
    db.executemany(f'INSERT OR REPLACE INTO "{table}" ({columns}) VALUES ({placeholders})', rows)


def seed_db(db_path=DB_PATH):
    db_path = Path(db_path)
    if not db_path.is_file():
        raise SystemExit(f"error: no database at {DB_PATH} (build one from db_init.sql first)")

    db = sqlite3.connect(db_path)
    db.execute("PRAGMA foreign_keys = ON")

    with db:
        for table in TABLES:
            header, rows = read_csv(ROOT / "seed" / f"{table}.csv")
            insert_rows(db, table, header, rows)
            print(f"{table}: {len(rows)} rows")

    print(f"done: {db_path}")

