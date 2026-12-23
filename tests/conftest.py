"""Shared pytest fixtures using isolated temporary databases."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.database import initialize_database
from src.services import create_company, create_student


@pytest.fixture()
def db_path(tmp_path: Path) -> Path:
    path = tmp_path / "test_placement_drives.db"
    initialize_database(path)
    return path


@pytest.fixture()
def sample_company(db_path: Path) -> dict:
    return create_company(
        "Vertex Systems",
        "Software Engineer",
        14.0,
        8.0,
        "2027-01-14",
        db_path=db_path,
    )


@pytest.fixture()
def eligible_student(db_path: Path) -> dict:
    return create_student("1PH22CS001", "Aarav Mehta", "CSE", 8.72, db_path=db_path)


@pytest.fixture()
def ineligible_student(db_path: Path) -> dict:
    return create_student("1PH22CS005", "Kabir Nair", "CSE", 6.92, db_path=db_path)
