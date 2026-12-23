"""Analytics and report queries computed from live database records."""

from __future__ import annotations

from datetime import date
from io import StringIO
from pathlib import Path
from typing import Any

import pandas as pd

from src.database import get_connection, initialize_database
from src.validators import format_date, parse_date


def _ensure_db(db_path: str | Path | None = None) -> None:
    initialize_database(db_path)


def _read_frame(query: str, params: tuple[Any, ...] = (), db_path: str | Path | None = None) -> pd.DataFrame:
    _ensure_db(db_path)
    with get_connection(db_path) as connection:
        return pd.read_sql_query(query, connection, params=params)


def _date_clause(
    column: str,
    date_from: Any | None,
    date_to: Any | None,
) -> tuple[str, list[Any]]:
    clauses: list[str] = []
    params: list[Any] = []
    if date_from:
        clauses.append(f"{column} >= ?")
        params.append(format_date(parse_date(date_from, "Start date")))
    if date_to:
        clauses.append(f"{column} <= ?")
        params.append(format_date(parse_date(date_to, "End date")))
    if not clauses:
        return "", params
    return " AND " + " AND ".join(clauses), params


def dataframe_to_csv(frame: pd.DataFrame) -> str:
    """Serialize a DataFrame to CSV text."""
    buffer = StringIO()
    frame.to_csv(buffer, index=False)
    return buffer.getvalue()


def get_dashboard_metrics(db_path: str | Path | None = None) -> dict[str, Any]:
    """Return KPI values calculated from current records."""
    companies = _read_frame("SELECT COUNT(*) AS total FROM companies", db_path=db_path)
    students = _read_frame("SELECT COUNT(*) AS total FROM students", db_path=db_path)
    applications = _read_frame("SELECT COUNT(*) AS total FROM drive_applications", db_path=db_path)
    selected_applications = _read_frame(
        "SELECT COUNT(*) AS total FROM drive_applications WHERE status = 'Selected'",
        db_path=db_path,
    )
    selected_students = _read_frame(
        """
        SELECT COUNT(DISTINCT student_id) AS total
        FROM drive_applications
        WHERE status = 'Selected'
        """,
        db_path=db_path,
    )
    today = date.today().isoformat()
    upcoming = _read_frame(
        "SELECT COUNT(*) AS total FROM companies WHERE drive_date >= ?",
        (today,),
        db_path=db_path,
    )

    total_applications = int(applications.iloc[0]["total"])
    selected_application_count = int(selected_applications.iloc[0]["total"])
    selection_rate = (
        round((selected_application_count / total_applications) * 100, 2)
        if total_applications
        else 0.0
    )

    return {
        "total_companies": int(companies.iloc[0]["total"]),
        "total_students": int(students.iloc[0]["total"]),
        "total_drives": int(companies.iloc[0]["total"]),
        "total_applications": total_applications,
        "selected_applications": selected_application_count,
        "total_selected_students": int(selected_students.iloc[0]["total"]),
        "selection_rate": selection_rate,
        "upcoming_drives": int(upcoming.iloc[0]["total"]),
    }


def get_upcoming_drives(db_path: str | Path | None = None) -> pd.DataFrame:
    today = date.today().isoformat()
    return _read_frame(
        """
        SELECT
            c.company_id,
            c.company_name,
            c.job_role,
            c.package_lpa,
            c.min_cgpa,
            c.drive_date,
            COUNT(a.application_id) AS applicant_count
        FROM companies c
        LEFT JOIN drive_applications a ON a.company_id = c.company_id
        WHERE c.drive_date >= ?
        GROUP BY c.company_id
        ORDER BY c.drive_date ASC, c.company_name ASC
        """,
        (today,),
        db_path=db_path,
    )


def get_recent_applications(limit: int = 8, db_path: str | Path | None = None) -> pd.DataFrame:
    return _read_frame(
        """
        SELECT
            a.application_id,
            s.name AS student_name,
            s.usn,
            s.department,
            c.company_name,
            c.job_role,
            a.status,
            a.applied_date
        FROM drive_applications a
        JOIN students s ON s.student_id = a.student_id
        JOIN companies c ON c.company_id = a.company_id
        ORDER BY a.applied_date DESC, a.application_id DESC
        LIMIT ?
        """,
        (limit,),
        db_path=db_path,
    )


def get_applications_by_company(db_path: str | Path | None = None) -> pd.DataFrame:
    return _read_frame(
        """
        SELECT
            c.company_name || ' — ' || c.job_role AS drive_label,
            c.company_name,
            c.job_role,
            COUNT(a.application_id) AS applications
        FROM companies c
        LEFT JOIN drive_applications a ON a.company_id = c.company_id
        GROUP BY c.company_id
        ORDER BY applications DESC, c.company_name ASC
        """,
        db_path=db_path,
    )


def get_selections_by_department(db_path: str | Path | None = None) -> pd.DataFrame:
    return _read_frame(
        """
        SELECT
            s.department,
            COUNT(DISTINCT CASE WHEN a.status = 'Selected' THEN a.student_id END) AS selected_students,
            COUNT(a.application_id) AS applications
        FROM students s
        LEFT JOIN drive_applications a ON a.student_id = s.student_id
        GROUP BY s.department
        ORDER BY s.department ASC
        """,
        db_path=db_path,
    )


def get_package_distribution(db_path: str | Path | None = None) -> pd.DataFrame:
    return _read_frame(
        """
        SELECT company_name, job_role, package_lpa, drive_date
        FROM companies
        ORDER BY package_lpa DESC, company_name ASC
        """,
        db_path=db_path,
    )


def get_status_breakdown(db_path: str | Path | None = None) -> pd.DataFrame:
    return _read_frame(
        """
        SELECT status, COUNT(*) AS total
        FROM drive_applications
        GROUP BY status
        ORDER BY total DESC, status ASC
        """,
        db_path=db_path,
    )


def get_drive_statistics(
    company_id: int | None = None,
    department: str | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    db_path: str | Path | None = None,
) -> pd.DataFrame:
    date_sql, date_params = _date_clause("c.drive_date", date_from, date_to)
    query = f"""
        SELECT
            c.company_id,
            c.company_name,
            c.job_role,
            c.package_lpa,
            c.min_cgpa,
            c.drive_date,
            COUNT(a.application_id) AS applications,
            COALESCE(SUM(CASE WHEN a.status = 'Shortlisted' THEN 1 ELSE 0 END), 0) AS shortlisted,
            COALESCE(SUM(CASE WHEN a.status = 'Selected' THEN 1 ELSE 0 END), 0) AS selected_applications,
            COALESCE(SUM(CASE WHEN a.status = 'Rejected' THEN 1 ELSE 0 END), 0) AS rejected,
            COUNT(DISTINCT CASE WHEN a.status = 'Selected' THEN a.student_id END) AS selected_students
        FROM companies c
        LEFT JOIN drive_applications a ON a.company_id = c.company_id
        LEFT JOIN students s ON s.student_id = a.student_id
        WHERE 1 = 1
        {date_sql}
    """
    params: list[Any] = list(date_params)
    if company_id is not None:
        query += " AND c.company_id = ?"
        params.append(company_id)
    if department:
        query += " AND (s.department = ? OR a.application_id IS NULL)"
        params.append(department)
    query += """
        GROUP BY c.company_id
        ORDER BY c.drive_date DESC, c.company_name ASC
    """
    frame = _read_frame(query, tuple(params), db_path=db_path)
    if frame.empty:
        return frame
    frame["selection_rate"] = frame.apply(
        lambda row: round((row["selected_applications"] / row["applications"]) * 100, 2)
        if row["applications"]
        else 0.0,
        axis=1,
    )
    return frame


def get_department_statistics(
    company_id: int | None = None,
    department: str | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    db_path: str | Path | None = None,
) -> pd.DataFrame:
    date_sql, date_params = _date_clause("c.drive_date", date_from, date_to)
    application_filter = f"""
        SELECT a.application_id, a.student_id, a.status, a.company_id
        FROM drive_applications a
        JOIN companies c ON c.company_id = a.company_id
        WHERE 1 = 1
        {date_sql}
    """
    params: list[Any] = list(date_params)
    if company_id is not None:
        application_filter += " AND a.company_id = ?"
        params.append(company_id)

    query = f"""
        SELECT
            s.department,
            COUNT(DISTINCT s.student_id) AS students,
            COUNT(a.application_id) AS applications,
            COUNT(DISTINCT CASE WHEN a.status = 'Selected' THEN a.student_id END) AS selected_students,
            COALESCE(SUM(CASE WHEN a.status = 'Selected' THEN 1 ELSE 0 END), 0) AS selected_applications
        FROM students s
        LEFT JOIN ({application_filter}) a ON a.student_id = s.student_id
        WHERE 1 = 1
    """
    if department:
        query += " AND s.department = ?"
        params.append(department)
    query += " GROUP BY s.department ORDER BY s.department ASC"
    frame = _read_frame(query, tuple(params), db_path=db_path)
    if frame.empty:
        return frame
    frame["placement_rate"] = frame.apply(
        lambda row: round((row["selected_students"] / row["students"]) * 100, 2)
        if row["students"]
        else 0.0,
        axis=1,
    )
    return frame


def get_company_selection_rates(
    company_id: int | None = None,
    department: str | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    db_path: str | Path | None = None,
) -> pd.DataFrame:
    date_sql, date_params = _date_clause("c.drive_date", date_from, date_to)
    query = f"""
        SELECT
            c.company_name,
            c.job_role,
            c.package_lpa,
            c.drive_date,
            COUNT(a.application_id) AS applications,
            COALESCE(SUM(CASE WHEN a.status = 'Selected' THEN 1 ELSE 0 END), 0) AS selected_applications,
            COUNT(DISTINCT CASE WHEN a.status = 'Selected' THEN a.student_id END) AS selected_students
        FROM companies c
        LEFT JOIN drive_applications a ON a.company_id = c.company_id
        LEFT JOIN students s ON s.student_id = a.student_id
        WHERE 1 = 1
        {date_sql}
    """
    params: list[Any] = list(date_params)
    if company_id is not None:
        query += " AND c.company_id = ?"
        params.append(company_id)
    if department:
        query += " AND (s.department = ? OR a.application_id IS NULL)"
        params.append(department)
    query += """
        GROUP BY c.company_id
        ORDER BY selected_applications DESC, c.company_name ASC
    """
    frame = _read_frame(query, tuple(params), db_path=db_path)
    if frame.empty:
        return frame
    frame["selection_rate"] = frame.apply(
        lambda row: round((row["selected_applications"] / row["applications"]) * 100, 2)
        if row["applications"]
        else 0.0,
        axis=1,
    )
    return frame


def get_package_summary(
    company_id: int | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    date_sql, date_params = _date_clause("drive_date", date_from, date_to)
    query = f"SELECT package_lpa FROM companies WHERE 1 = 1 {date_sql}"
    params: list[Any] = list(date_params)
    if company_id is not None:
        query += " AND company_id = ?"
        params.append(company_id)
    frame = _read_frame(query, tuple(params), db_path=db_path)
    if frame.empty:
        return {
            "highest_package": 0.0,
            "average_package": 0.0,
            "lowest_package": 0.0,
            "drive_count": 0,
        }
    return {
        "highest_package": round(float(frame["package_lpa"].max()), 2),
        "average_package": round(float(frame["package_lpa"].mean()), 2),
        "lowest_package": round(float(frame["package_lpa"].min()), 2),
        "drive_count": int(len(frame)),
    }


def get_report_totals(
    company_id: int | None = None,
    department: str | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Return selected-application and unique-student totals for reports."""
    date_sql, date_params = _date_clause("c.drive_date", date_from, date_to)
    query = f"""
        SELECT
            COUNT(a.application_id) AS total_applications,
            COALESCE(SUM(CASE WHEN a.status = 'Selected' THEN 1 ELSE 0 END), 0) AS selected_applications,
            COUNT(DISTINCT CASE WHEN a.status = 'Selected' THEN a.student_id END) AS selected_students
        FROM drive_applications a
        JOIN companies c ON c.company_id = a.company_id
        JOIN students s ON s.student_id = a.student_id
        WHERE 1 = 1
        {date_sql}
    """
    params: list[Any] = list(date_params)
    if company_id is not None:
        query += " AND a.company_id = ?"
        params.append(company_id)
    if department:
        query += " AND s.department = ?"
        params.append(department)
    frame = _read_frame(query, tuple(params), db_path=db_path)
    packages = get_package_summary(
        company_id=company_id,
        date_from=date_from,
        date_to=date_to,
        db_path=db_path,
    )
    selected_applications = int(frame.iloc[0]["selected_applications"] or 0)
    total_applications = int(frame.iloc[0]["total_applications"] or 0)
    selected_students = int(frame.iloc[0]["selected_students"] or 0)
    selection_rate = (
        round((selected_applications / total_applications) * 100, 2) if total_applications else 0.0
    )
    return {
        "total_applications": total_applications,
        "selected_applications": selected_applications,
        "total_selected_students": selected_students,
        "selection_rate": selection_rate,
        **packages,
    }


def get_placement_funnel(
    company_id: int | None = None,
    department: str | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    db_path: str | Path | None = None,
) -> pd.DataFrame:
    date_sql, date_params = _date_clause("c.drive_date", date_from, date_to)
    query = f"""
        SELECT a.status, COUNT(*) AS total
        FROM drive_applications a
        JOIN companies c ON c.company_id = a.company_id
        JOIN students s ON s.student_id = a.student_id
        WHERE 1 = 1
        {date_sql}
    """
    params: list[Any] = list(date_params)
    if company_id is not None:
        query += " AND a.company_id = ?"
        params.append(company_id)
    if department:
        query += " AND s.department = ?"
        params.append(department)
    query += " GROUP BY a.status"
    frame = _read_frame(query, tuple(params), db_path=db_path)
    order = ["Applied", "Shortlisted", "Selected", "Rejected"]
    counts = {status: 0 for status in order}
    if not frame.empty:
        for _, row in frame.iterrows():
            counts[str(row["status"])] = int(row["total"])
    return pd.DataFrame({"status": order, "total": [counts[status] for status in order]})


def get_filtered_applications(
    company_id: int | None = None,
    department: str | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    db_path: str | Path | None = None,
) -> pd.DataFrame:
    date_sql, date_params = _date_clause("c.drive_date", date_from, date_to)
    query = f"""
        SELECT
            a.application_id,
            c.company_name,
            c.job_role,
            c.package_lpa,
            c.drive_date,
            s.usn,
            s.name AS student_name,
            s.department,
            s.cgpa,
            a.status,
            a.applied_date
        FROM drive_applications a
        JOIN companies c ON c.company_id = a.company_id
        JOIN students s ON s.student_id = a.student_id
        WHERE 1 = 1
        {date_sql}
    """
    params: list[Any] = list(date_params)
    if company_id is not None:
        query += " AND a.company_id = ?"
        params.append(company_id)
    if department:
        query += " AND s.department = ?"
        params.append(department)
    query += " ORDER BY c.drive_date DESC, c.company_name ASC, s.name ASC"
    return _read_frame(query, tuple(params), db_path=db_path)


def get_eligible_student_count(db_path: str | Path | None = None) -> int:
    """Count students eligible for at least one upcoming drive, or any drive if none are upcoming."""
    today = date.today().isoformat()
    upcoming = _read_frame(
        "SELECT MIN(min_cgpa) AS min_cgpa FROM companies WHERE drive_date >= ?",
        (today,),
        db_path=db_path,
    )
    min_cgpa = upcoming.iloc[0]["min_cgpa"]
    if pd.isna(min_cgpa):
        fallback = _read_frame("SELECT MIN(min_cgpa) AS min_cgpa FROM companies", db_path=db_path)
        min_cgpa = fallback.iloc[0]["min_cgpa"]
    if pd.isna(min_cgpa):
        return 0
    eligible = _read_frame(
        "SELECT COUNT(*) AS total FROM students WHERE cgpa >= ?",
        (float(min_cgpa),),
        db_path=db_path,
    )
    return int(eligible.iloc[0]["total"])


def get_shortlisted_count(db_path: str | Path | None = None) -> int:
    frame = _read_frame(
        "SELECT COUNT(*) AS total FROM drive_applications WHERE status = 'Shortlisted'",
        db_path=db_path,
    )
    return int(frame.iloc[0]["total"])


def get_active_company_count(db_path: str | Path | None = None) -> int:
    frame = _read_frame(
        "SELECT COUNT(DISTINCT company_name) AS total FROM companies",
        db_path=db_path,
    )
    return int(frame.iloc[0]["total"])


def get_placement_rate(db_path: str | Path | None = None) -> float:
    """Placement rate = unique selected students / registered students."""
    students = _read_frame("SELECT COUNT(*) AS total FROM students", db_path=db_path)
    selected = _read_frame(
        "SELECT COUNT(DISTINCT student_id) AS total FROM drive_applications WHERE status = 'Selected'",
        db_path=db_path,
    )
    total_students = int(students.iloc[0]["total"])
    if total_students == 0:
        return 0.0
    return round((int(selected.iloc[0]["total"]) / total_students) * 100, 2)


def get_recent_selections(limit: int = 8, db_path: str | Path | None = None) -> pd.DataFrame:
    return _read_frame(
        """
        SELECT
            s.name AS student_name,
            s.usn,
            s.department,
            c.company_name,
            c.package_lpa,
            a.applied_date
        FROM drive_applications a
        JOIN students s ON s.student_id = a.student_id
        JOIN companies c ON c.company_id = a.company_id
        WHERE a.status = 'Selected'
        ORDER BY a.applied_date DESC, a.application_id DESC
        LIMIT ?
        """,
        (limit,),
        db_path=db_path,
    )


def get_monthly_placement_trends(db_path: str | Path | None = None) -> pd.DataFrame:
    return _read_frame(
        """
        SELECT
            substr(c.drive_date, 1, 7) AS month,
            COUNT(a.application_id) AS applications,
            SUM(CASE WHEN a.status = 'Selected' THEN 1 ELSE 0 END) AS selections
        FROM companies c
        LEFT JOIN drive_applications a ON a.company_id = c.company_id
        GROUP BY substr(c.drive_date, 1, 7)
        ORDER BY month ASC
        """,
        db_path=db_path,
    )


def get_median_package(
    company_id: int | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    db_path: str | Path | None = None,
) -> float:
    date_sql, date_params = _date_clause("drive_date", date_from, date_to)
    query = f"SELECT package_lpa FROM companies WHERE 1 = 1 {date_sql}"
    params: list[Any] = list(date_params)
    if company_id is not None:
        query += " AND company_id = ?"
        params.append(company_id)
    frame = _read_frame(query, tuple(params), db_path=db_path)
    if frame.empty:
        return 0.0
    return round(float(frame["package_lpa"].median()), 2)
