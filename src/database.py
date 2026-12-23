"""SQLite connection management and schema initialization."""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from src.logging_config import get_logger
from src.schema import COMPANY_EXTRA_COLUMNS, CURRENT_SCHEMA_VERSION, SCHEMA_STATEMENTS

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "placement_drives.db"
LOGGER = get_logger()


class DatabaseError(Exception):
    """Raised when a database operation cannot be completed."""


def get_database_path(db_path: str | Path | None = None) -> Path:
    """Resolve the SQLite database path.

    Tests and scripts may pass an explicit path. The application uses
    ``PLACEMENT_DB_PATH`` when set, otherwise ``placement_drives.db`` in
    the project root.
    """
    if db_path is not None:
        return Path(db_path)
    env_path = os.environ.get("PLACEMENT_DB_PATH")
    if env_path:
        return Path(env_path)
    return DEFAULT_DB_PATH


def _configure_connection(connection: sqlite3.Connection) -> None:
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 5000")


@contextmanager
def get_connection(db_path: str | Path | None = None) -> Iterator[sqlite3.Connection]:
    """Yield a configured SQLite connection and manage the transaction."""
    path = get_database_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    _configure_connection(connection)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(db_path: str | Path | None = None) -> Path:
    """Create tables and indexes without modifying existing records."""
    path = get_database_path(db_path)
    try:
        with get_connection(path) as connection:
            for statement in SCHEMA_STATEMENTS:
                connection.execute(statement)
            _migrate_company_columns(connection)
            _backfill_job_descriptions(connection)
            _record_schema_version(connection)
            enabled = connection.execute("PRAGMA foreign_keys").fetchone()[0]
            if int(enabled) != 1:
                raise DatabaseError("SQLite foreign key enforcement could not be enabled.")
    except sqlite3.Error as exc:
        LOGGER.exception("Database initialization failed")
        raise DatabaseError(f"Failed to initialize the database: {exc}") from exc
    return path


def _migrate_company_columns(connection: sqlite3.Connection) -> None:
    """Add optional company columns without rewriting existing rows."""
    existing = {
        row[1] for row in connection.execute("PRAGMA table_info(companies)").fetchall()
    }
    for column, definition in COMPANY_EXTRA_COLUMNS.items():
        if column not in existing:
            connection.execute(f"ALTER TABLE companies ADD COLUMN {column} {definition}")


def _backfill_job_descriptions(connection: sqlite3.Connection) -> None:
    """Fill missing job descriptions without changing existing role details."""
    from src.job_descriptions import build_job_description

    rows = connection.execute(
        """
        SELECT company_id, company_name, job_role, package_lpa, min_cgpa, job_description
        FROM companies
        """
    ).fetchall()
    for row in rows:
        if row["job_description"]:
            continue
        description = build_job_description(
            row["company_name"],
            row["job_role"],
            float(row["package_lpa"]),
            float(row["min_cgpa"]),
        )
        connection.execute(
            "UPDATE companies SET job_description = ? WHERE company_id = ?",
            (description, row["company_id"]),
        )

    listings = connection.execute(
        "SELECT listing_id, company_name, title, description, package_lpa, min_cgpa, location FROM job_listings"
    ).fetchall()
    for listing in listings:
        if listing["description"] and len(str(listing["description"])) >= 180:
            continue
        role = str(listing["title"]).replace("2027 ", "")
        description = build_job_description(
            listing["company_name"],
            role,
            float(listing["package_lpa"]),
            float(listing["min_cgpa"]),
            listing["location"] or "Bengaluru / Hybrid",
        )
        connection.execute(
            "UPDATE job_listings SET description = ? WHERE listing_id = ?",
            (description, listing["listing_id"]),
        )


def _record_schema_version(connection: sqlite3.Connection) -> None:
    """Record the current schema version without rewriting existing rows."""
    from datetime import date

    connection.execute(
        """
        INSERT INTO schema_meta (version, applied_at)
        VALUES (?, ?)
        ON CONFLICT(version) DO NOTHING
        """,
        (CURRENT_SCHEMA_VERSION, date.today().isoformat()),
    )


def foreign_keys_enabled(db_path: str | Path | None = None) -> bool:
    """Return whether foreign key enforcement is active on a new connection."""
    with get_connection(db_path) as connection:
        value = connection.execute("PRAGMA foreign_keys").fetchone()[0]
    return int(value) == 1
