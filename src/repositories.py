"""Parameterized SQLite queries for PlacementHub entities."""

from __future__ import annotations

import sqlite3
from typing import Any


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    """Convert a SQLite row to a dictionary."""
    if row is None:
        return None
    return {key: row[key] for key in row.keys()}


def rows_to_dicts(rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    """Convert SQLite rows to dictionaries."""
    return [{key: row[key] for key in row.keys()} for row in rows]


def insert_company(connection: sqlite3.Connection, payload: dict[str, Any]) -> int:
    cursor = connection.execute(
        """
        INSERT INTO companies (
            company_name, job_role, package_lpa, min_cgpa, drive_date,
            first_year_ctc, base_lpa, hired_count, notes, sector, website, job_description
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload["company_name"],
            payload["job_role"],
            payload["package_lpa"],
            payload["min_cgpa"],
            payload["drive_date"],
            payload.get("first_year_ctc"),
            payload.get("base_lpa"),
            payload.get("hired_count", 0),
            payload.get("notes"),
            payload.get("sector"),
            payload.get("website"),
            payload.get("job_description"),
        ),
    )
    return int(cursor.lastrowid)


def update_company(connection: sqlite3.Connection, company_id: int, payload: dict[str, Any]) -> None:
    connection.execute(
        """
        UPDATE companies
        SET company_name = ?, job_role = ?, package_lpa = ?, min_cgpa = ?, drive_date = ?
        WHERE company_id = ?
        """,
        (
            payload["company_name"],
            payload["job_role"],
            payload["package_lpa"],
            payload["min_cgpa"],
            payload["drive_date"],
            company_id,
        ),
    )


def delete_company(connection: sqlite3.Connection, company_id: int) -> None:
    connection.execute("DELETE FROM companies WHERE company_id = ?", (company_id,))


def get_company(connection: sqlite3.Connection, company_id: int) -> dict[str, Any] | None:
    row = connection.execute(
        "SELECT * FROM companies WHERE company_id = ?",
        (company_id,),
    ).fetchone()
    return row_to_dict(row)


def find_company_drive(
    connection: sqlite3.Connection,
    company_name: str,
    job_role: str,
    drive_date: str,
) -> dict[str, Any] | None:
    row = connection.execute(
        """
        SELECT * FROM companies
        WHERE company_name = ? AND job_role = ? AND drive_date = ?
        """,
        (company_name, job_role, drive_date),
    ).fetchone()
    return row_to_dict(row)


def list_companies(
    connection: sqlite3.Connection,
    search: str | None = None,
    drive_date: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> list[dict[str, Any]]:
    query = """
        SELECT
            c.*,
            COUNT(a.application_id) AS applicant_count
        FROM companies c
        LEFT JOIN drive_applications a ON a.company_id = c.company_id
        WHERE 1 = 1
    """
    params: list[Any] = []
    if search:
        query += " AND (c.company_name LIKE ? OR c.job_role LIKE ?)"
        like = f"%{search.strip()}%"
        params.extend([like, like])
    if drive_date:
        query += " AND c.drive_date = ?"
        params.append(drive_date)
    if date_from:
        query += " AND c.drive_date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND c.drive_date <= ?"
        params.append(date_to)
    query += " GROUP BY c.company_id ORDER BY c.drive_date DESC, c.company_name ASC"
    return rows_to_dicts(connection.execute(query, params).fetchall())


def count_company_applications(connection: sqlite3.Connection, company_id: int) -> int:
    row = connection.execute(
        "SELECT COUNT(*) AS total FROM drive_applications WHERE company_id = ?",
        (company_id,),
    ).fetchone()
    return int(row["total"])


def insert_student(connection: sqlite3.Connection, payload: dict[str, Any]) -> int:
    cursor = connection.execute(
        """
        INSERT INTO students (usn, name, department, cgpa)
        VALUES (?, ?, ?, ?)
        """,
        (payload["usn"], payload["name"], payload["department"], payload["cgpa"]),
    )
    return int(cursor.lastrowid)


def update_student(connection: sqlite3.Connection, student_id: int, payload: dict[str, Any]) -> None:
    connection.execute(
        """
        UPDATE students
        SET usn = ?, name = ?, department = ?, cgpa = ?
        WHERE student_id = ?
        """,
        (
            payload["usn"],
            payload["name"],
            payload["department"],
            payload["cgpa"],
            student_id,
        ),
    )


def delete_student(connection: sqlite3.Connection, student_id: int) -> None:
    connection.execute("DELETE FROM students WHERE student_id = ?", (student_id,))


def get_student(connection: sqlite3.Connection, student_id: int) -> dict[str, Any] | None:
    row = connection.execute(
        "SELECT * FROM students WHERE student_id = ?",
        (student_id,),
    ).fetchone()
    return row_to_dict(row)


def get_student_by_usn(connection: sqlite3.Connection, usn: str) -> dict[str, Any] | None:
    row = connection.execute(
        "SELECT * FROM students WHERE usn = ?",
        (usn,),
    ).fetchone()
    return row_to_dict(row)


def list_students(
    connection: sqlite3.Connection,
    search: str | None = None,
    department: str | None = None,
) -> list[dict[str, Any]]:
    query = "SELECT * FROM students WHERE 1 = 1"
    params: list[Any] = []
    if search:
        query += " AND (name LIKE ? OR usn LIKE ?)"
        like = f"%{search.strip()}%"
        params.extend([like, like])
    if department:
        query += " AND department = ?"
        params.append(department)
    query += " ORDER BY department ASC, name ASC"
    return rows_to_dicts(connection.execute(query, params).fetchall())


def count_student_applications(connection: sqlite3.Connection, student_id: int) -> int:
    row = connection.execute(
        "SELECT COUNT(*) AS total FROM drive_applications WHERE student_id = ?",
        (student_id,),
    ).fetchone()
    return int(row["total"])


def insert_application(
    connection: sqlite3.Connection,
    company_id: int,
    student_id: int,
    status: str,
    applied_date: str,
) -> int:
    cursor = connection.execute(
        """
        INSERT INTO drive_applications (company_id, student_id, status, applied_date)
        VALUES (?, ?, ?, ?)
        """,
        (company_id, student_id, status, applied_date),
    )
    return int(cursor.lastrowid)


def get_application(connection: sqlite3.Connection, application_id: int) -> dict[str, Any] | None:
    row = connection.execute(
        """
        SELECT
            a.application_id,
            a.company_id,
            a.student_id,
            a.status,
            a.applied_date,
            c.company_name,
            c.job_role,
            c.package_lpa,
            c.min_cgpa,
            c.drive_date,
            s.usn,
            s.name AS student_name,
            s.department,
            s.cgpa
        FROM drive_applications a
        JOIN companies c ON c.company_id = a.company_id
        JOIN students s ON s.student_id = a.student_id
        WHERE a.application_id = ?
        """,
        (application_id,),
    ).fetchone()
    return row_to_dict(row)


def get_application_for_drive(
    connection: sqlite3.Connection,
    company_id: int,
    student_id: int,
) -> dict[str, Any] | None:
    row = connection.execute(
        """
        SELECT * FROM drive_applications
        WHERE company_id = ? AND student_id = ?
        """,
        (company_id, student_id),
    ).fetchone()
    return row_to_dict(row)


def update_application_status(
    connection: sqlite3.Connection,
    application_id: int,
    status: str,
) -> None:
    connection.execute(
        "UPDATE drive_applications SET status = ? WHERE application_id = ?",
        (status, application_id),
    )


def list_applications(
    connection: sqlite3.Connection,
    search: str | None = None,
    company_id: int | None = None,
    student_id: int | None = None,
    status: str | None = None,
    department: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
) -> list[dict[str, Any]]:
    query = """
        SELECT
            a.application_id,
            a.company_id,
            a.student_id,
            a.status,
            a.applied_date,
            c.company_name,
            c.job_role,
            c.package_lpa,
            c.min_cgpa,
            c.drive_date,
            s.usn,
            s.name AS student_name,
            s.department,
            s.cgpa
        FROM drive_applications a
        JOIN companies c ON c.company_id = a.company_id
        JOIN students s ON s.student_id = a.student_id
        WHERE 1 = 1
    """
    params: list[Any] = []
    if search:
        query += """
            AND (
                c.company_name LIKE ?
                OR c.job_role LIKE ?
                OR s.name LIKE ?
                OR s.usn LIKE ?
                OR a.status LIKE ?
            )
        """
        like = f"%{search.strip()}%"
        params.extend([like, like, like, like, like])
    if company_id is not None:
        query += " AND a.company_id = ?"
        params.append(company_id)
    if student_id is not None:
        query += " AND a.student_id = ?"
        params.append(student_id)
    if status:
        query += " AND a.status = ?"
        params.append(status)
    if department:
        query += " AND s.department = ?"
        params.append(department)
    if date_from:
        query += " AND a.applied_date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND a.applied_date <= ?"
        params.append(date_to)
    query += " ORDER BY a.applied_date DESC, a.application_id DESC"
    return rows_to_dicts(connection.execute(query, params).fetchall())


def fetch_all(connection: sqlite3.Connection, query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    """Execute a parameterized read query and return dictionaries."""
    return rows_to_dicts(connection.execute(query, params).fetchall())


def insert_listing(connection: sqlite3.Connection, payload: dict[str, Any]) -> int:
    cursor = connection.execute(
        """
        INSERT INTO job_listings (
            company_name, title, description, package_lpa, min_cgpa,
            location, deadline, status, created_by, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload["company_name"],
            payload["title"],
            payload["description"],
            payload["package_lpa"],
            payload["min_cgpa"],
            payload["location"],
            payload["deadline"],
            payload.get("status", "Open"),
            payload.get("created_by"),
            payload["created_at"],
        ),
    )
    return int(cursor.lastrowid)


def list_listings(
    connection: sqlite3.Connection,
    company_name: str | None = None,
    status: str | None = None,
) -> list[dict[str, Any]]:
    query = "SELECT * FROM job_listings WHERE 1 = 1"
    params: list[Any] = []
    if company_name:
        query += " AND company_name = ?"
        params.append(company_name)
    if status:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY deadline ASC, listing_id DESC"
    return rows_to_dicts(connection.execute(query, params).fetchall())


def update_listing_status(connection: sqlite3.Connection, listing_id: int, status: str) -> None:
    connection.execute(
        "UPDATE job_listings SET status = ? WHERE listing_id = ?",
        (status, listing_id),
    )


def find_listing(
    connection: sqlite3.Connection,
    company_name: str,
    title: str,
    deadline: str,
) -> dict[str, Any] | None:
    row = connection.execute(
        """
        SELECT * FROM job_listings
        WHERE company_name = ? AND title = ? AND deadline = ?
        """,
        (company_name, title, deadline),
    ).fetchone()
    return row_to_dict(row)


def insert_notice(connection: sqlite3.Connection, payload: dict[str, Any]) -> int:
    cursor = connection.execute(
        """
        INSERT INTO notices (title, body, audience, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (payload["title"], payload["body"], payload["audience"], payload["created_at"]),
    )
    return int(cursor.lastrowid)


def find_notice(connection: sqlite3.Connection, title: str) -> dict[str, Any] | None:
    row = connection.execute(
        "SELECT * FROM notices WHERE title = ?",
        (title,),
    ).fetchone()
    return row_to_dict(row)


def list_notices(
    connection: sqlite3.Connection,
    audience: str | None = None,
) -> list[dict[str, Any]]:
    if audience and audience != "all":
        rows = connection.execute(
            """
            SELECT * FROM notices
            WHERE audience IN ('all', ?)
            ORDER BY created_at DESC, notice_id DESC
            """,
            (audience,),
        ).fetchall()
    else:
        rows = connection.execute(
            "SELECT * FROM notices ORDER BY created_at DESC, notice_id DESC"
        ).fetchall()
    return rows_to_dicts(rows)


def upsert_batch_statistics(connection: sqlite3.Connection, payload: dict[str, Any]) -> None:
    connection.execute(
        """
        INSERT INTO batch_statistics (
            batch_year, program, registered, placed, placed_pct,
            median_ctc, avg_ctc, max_ctc, min_ctc,
            median_first_year, avg_first_year, max_first_year, min_first_year,
            median_base, avg_base, max_base, min_base
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(batch_year, program) DO UPDATE SET
            registered = excluded.registered,
            placed = excluded.placed,
            placed_pct = excluded.placed_pct,
            median_ctc = excluded.median_ctc,
            avg_ctc = excluded.avg_ctc,
            max_ctc = excluded.max_ctc,
            min_ctc = excluded.min_ctc,
            median_first_year = excluded.median_first_year,
            avg_first_year = excluded.avg_first_year,
            max_first_year = excluded.max_first_year,
            min_first_year = excluded.min_first_year,
            median_base = excluded.median_base,
            avg_base = excluded.avg_base,
            max_base = excluded.max_base,
            min_base = excluded.min_base
        """,
        (
            payload["batch_year"],
            payload["program"],
            payload["registered"],
            payload["placed"],
            payload["placed_pct"],
            payload.get("median_ctc"),
            payload.get("avg_ctc"),
            payload.get("max_ctc"),
            payload.get("min_ctc"),
            payload.get("median_first_year"),
            payload.get("avg_first_year"),
            payload.get("max_first_year"),
            payload.get("min_first_year"),
            payload.get("median_base"),
            payload.get("avg_base"),
            payload.get("max_base"),
            payload.get("min_base"),
        ),
    )


def list_batch_statistics(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    return rows_to_dicts(
        connection.execute(
            "SELECT * FROM batch_statistics ORDER BY batch_year DESC, program ASC"
        ).fetchall()
    )


def list_companies_by_name(
    connection: sqlite3.Connection,
    company_name: str,
) -> list[dict[str, Any]]:
    return rows_to_dicts(
        connection.execute(
            """
            SELECT c.*, COUNT(a.application_id) AS applicant_count
            FROM companies c
            LEFT JOIN drive_applications a ON a.company_id = c.company_id
            WHERE c.company_name = ?
            GROUP BY c.company_id
            ORDER BY c.drive_date DESC
            """,
            (company_name,),
        ).fetchall()
    )
