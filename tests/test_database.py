"""Database initialization, persistence, and foreign key tests."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from src.database import foreign_keys_enabled, get_connection, initialize_database
from src.services import create_company, create_student, list_companies, list_students


def test_database_initialization_creates_required_tables(db_path: Path) -> None:
    with get_connection(db_path) as connection:
        tables = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        }
    assert {"companies", "students", "drive_applications", "users", "job_listings", "schema_meta"} <= tables


def test_initialization_preserves_existing_data(db_path: Path) -> None:
    create_company("Helios Cloud", "Cloud Engineer", 12.0, 7.5, "2026-10-06", db_path=db_path)
    initialize_database(db_path)
    companies = list_companies(db_path=db_path)
    assert len(companies) == 1
    assert companies[0]["company_name"] == "Helios Cloud"


def test_foreign_keys_are_enabled(db_path: Path) -> None:
    assert foreign_keys_enabled(db_path) is True


def test_foreign_key_rejects_unknown_company(db_path: Path, eligible_student: dict) -> None:
    with get_connection(db_path) as connection:
        try:
            connection.execute(
                """
                INSERT INTO drive_applications (company_id, student_id, status, applied_date)
                VALUES (?, ?, ?, ?)
                """,
                (999, eligible_student["student_id"], "Applied", "2026-12-23"),
            )
            raised = False
        except sqlite3.IntegrityError:
            raised = True
    assert raised is True


def test_company_and_student_creation(db_path: Path) -> None:
    company = create_company(
        "Nimbus Analytics",
        "Data Analyst",
        8.5,
        7.0,
        "2026-09-18",
        db_path=db_path,
    )
    student = create_student("1PH22IT001", "Arjun Desai", "IT", 8.18, db_path=db_path)
    assert company["company_id"] > 0
    assert student["usn"] == "1PH22IT001"
    assert len(list_companies(db_path=db_path)) == 1
    assert len(list_students(db_path=db_path)) == 1


def test_company_and_student_editing(db_path: Path, sample_company: dict, eligible_student: dict) -> None:
    from src.services import update_company, update_student

    updated_company = update_company(
        sample_company["company_id"],
        "Vertex Systems",
        "Platform Engineer",
        15.0,
        8.2,
        "2027-01-20",
        db_path=db_path,
    )
    updated_student = update_student(
        eligible_student["student_id"],
        eligible_student["usn"],
        "Aarav Mehta",
        "CSE",
        8.90,
        db_path=db_path,
    )
    assert updated_company["job_role"] == "Platform Engineer"
    assert updated_student["cgpa"] == 8.90
