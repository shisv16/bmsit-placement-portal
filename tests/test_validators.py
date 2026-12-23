"""Validation tests for students, companies, and statuses."""

from __future__ import annotations

import pytest

from src.services import PlacementError, create_student
from src.validators import ValidationError, validate_cgpa, validate_status, validate_student_payload


def test_invalid_cgpa_is_rejected() -> None:
    with pytest.raises(ValidationError, match="between 0 and 10"):
        validate_cgpa(10.5)
    with pytest.raises(ValidationError, match="between 0 and 10"):
        validate_cgpa(-0.1)


def test_boundary_cgpa_values_are_accepted() -> None:
    assert validate_cgpa(0) == 0
    assert validate_cgpa(10) == 10


def test_duplicate_usn_is_rejected(db_path) -> None:
    create_student("1PH22CS001", "Aarav Mehta", "CSE", 8.72, db_path=db_path)
    with pytest.raises(PlacementError, match="already exists"):
        create_student("1PH22CS001", "Diya Sharma", "CSE", 9.14, db_path=db_path)


def test_invalid_status_is_rejected() -> None:
    with pytest.raises(ValidationError, match="Status must be one of"):
        validate_status("Offer Pending")


def test_student_payload_normalizes_usn() -> None:
    payload = validate_student_payload("1ph22cs001", "Aarav Mehta", "CSE", 8.7)
    assert payload["usn"] == "1PH22CS001"
