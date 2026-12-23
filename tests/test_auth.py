"""Authentication tests for the three placement portals."""

from __future__ import annotations

import pytest

from scripts.seed_demo import seed_demo_data
from src.auth import authenticate, create_user
from src.validators import ValidationError


def test_college_student_and_company_login(db_path) -> None:
    seed_demo_data(db_path)
    college = authenticate("coordinator", "Bmsit@2026", "college", db_path=db_path)
    student = authenticate("1BY22CS001", "Student@2026", "student", db_path=db_path)
    company = authenticate("google", "Company@2026", "company", db_path=db_path)
    assert college["role"] == "college"
    assert student["role"] == "student"
    assert company["company_name"] == "Google"


def test_wrong_portal_is_rejected(db_path) -> None:
    seed_demo_data(db_path)
    with pytest.raises(ValidationError, match="not registered"):
        authenticate("coordinator", "Bmsit@2026", "student", db_path=db_path)


def test_invalid_password_is_rejected(db_path) -> None:
    create_user("coordinator", "Bmsit@2026", "college", "Placement Coordinator", db_path=db_path)
    with pytest.raises(ValidationError, match="Invalid username or password"):
        authenticate("coordinator", "wrong-password", "college", db_path=db_path)
