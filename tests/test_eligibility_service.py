"""Eligibility explanation and dashboard metric tests."""

from __future__ import annotations

from src.analytics import get_placement_rate
from src.eligibility import explain_eligibility
from src.services import create_company, create_student, register_application, update_application_status


def test_eligibility_explanation_covers_boundary() -> None:
    eligible = explain_eligibility(8.0, 8.0)
    ineligible = explain_eligibility(7.99, 8.0)
    assert eligible["eligible"] is True
    assert "meets the minimum" in eligible["explanation"]
    assert ineligible["eligible"] is False
    assert "below the minimum" in ineligible["explanation"]


def test_placement_rate_uses_unique_students(db_path) -> None:
    company = create_company("Helios Cloud", "Cloud Engineer", 12.0, 7.0, "2026-10-06", db_path=db_path)
    first = create_student("1BY22CS001", "Aarav Mehta", "CSE", 8.72, db_path=db_path)
    second = create_student("1BY22CS002", "Diya Sharma", "CSE", 9.14, db_path=db_path)
    application = register_application(company["company_id"], first["student_id"], db_path=db_path)
    update_application_status(application["application_id"], "Selected", db_path=db_path)
    assert get_placement_rate(db_path=db_path) == 50.0
    assert second["student_id"] != first["student_id"]
