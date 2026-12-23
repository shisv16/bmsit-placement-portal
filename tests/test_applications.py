"""Application registration, duplication, and status update tests."""

from __future__ import annotations

import pytest

from src.services import (
    PlacementError,
    list_applications,
    register_application,
    update_application_status,
)
from src.validators import ValidationError


def test_eligible_student_can_apply(db_path, sample_company, eligible_student) -> None:
    application = register_application(
        sample_company["company_id"],
        eligible_student["student_id"],
        "2026-12-23",
        db_path=db_path,
    )
    assert application["status"] == "Applied"
    assert application["applied_date"] == "2026-12-23"


def test_ineligible_application_is_rejected(db_path, sample_company, ineligible_student) -> None:
    with pytest.raises(PlacementError, match="not eligible"):
        register_application(
            sample_company["company_id"],
            ineligible_student["student_id"],
            db_path=db_path,
        )


def test_duplicate_application_is_rejected(db_path, sample_company, eligible_student) -> None:
    register_application(
        sample_company["company_id"],
        eligible_student["student_id"],
        db_path=db_path,
    )
    with pytest.raises(PlacementError, match="already applied"):
        register_application(
            sample_company["company_id"],
            eligible_student["student_id"],
            db_path=db_path,
        )


def test_status_update_changes_application(db_path, sample_company, eligible_student) -> None:
    application = register_application(
        sample_company["company_id"],
        eligible_student["student_id"],
        db_path=db_path,
    )
    updated = update_application_status(
        application["application_id"],
        "Selected",
        db_path=db_path,
    )
    assert updated["status"] == "Selected"
    stored = list_applications(db_path=db_path)
    assert stored[0]["status"] == "Selected"


def test_invalid_status_update_is_rejected(db_path, sample_company, eligible_student) -> None:
    application = register_application(
        sample_company["company_id"],
        eligible_student["student_id"],
        db_path=db_path,
    )
    with pytest.raises(ValidationError):
        update_application_status(application["application_id"], "Waitlisted", db_path=db_path)
