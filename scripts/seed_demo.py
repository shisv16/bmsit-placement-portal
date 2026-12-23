"""Seed repeatable BMSIT&M demonstration data.

The script inserts missing demo records only. Existing user data is never
overwritten or deleted.
"""

from __future__ import annotations

import re
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.bmsit_companies import BATCH_STATISTICS, BMSIT_COMPANIES, UPCOMING_DRIVES
from src.auth import create_user, get_user_by_username
from src.database import get_connection, initialize_database
from src.repositories import (
    find_company_drive,
    find_listing,
    find_notice,
    get_application_for_drive,
    get_student_by_usn,
    insert_application,
    insert_company,
    insert_listing,
    insert_notice,
    insert_student,
    upsert_batch_statistics,
)
from src.job_descriptions import build_job_description
from src.validators import is_eligible

FIRST_NAMES = [
    "Aarav", "Diya", "Rohan", "Ananya", "Kabir", "Meera", "Vihaan", "Ishita",
    "Arjun", "Saanvi", "Aditya", "Kavya", "Neel", "Riya", "Harsh", "Pooja",
    "Rahul", "Nisha", "Siddharth", "Tanvi", "Yash", "Aisha", "Manav", "Sneha",
    "Karthik", "Lavanya", "Pranav", "Myra", "Devansh", "Ira", "Nikhil", "Shruti",
    "Varun", "Anika", "Mohit", "Ritika", "Sameer", "Aditi", "Kunal", "Fatima",
    "Ishaan", "Navya", "Reyansh", "Aadhya", "Krish", "Pari", "Shaurya", "Anvi",
]
LAST_NAMES = [
    "Sharma", "Rao", "Iyer", "Nair", "Kulkarni", "Kapoor", "Banerjee", "Desai",
    "Joshi", "Menon", "Reddy", "Bhat", "Sen", "Krishnan", "Pillai", "Agarwal",
    "Jain", "Shah", "Malhotra", "Khan", "Gupta", "Patil", "Raman", "Das",
]

DEPARTMENT_PLAN = (
    ("CSE", "CS", 137),
    ("ISE", "IS", 24),
    ("AIML", "AI", 20),
    ("ECE", "EC", 16),
    ("EEE", "EE", 10),
    ("ETE", "ET", 8),
    ("Mechanical", "ME", 10),
    ("Civil", "CV", 6),
)

NOTICES = [
    {
        "title": "BT-CSE placement season briefing",
        "body": "Registered students must keep resumes, CGPA records, and no-backlog declarations ready before each drive.",
        "audience": "student",
        "created_at": "2026-07-15",
    },
    {
        "title": "Company document checklist",
        "body": "Recruiters should share the job description, CTC breakup, eligibility criteria, and interview schedule with the Training and Placement Cell.",
        "audience": "company",
        "created_at": "2026-07-18",
    },
    {
        "title": "Faculty coordinator review window",
        "body": "Department coordinators should verify student eligibility lists 48 hours before each campus drive.",
        "audience": "college",
        "created_at": "2026-07-20",
    },
]


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.lower()) or "company"


def _role_for_ctc(ctc: float) -> str:
    if ctc >= 100:
        return "Software Engineer"
    if ctc >= 50:
        return "Software Engineer"
    if ctc >= 25:
        return "Associate Software Engineer"
    return "Graduate Engineer Trainee"


def _min_cgpa_for_ctc(ctc: float) -> float:
    if ctc >= 100:
        return 8.5
    if ctc >= 50:
        return 8.0
    if ctc >= 30:
        return 7.0
    return 6.5


def _drive_date_for_index(index: int) -> str:
    start = date(2025, 8, 4)
    return (start + timedelta(days=index * 4)).isoformat()


def _student_records() -> list[dict]:
    records: list[dict] = []
    serial = 1
    for department, code, count in DEPARTMENT_PLAN:
        for index in range(count):
            first = FIRST_NAMES[(serial + index) % len(FIRST_NAMES)]
            last = LAST_NAMES[(serial * 3 + index) % len(LAST_NAMES)]
            cgpa = round(6.15 + ((serial * 17 + index * 13) % 360) / 100, 2)
            cgpa = min(cgpa, 9.72)
            if department == "CSE" and index == 0:
                cgpa = 8.92
            records.append(
                {
                    "usn": f"1BY22{code}{index + 1:03d}",
                    "name": f"{first} {last}",
                    "department": department,
                    "cgpa": cgpa,
                }
            )
            serial += 1
    return records


def seed_demo_data(db_path: str | Path | None = None) -> dict[str, int]:
    """Insert missing BMSIT&M demo companies, students, applications, and users."""
    initialize_database(db_path)
    created = {
        "companies": 0,
        "students": 0,
        "applications": 0,
        "users": 0,
        "listings": 0,
        "notices": 0,
    }

    with get_connection(db_path) as connection:
        company_rows: list[dict] = []
        for index, company in enumerate(BMSIT_COMPANIES):
            payload = {
                "company_name": company["company_name"],
                "job_role": _role_for_ctc(float(company["ctc"])),
                "package_lpa": float(company["ctc"]),
                "min_cgpa": _min_cgpa_for_ctc(float(company["ctc"])),
                "drive_date": _drive_date_for_index(index),
                "first_year_ctc": company["first_year_ctc"],
                "base_lpa": company["base"],
                "hired_count": int(company["hired"]),
                "notes": company["notes"],
                "sector": "Campus Recruitment",
                "website": "",
            }
            payload["job_description"] = build_job_description(
                payload["company_name"],
                payload["job_role"],
                payload["package_lpa"],
                payload["min_cgpa"],
            )
            existing = find_company_drive(
                connection,
                payload["company_name"],
                payload["job_role"],
                payload["drive_date"],
            )
            if existing is None:
                company_id = insert_company(connection, payload)
                created["companies"] += 1
                payload["company_id"] = company_id
            else:
                payload["company_id"] = int(existing["company_id"])
                payload["min_cgpa"] = float(existing["min_cgpa"])
            company_rows.append(payload)

        for upcoming in UPCOMING_DRIVES:
            payload = {
                "company_name": upcoming["company_name"],
                "job_role": upcoming["job_role"],
                "package_lpa": float(upcoming["ctc"]),
                "min_cgpa": float(upcoming["min_cgpa"]),
                "drive_date": upcoming["drive_date"],
                "first_year_ctc": upcoming["first_year_ctc"],
                "base_lpa": upcoming["base"],
                "hired_count": 0,
                "notes": upcoming["notes"],
                "sector": "Campus Recruitment",
                "website": "",
            }
            payload["job_description"] = build_job_description(
                payload["company_name"],
                payload["job_role"],
                payload["package_lpa"],
                payload["min_cgpa"],
            )
            existing = find_company_drive(
                connection,
                payload["company_name"],
                payload["job_role"],
                payload["drive_date"],
            )
            if existing is None:
                insert_company(connection, payload)
                created["companies"] += 1

        students: list[dict] = []
        for student in _student_records():
            existing = get_student_by_usn(connection, student["usn"])
            if existing is None:
                student_id = insert_student(connection, student)
                created["students"] += 1
                student = {**student, "student_id": student_id}
            else:
                student = {
                    **student,
                    "student_id": int(existing["student_id"]),
                    "cgpa": float(existing["cgpa"]),
                    "department": existing["department"],
                }
            students.append(student)

        cse_students = sorted(
            [student for student in students if student["department"] == "CSE"],
            key=lambda item: float(item["cgpa"]),
            reverse=True,
        )
        placed_ids: set[int] = set()
        for company in company_rows:
            hired_needed = int(company["hired_count"])
            selected = 0
            for student in cse_students:
                if selected >= hired_needed:
                    break
                if int(student["student_id"]) in placed_ids:
                    continue
                if not is_eligible(float(student["cgpa"]), float(company["min_cgpa"])):
                    continue
                existing_application = get_application_for_drive(
                    connection,
                    int(company["company_id"]),
                    int(student["student_id"]),
                )
                if existing_application is None:
                    insert_application(
                        connection,
                        int(company["company_id"]),
                        int(student["student_id"]),
                        "Selected",
                        company["drive_date"],
                    )
                    created["applications"] += 1
                placed_ids.add(int(student["student_id"]))
                selected += 1

        remaining = [
            student
            for student in cse_students
            if int(student["student_id"]) not in placed_ids
        ]
        pipeline_companies = company_rows[-8:]
        statuses = ("Applied", "Shortlisted", "Rejected")
        for index, student in enumerate(remaining[:18]):
            company = pipeline_companies[index % len(pipeline_companies)]
            if not is_eligible(float(student["cgpa"]), float(company["min_cgpa"])):
                continue
            existing_application = get_application_for_drive(
                connection,
                int(company["company_id"]),
                int(student["student_id"]),
            )
            if existing_application is None:
                insert_application(
                    connection,
                    int(company["company_id"]),
                    int(student["student_id"]),
                    statuses[index % len(statuses)],
                    company["drive_date"],
                )
                created["applications"] += 1

        for stats in BATCH_STATISTICS:
            upsert_batch_statistics(connection, stats)

        for notice in NOTICES:
            if find_notice(connection, notice["title"]) is None:
                insert_notice(connection, notice)
                created["notices"] += 1

        listing_deadline = "2027-03-31"
        for company in company_rows[:12]:
            title = f"2027 {company['job_role']}"
            if find_listing(connection, company["company_name"], title, listing_deadline) is None:
                insert_listing(
                    connection,
                    {
                        "company_name": company["company_name"],
                        "title": title,
                        "description": build_job_description(
                            company["company_name"],
                            company["job_role"],
                            company["package_lpa"],
                            company["min_cgpa"],
                        ),
                        "package_lpa": company["package_lpa"],
                        "min_cgpa": company["min_cgpa"],
                        "location": "Bengaluru / Hybrid",
                        "deadline": listing_deadline,
                        "status": "Open",
                        "created_by": None,
                        "created_at": "2026-12-01",
                    },
                )
                created["listings"] += 1

    college_users = (
        ("coordinator", "Bmsit@2026", "Placement Coordinator", "placement@bmsit.in"),
        ("tpo", "Bmsit@2026", "Training and Placement Officer", "placement@bmsit.in"),
        ("faculty.cse", "Bmsit@2026", "CSE Faculty Coordinator", "cse.placement@bmsit.in"),
    )
    for username, password, display_name, email in college_users:
        if get_user_by_username(username, db_path=db_path) is None:
            create_user(
                username,
                password,
                "college",
                display_name,
                email=email,
                db_path=db_path,
            )
            created["users"] += 1

    with get_connection(db_path) as connection:
        student_rows = connection.execute("SELECT student_id, usn, name FROM students").fetchall()
        company_names = [
            row["company_name"]
            for row in connection.execute(
                "SELECT DISTINCT company_name FROM companies ORDER BY company_name"
            ).fetchall()
        ]

    for student in student_rows:
        if get_user_by_username(student["usn"], db_path=db_path) is None:
            create_user(
                student["usn"],
                "Student@2026",
                "student",
                student["name"],
                student_id=int(student["student_id"]),
                db_path=db_path,
            )
            created["users"] += 1

    used_slugs: set[str] = set()
    for company_name in company_names:
        username = _slug(company_name)
        suffix = 2
        base = username
        while username in used_slugs:
            username = f"{base}{suffix}"
            suffix += 1
        used_slugs.add(username)
        if get_user_by_username(username, db_path=db_path) is None:
            create_user(
                username,
                "Company@2026",
                "company",
                company_name,
                company_name=company_name,
                db_path=db_path,
            )
            created["users"] += 1

    return created


def main() -> None:
    created = seed_demo_data()
    print("BMSIT&M demo data seed complete.")
    for key, value in created.items():
        print(f"{key.title()} added: {value}")
    print("Existing records were left unchanged.")
    print("Demo logins: coordinator / Bmsit@2026 | 1BY22CS001 / Student@2026 | google / Company@2026")


if __name__ == "__main__":
    main()
