"""
Database migration: add machine_risk_profiles.

Run from the project root:
    python scripts/migrate_add_risk_profiles.py

This migration does not alter or delete existing tables or rows.
It creates a timestamped copy of the SQLite database before applying
the schema change.
"""

from __future__ import annotations

import shutil
import sqlite3
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "machine_management.db"


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS machine_risk_profiles (
    machine_id INTEGER PRIMARY KEY,

    criticality_level INTEGER NOT NULL DEFAULT 3
        CHECK (criticality_level BETWEEN 1 AND 5),

    failure_impact REAL NOT NULL DEFAULT 0
        CHECK (failure_impact >= 0),

    currency_unit TEXT NOT NULL DEFAULT 'VND',

    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (machine_id)
        REFERENCES machines(id)
        ON DELETE CASCADE
);
"""


def main() -> None:
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_PATH}\n"
            "Check that you run this script inside the project structure."
        )

    backup_stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = DATABASE_PATH.with_name(
        f"{DATABASE_PATH.stem}_before_risk_profiles_{backup_stamp}"
        f"{DATABASE_PATH.suffix}"
    )

    shutil.copy2(DATABASE_PATH, backup_path)
    print(f"Database backup created: {backup_path}")

    connection = sqlite3.connect(DATABASE_PATH)
    try:
        connection.execute("PRAGMA foreign_keys = ON")

        existing_tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }

        if "machines" not in existing_tables:
            raise RuntimeError(
                "Required table 'machines' does not exist. "
                "Migration was not applied."
            )

        connection.execute(CREATE_TABLE_SQL)
        connection.commit()

        columns = connection.execute(
            "PRAGMA table_info(machine_risk_profiles)"
        ).fetchall()

        print("\nMigration completed successfully.")
        print("New table: machine_risk_profiles")
        print("Columns:")
        for column in columns:
            print(f"  - {column[1]} ({column[2]})")

        row_count = connection.execute(
            "SELECT COUNT(*) FROM machine_risk_profiles"
        ).fetchone()[0]
        print(f"\nExisting risk profiles: {row_count}")
        print("Existing machines, predictions, and maintenance records "
              "were not modified.")
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    main()
