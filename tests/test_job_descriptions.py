"""Job description generation and backfill tests."""

from __future__ import annotations

from src.database import get_connection, initialize_database
from src.job_descriptions import build_job_description
from src.services import create_company, get_company


def test_build_job_description_includes_role_details() -> None:
    text = build_job_description("Google", "Software Engineer", 56.0, 8.0)
    assert "Google" in text
    assert "Software Engineer" in text
    assert "56.00 LPA" in text
    assert "CGPA 8.00" in text


def test_created_drive_stores_job_description(db_path) -> None:
    company = create_company(
        "Google",
        "Software Engineer",
        56.0,
        8.0,
        "2027-01-20",
        db_path=db_path,
    )
    stored = get_company(company["company_id"], db_path=db_path)
    assert stored["job_description"]
    assert "Software Engineer" in stored["job_description"]


def test_initialize_backfills_missing_descriptions(db_path) -> None:
    with get_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO companies (company_name, job_role, package_lpa, min_cgpa, drive_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("Microsoft", "Software Engineer", 57.0, 8.0, "2026-11-01"),
        )
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        row = connection.execute(
            "SELECT job_description FROM companies WHERE company_name = ?",
            ("Microsoft",),
        ).fetchone()
    assert row["job_description"]
    assert "Microsoft" in row["job_description"]
