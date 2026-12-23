"""Business operations for companies, students, eligibility, and applications."""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path
from typing import Any

from src import repositories as repo
from src.database import DatabaseError, get_connection, initialize_database
from src.eligibility import explain_eligibility
from src.job_descriptions import build_job_description
from src.logging_config import get_logger
from src.validators import (
    ValidationError,
    format_date,
    is_eligible,
    parse_date,
    validate_company_payload,
    validate_status,
    validate_student_payload,
)

LOGGER = get_logger()


class PlacementError(Exception):
    """Raised when a placement-cell operation cannot be completed."""


def _ensure_db(db_path: str | Path | None = None) -> None:
    initialize_database(db_path)


def create_company(
    company_name: Any,
    job_role: Any,
    package_lpa: Any,
    min_cgpa: Any,
    drive_date: Any,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Create a company drive after validating all fields."""
    _ensure_db(db_path)
    payload = validate_company_payload(company_name, job_role, package_lpa, min_cgpa, drive_date)
    payload["job_description"] = build_job_description(
        payload["company_name"],
        payload["job_role"],
        payload["package_lpa"],
        payload["min_cgpa"],
    )
    try:
        with get_connection(db_path) as connection:
            company_id = repo.insert_company(connection, payload)
            company = repo.get_company(connection, company_id)
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not create the company drive: {exc}") from exc
    if company is None:
        raise DatabaseError("Company drive was created but could not be reloaded.")
    return company


def update_company(
    company_id: int,
    company_name: Any,
    job_role: Any,
    package_lpa: Any,
    min_cgpa: Any,
    drive_date: Any,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Update an existing company drive."""
    _ensure_db(db_path)
    payload = validate_company_payload(company_name, job_role, package_lpa, min_cgpa, drive_date)
    try:
        with get_connection(db_path) as connection:
            existing = repo.get_company(connection, company_id)
            if existing is None:
                raise PlacementError("The selected company drive was not found.")
            repo.update_company(connection, company_id, payload)
            company = repo.get_company(connection, company_id)
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not update the company drive: {exc}") from exc
    if company is None:
        raise DatabaseError("Company drive was updated but could not be reloaded.")
    return company


def delete_company(company_id: int, db_path: str | Path | None = None) -> None:
    """Delete a company drive when it has no applications."""
    _ensure_db(db_path)
    try:
        with get_connection(db_path) as connection:
            existing = repo.get_company(connection, company_id)
            if existing is None:
                raise PlacementError("The selected company drive was not found.")
            application_count = repo.count_company_applications(connection, company_id)
            if application_count:
                raise PlacementError(
                    "This drive cannot be deleted because applications already exist. "
                    "Remove or complete those applications first."
                )
            repo.delete_company(connection, company_id)
    except sqlite3.IntegrityError as exc:
        raise PlacementError(
            "This drive cannot be deleted because related applications still exist."
        ) from exc
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not delete the company drive: {exc}") from exc


def get_company(company_id: int, db_path: str | Path | None = None) -> dict[str, Any]:
    _ensure_db(db_path)
    with get_connection(db_path) as connection:
        company = repo.get_company(connection, company_id)
    if company is None:
        raise PlacementError("The selected company drive was not found.")
    return company


def list_companies(
    search: str | None = None,
    drive_date: Any | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    db_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    _ensure_db(db_path)
    parsed_drive_date = format_date(parse_date(drive_date, "Drive date")) if drive_date else None
    parsed_from = format_date(parse_date(date_from, "Start date")) if date_from else None
    parsed_to = format_date(parse_date(date_to, "End date")) if date_to else None
    with get_connection(db_path) as connection:
        return repo.list_companies(
            connection,
            search=search,
            drive_date=parsed_drive_date,
            date_from=parsed_from,
            date_to=parsed_to,
        )


def create_student(
    usn: Any,
    name: Any,
    department: Any,
    cgpa: Any,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Create a student record. USN values must be unique."""
    _ensure_db(db_path)
    payload = validate_student_payload(usn, name, department, cgpa)
    try:
        with get_connection(db_path) as connection:
            if repo.get_student_by_usn(connection, payload["usn"]) is not None:
                raise PlacementError(f"A student with USN {payload['usn']} already exists.")
            student_id = repo.insert_student(connection, payload)
            student = repo.get_student(connection, student_id)
    except sqlite3.IntegrityError as exc:
        raise PlacementError(f"A student with USN {payload['usn']} already exists.") from exc
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not create the student record: {exc}") from exc
    if student is None:
        raise DatabaseError("Student was created but could not be reloaded.")
    return student


def update_student(
    student_id: int,
    usn: Any,
    name: Any,
    department: Any,
    cgpa: Any,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Update an existing student record."""
    _ensure_db(db_path)
    payload = validate_student_payload(usn, name, department, cgpa)
    try:
        with get_connection(db_path) as connection:
            existing = repo.get_student(connection, student_id)
            if existing is None:
                raise PlacementError("The selected student was not found.")
            duplicate = repo.get_student_by_usn(connection, payload["usn"])
            if duplicate is not None and int(duplicate["student_id"]) != int(student_id):
                raise PlacementError(f"A student with USN {payload['usn']} already exists.")
            repo.update_student(connection, student_id, payload)
            student = repo.get_student(connection, student_id)
    except sqlite3.IntegrityError as exc:
        raise PlacementError(f"A student with USN {payload['usn']} already exists.") from exc
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not update the student record: {exc}") from exc
    if student is None:
        raise DatabaseError("Student was updated but could not be reloaded.")
    return student


def delete_student(student_id: int, db_path: str | Path | None = None) -> None:
    """Delete a student when no applications are linked."""
    _ensure_db(db_path)
    try:
        with get_connection(db_path) as connection:
            existing = repo.get_student(connection, student_id)
            if existing is None:
                raise PlacementError("The selected student was not found.")
            application_count = repo.count_student_applications(connection, student_id)
            if application_count:
                raise PlacementError(
                    "This student cannot be deleted because applications already exist."
                )
            repo.delete_student(connection, student_id)
    except sqlite3.IntegrityError as exc:
        raise PlacementError(
            "This student cannot be deleted because related applications still exist."
        ) from exc
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not delete the student record: {exc}") from exc


def get_student(student_id: int, db_path: str | Path | None = None) -> dict[str, Any]:
    _ensure_db(db_path)
    with get_connection(db_path) as connection:
        student = repo.get_student(connection, student_id)
    if student is None:
        raise PlacementError("The selected student was not found.")
    return student


def list_students(
    search: str | None = None,
    department: str | None = None,
    db_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    _ensure_db(db_path)
    with get_connection(db_path) as connection:
        return repo.list_students(connection, search=search, department=department)


def evaluate_eligibility(
    company_id: int,
    department: str | None = None,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Categorize students for a drive using the CGPA rule."""
    _ensure_db(db_path)
    company = get_company(company_id, db_path=db_path)
    students = list_students(department=department, db_path=db_path)
    eligible: list[dict[str, Any]] = []
    ineligible: list[dict[str, Any]] = []
    min_cgpa = float(company["min_cgpa"])

    for student in students:
        record = dict(student)
        student_cgpa = float(student["cgpa"])
        explanation = explain_eligibility(student_cgpa, min_cgpa)
        record["eligible"] = explanation["eligible"]
        record["eligibility_reason"] = explanation["explanation"]
        if record["eligible"]:
            eligible.append(record)
        else:
            ineligible.append(record)

    return {
        "company": company,
        "min_cgpa": min_cgpa,
        "eligible": eligible,
        "ineligible": ineligible,
        "eligible_count": len(eligible),
        "ineligible_count": len(ineligible),
        "department": department,
    }


def register_application(
    company_id: int,
    student_id: int,
    applied_date: Any | None = None,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Register an eligible student for a drive with status Applied."""
    _ensure_db(db_path)
    application_date = format_date(applied_date or date.today())
    try:
        with get_connection(db_path) as connection:
            company = repo.get_company(connection, company_id)
            if company is None:
                raise PlacementError("The selected company drive was not found.")
            student = repo.get_student(connection, student_id)
            if student is None:
                raise PlacementError("The selected student was not found.")
            if not is_eligible(float(student["cgpa"]), float(company["min_cgpa"])):
                raise PlacementError(
                    f"{student['name']} is not eligible for {company['company_name']}. "
                    f"Required CGPA is {float(company['min_cgpa']):.2f}; "
                    f"student CGPA is {float(student['cgpa']):.2f}."
                )
            existing = repo.get_application_for_drive(connection, company_id, student_id)
            if existing is not None:
                raise PlacementError(
                    f"{student['name']} has already applied to {company['company_name']} "
                    f"for the {company['job_role']} drive."
                )
            application_id = repo.insert_application(
                connection,
                company_id,
                student_id,
                "Applied",
                application_date,
            )
            application = repo.get_application(connection, application_id)
    except sqlite3.IntegrityError as exc:
        raise PlacementError(
            "This student has already applied to the selected company drive."
        ) from exc
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not register the application: {exc}") from exc
    if application is None:
        raise DatabaseError("Application was created but could not be reloaded.")
    return application


def update_application_status(
    application_id: int,
    status: Any,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Update the status of an existing application."""
    _ensure_db(db_path)
    normalized_status = validate_status(status)
    try:
        with get_connection(db_path) as connection:
            existing = repo.get_application(connection, application_id)
            if existing is None:
                raise PlacementError("The selected application was not found.")
            repo.update_application_status(connection, application_id, normalized_status)
            application = repo.get_application(connection, application_id)
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not update the application status: {exc}") from exc
    if application is None:
        raise DatabaseError("Application status was updated but could not be reloaded.")
    return application


def list_applications(
    search: str | None = None,
    company_id: int | None = None,
    student_id: int | None = None,
    status: str | None = None,
    department: str | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    db_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    _ensure_db(db_path)
    parsed_from = format_date(parse_date(date_from, "Start date")) if date_from else None
    parsed_to = format_date(parse_date(date_to, "End date")) if date_to else None
    if status:
        status = validate_status(status)
    with get_connection(db_path) as connection:
        return repo.list_applications(
            connection,
            search=search,
            company_id=company_id,
            student_id=student_id,
            status=status,
            department=department,
            date_from=parsed_from,
            date_to=parsed_to,
        )


def list_eligible_unapplied_students(
    company_id: int,
    db_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Return eligible students who have not yet applied to the drive."""
    evaluation = evaluate_eligibility(company_id, db_path=db_path)
    applications = list_applications(company_id=company_id, db_path=db_path)
    applied_ids = {int(item["student_id"]) for item in applications}
    return [
        student
        for student in evaluation["eligible"]
        if int(student["student_id"]) not in applied_ids
    ]


def get_student_application_history(
    student_id: int,
    db_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    get_student(student_id, db_path=db_path)
    return list_applications(student_id=student_id, db_path=db_path)


def create_listing(
    company_name: Any,
    title: Any,
    description: Any,
    package_lpa: Any,
    min_cgpa: Any,
    location: Any,
    deadline: Any,
    created_by: int | None = None,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Create a career listing for a recruiting company."""
    from datetime import date as date_cls

    from src.validators import validate_cgpa, validate_package

    _ensure_db(db_path)
    payload = {
        "company_name": str(company_name).strip(),
        "title": str(title).strip(),
        "description": str(description).strip(),
        "package_lpa": validate_package(package_lpa),
        "min_cgpa": validate_cgpa(min_cgpa, "Minimum CGPA"),
        "location": str(location).strip(),
        "deadline": format_date(parse_date(deadline, "Deadline")),
        "status": "Open",
        "created_by": created_by,
        "created_at": date_cls.today().isoformat(),
    }
    if len(payload["company_name"]) < 2:
        raise ValidationError("Company name is required.")
    if len(payload["title"]) < 2:
        raise ValidationError("Job title is required.")
    if len(payload["description"]) < 10:
        raise ValidationError("Description must be at least 10 characters.")
    if len(payload["location"]) < 2:
        raise ValidationError("Location is required.")
    with get_connection(db_path) as connection:
        listing_id = repo.insert_listing(connection, payload)
        row = connection.execute(
            "SELECT * FROM job_listings WHERE listing_id = ?",
            (listing_id,),
        ).fetchone()
    return {key: row[key] for key in row.keys()}


def list_listings(
    company_name: str | None = None,
    status: str | None = None,
    db_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    _ensure_db(db_path)
    with get_connection(db_path) as connection:
        return repo.list_listings(connection, company_name=company_name, status=status)


def set_listing_status(
    listing_id: int,
    status: str,
    db_path: str | Path | None = None,
) -> None:
    if status not in {"Open", "Closed"}:
        raise ValidationError("Listing status must be Open or Closed.")
    _ensure_db(db_path)
    with get_connection(db_path) as connection:
        repo.update_listing_status(connection, listing_id, status)


def list_notices(
    audience: str | None = None,
    db_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    _ensure_db(db_path)
    with get_connection(db_path) as connection:
        return repo.list_notices(connection, audience=audience)


def list_batch_statistics(db_path: str | Path | None = None) -> list[dict[str, Any]]:
    _ensure_db(db_path)
    with get_connection(db_path) as connection:
        return repo.list_batch_statistics(connection)


def list_company_drives(
    company_name: str,
    db_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    _ensure_db(db_path)
    with get_connection(db_path) as connection:
        return repo.list_companies_by_name(connection, company_name)
