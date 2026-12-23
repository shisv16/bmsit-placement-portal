"""Analytics, reporting, CSV export, and seed repeatability tests."""

from __future__ import annotations

from pathlib import Path

from scripts.seed_demo import seed_demo_data
from src.analytics import (
    dataframe_to_csv,
    get_dashboard_metrics,
    get_department_statistics,
    get_drive_statistics,
    get_filtered_applications,
    get_report_totals,
)
from src.services import create_company, create_student, register_application, update_application_status


def test_analytics_calculations_use_live_records(db_path: Path) -> None:
    company = create_company(
        "Helios Cloud",
        "Cloud Engineer",
        12.0,
        7.0,
        "2026-10-06",
        db_path=db_path,
    )
    first = create_student("1PH22CS001", "Aarav Mehta", "CSE", 8.72, db_path=db_path)
    second = create_student("1PH22IT003", "Aditya Menon", "IT", 9.02, db_path=db_path)
    create_student("1PH22ME003", "Mohit Saxena", "Mechanical", 6.58, db_path=db_path)

    first_application = register_application(
        company["company_id"], first["student_id"], "2026-10-01", db_path=db_path
    )
    second_application = register_application(
        company["company_id"], second["student_id"], "2026-10-01", db_path=db_path
    )
    update_application_status(first_application["application_id"], "Selected", db_path=db_path)
    update_application_status(second_application["application_id"], "Rejected", db_path=db_path)

    metrics = get_dashboard_metrics(db_path=db_path)
    totals = get_report_totals(db_path=db_path)
    drive_stats = get_drive_statistics(db_path=db_path)
    department_stats = get_department_statistics(db_path=db_path)

    assert metrics["total_companies"] == 1
    assert metrics["total_students"] == 3
    assert metrics["total_applications"] == 2
    assert metrics["total_selected_students"] == 1
    assert metrics["selected_applications"] == 1
    assert metrics["selection_rate"] == 50.0
    assert totals["highest_package"] == 12.0
    assert totals["average_package"] == 12.0
    assert totals["total_selected_students"] == 1
    assert int(drive_stats.iloc[0]["selected_applications"]) == 1
    cse_row = department_stats[department_stats["department"] == "CSE"].iloc[0]
    assert int(cse_row["selected_students"]) == 1


def test_csv_export_contains_filtered_application_rows(db_path: Path) -> None:
    company = create_company(
        "Lumen Financial",
        "Graduate Trainee",
        7.4,
        6.5,
        "2026-11-11",
        db_path=db_path,
    )
    student = create_student("1PH22IT002", "Saanvi Joshi", "IT", 7.64, db_path=db_path)
    register_application(company["company_id"], student["student_id"], "2026-11-03", db_path=db_path)

    frame = get_filtered_applications(department="IT", db_path=db_path)
    csv_text = dataframe_to_csv(frame)
    assert "Saanvi Joshi" in csv_text
    assert "Lumen Financial" in csv_text
    assert "Applied" in csv_text


def test_demo_seed_is_repeatable(db_path: Path) -> None:
    first = seed_demo_data(db_path)
    second = seed_demo_data(db_path)
    metrics = get_dashboard_metrics(db_path=db_path)

    assert first["companies"] == 70
    assert first["students"] == 231
    assert first["applications"] > 0
    assert second["companies"] == 0
    assert second["students"] == 0
    assert second["applications"] == 0
    assert metrics["total_companies"] == 70
    assert metrics["total_students"] == 231
    assert metrics["total_applications"] == first["applications"]
