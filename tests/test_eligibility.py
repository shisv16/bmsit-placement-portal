"""Eligibility boundary and categorization tests."""

from __future__ import annotations

from src.services import create_student, evaluate_eligibility
from src.validators import is_eligible


def test_eligibility_boundary_is_inclusive() -> None:
    assert is_eligible(8.0, 8.0) is True
    assert is_eligible(8.01, 8.0) is True
    assert is_eligible(7.99, 8.0) is False


def test_evaluate_eligibility_categorizes_students(db_path, sample_company) -> None:
    create_student("1PH22CS001", "Aarav Mehta", "CSE", 8.00, db_path=db_path)
    create_student("1PH22CS005", "Kabir Nair", "CSE", 7.99, db_path=db_path)
    create_student("1PH22IT003", "Aditya Menon", "IT", 9.02, db_path=db_path)

    evaluation = evaluate_eligibility(sample_company["company_id"], db_path=db_path)
    eligible_usns = {student["usn"] for student in evaluation["eligible"]}
    ineligible_usns = {student["usn"] for student in evaluation["ineligible"]}

    assert evaluation["min_cgpa"] == 8.0
    assert evaluation["eligible_count"] == 2
    assert evaluation["ineligible_count"] == 1
    assert eligible_usns == {"1PH22CS001", "1PH22IT003"}
    assert ineligible_usns == {"1PH22CS005"}


def test_department_filter_limits_eligibility_results(db_path, sample_company) -> None:
    create_student("1PH22CS001", "Aarav Mehta", "CSE", 8.72, db_path=db_path)
    create_student("1PH22IT003", "Aditya Menon", "IT", 9.02, db_path=db_path)
    evaluation = evaluate_eligibility(
        sample_company["company_id"],
        department="IT",
        db_path=db_path,
    )
    assert evaluation["eligible_count"] == 1
    assert evaluation["eligible"][0]["department"] == "IT"
