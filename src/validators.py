"""Input validation for companies, students, and applications."""

from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

DEPARTMENTS: tuple[str, ...] = (
    "AIML",
    "CSE",
    "ISE",
    "IT",
    "ECE",
    "EEE",
    "ETE",
    "Civil",
    "Mechanical",
    "MBA",
    "MCA",
)
APPLICATION_STATUSES: tuple[str, ...] = (
    "Applied",
    "Shortlisted",
    "Selected",
    "Rejected",
)

USN_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9\-]{2,19}$")
NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'\-]{1,79}$")
DATE_FORMAT = "%Y-%m-%d"


class ValidationError(ValueError):
    """Raised when user-supplied data fails validation."""


def _require_text(value: Any, field_name: str, *, min_length: int = 1, max_length: int = 120) -> str:
    if value is None:
        raise ValidationError(f"{field_name} is required.")
    text = str(value).strip()
    if not text:
        raise ValidationError(f"{field_name} is required.")
    if len(text) < min_length:
        raise ValidationError(f"{field_name} must be at least {min_length} characters.")
    if len(text) > max_length:
        raise ValidationError(f"{field_name} must be at most {max_length} characters.")
    return text


def parse_date(value: Any, field_name: str = "Date") -> date:
    """Parse a date from a date object or ISO-8601 string."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = _require_text(value, field_name, min_length=8, max_length=32)
    try:
        return datetime.strptime(text, DATE_FORMAT).date()
    except ValueError as exc:
        raise ValidationError(f"{field_name} must use the YYYY-MM-DD format.") from exc


def format_date(value: date | datetime | str) -> str:
    """Return a date as an ISO-8601 string."""
    return parse_date(value).isoformat()


def validate_cgpa(value: Any, field_name: str = "CGPA") -> float:
    """Validate a CGPA value in the inclusive range 0 to 10."""
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ValidationError(f"{field_name} is required.")
    try:
        cgpa = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a number between 0 and 10.") from exc
    if cgpa < 0 or cgpa > 10:
        raise ValidationError(f"{field_name} must be between 0 and 10.")
    return round(cgpa, 2)


def validate_package(value: Any) -> float:
    """Validate a package value in LPA."""
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ValidationError("Package in LPA is required.")
    try:
        package = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Package in LPA must be a positive number.") from exc
    if package <= 0:
        raise ValidationError("Package in LPA must be greater than 0.")
    if package > 500:
        raise ValidationError("Package in LPA must be 500 or less.")
    return round(package, 2)


def validate_usn(value: Any) -> str:
    """Validate and normalize a university seat number."""
    usn = _require_text(value, "USN", min_length=3, max_length=20).upper()
    if not USN_PATTERN.match(usn):
        raise ValidationError(
            "USN must be 3 to 20 characters and contain only letters, numbers, or hyphens."
        )
    return usn


def validate_person_name(value: Any, field_name: str = "Student name") -> str:
    """Validate a person name."""
    name = _require_text(value, field_name, min_length=2, max_length=80)
    if not NAME_PATTERN.match(name):
        raise ValidationError(
            f"{field_name} may contain letters, spaces, apostrophes, periods, or hyphens."
        )
    return " ".join(name.split())


def validate_department(value: Any) -> str:
    """Validate a department against the supported list."""
    department = _require_text(value, "Department", min_length=2, max_length=40)
    if department not in DEPARTMENTS:
        allowed = ", ".join(DEPARTMENTS)
        raise ValidationError(f"Department must be one of: {allowed}.")
    return department


def validate_status(value: Any) -> str:
    """Validate an application status."""
    status = _require_text(value, "Status", min_length=3, max_length=20)
    if status not in APPLICATION_STATUSES:
        allowed = ", ".join(APPLICATION_STATUSES)
        raise ValidationError(f"Status must be one of: {allowed}.")
    return status


def validate_company_payload(
    company_name: Any,
    job_role: Any,
    package_lpa: Any,
    min_cgpa: Any,
    drive_date: Any,
) -> dict[str, Any]:
    """Validate company drive fields and return a normalized payload."""
    return {
        "company_name": _require_text(company_name, "Company name", min_length=2, max_length=120),
        "job_role": _require_text(job_role, "Job role", min_length=2, max_length=120),
        "package_lpa": validate_package(package_lpa),
        "min_cgpa": validate_cgpa(min_cgpa, "Minimum CGPA"),
        "drive_date": format_date(parse_date(drive_date, "Drive date")),
    }


def validate_student_payload(
    usn: Any,
    name: Any,
    department: Any,
    cgpa: Any,
) -> dict[str, Any]:
    """Validate student fields and return a normalized payload."""
    return {
        "usn": validate_usn(usn),
        "name": validate_person_name(name),
        "department": validate_department(department),
        "cgpa": validate_cgpa(cgpa),
    }


def is_eligible(student_cgpa: float, min_cgpa: float) -> bool:
    """Return True when a student meets the drive CGPA requirement."""
    return float(student_cgpa) >= float(min_cgpa)
