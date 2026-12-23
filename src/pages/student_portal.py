"""Student portal pages."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from src.database import DatabaseError
from src.eligibility import explain_eligibility
from src.services import (
    PlacementError,
    get_student,
    get_student_application_history,
    list_companies,
    list_listings,
    list_notices,
    register_application,
)
from src.ui_components import (
    display_table,
    drive_label,
    paginate_frame,
    render_empty_state,
    render_job_card,
    render_kpi_card,
    render_notice_card,
    render_page_header,
    set_flash,
    show_flash,
)
from src.validators import ValidationError, is_eligible


def _current_student() -> dict:
    user = st.session_state["user"]
    if not user.get("student_id"):
        raise PlacementError("This student account is not linked to a student record.")
    return get_student(int(user["student_id"]))


def _placement_status(history: list[dict]) -> str:
    if any(item["status"] == "Selected" for item in history):
        return "Placed"
    if any(item["status"] == "Shortlisted" for item in history):
        return "Shortlisted"
    if history:
        return "In process"
    return "Not applied"


def render_home() -> None:
    student = _current_student()
    render_page_header(
        "Overview",
        "Your placement profile, eligible drives, and recent application updates.",
        breadcrumb="Student",
    )
    show_flash()
    history = get_student_application_history(int(student["student_id"]))
    companies = list_companies()
    eligible_count = sum(
        1 for company in companies if is_eligible(float(student["cgpa"]), float(company["min_cgpa"]))
    )
    upcoming = [company for company in companies if company["drive_date"] >= date.today().isoformat()]
    cols = st.columns(4)
    with cols[0]:
        render_kpi_card("Placement status", _placement_status(history), student["usn"])
    with cols[1]:
        render_kpi_card("CGPA", f"{float(student['cgpa']):.2f}", student["department"])
    with cols[2]:
        render_kpi_card("Eligible drives", eligible_count, f"{len(history)} applied")
    with cols[3]:
        render_kpi_card("Upcoming drives", len(upcoming), "From today onward")

    left, right = st.columns([1.35, 0.85], gap="large")
    with left:
        st.markdown("### Recent applications")
        if history:
            display_table(
                pd.DataFrame(history[:8]).rename(
                    columns={
                        "company_name": "Company",
                        "job_role": "Role",
                        "status": "Status",
                        "applied_date": "Applied on",
                    }
                )[["Company", "Role", "Status", "Applied on"]]
            )
        else:
            render_empty_state("You have not applied to any drives yet.")

        st.markdown("### Recommended drives")
        recommended = [
            company
            for company in companies
            if is_eligible(float(student["cgpa"]), float(company["min_cgpa"]))
        ][:3]
        if not recommended:
            render_empty_state("No eligible drives are available for your current CGPA.")
        for company in recommended:
            render_job_card(
                company["company_name"],
                company["job_role"],
                f"{float(company['package_lpa']):.2f} LPA · Min CGPA {float(company['min_cgpa']):.2f} · {company['drive_date']}",
                company.get("job_description") or "",
                badge="Eligible",
            )

    with right:
        st.markdown("### Notices")
        notices = list_notices(audience="student")
        if not notices:
            render_empty_state("No student notices are available.")
        for notice in notices[:5]:
            render_notice_card(notice["title"], notice["body"], notice["created_at"])


def render_profile() -> None:
    student = _current_student()
    history = get_student_application_history(int(student["student_id"]))
    render_page_header("My Profile", "Review the placement record linked to your student account.", breadcrumb="Student")
    show_flash()
    cols = st.columns(4)
    with cols[0]:
        render_kpi_card("Name", student["name"])
    with cols[1]:
        render_kpi_card("USN", student["usn"])
    with cols[2]:
        render_kpi_card("Department", student["department"])
    with cols[3]:
        render_kpi_card("CGPA", f"{float(student['cgpa']):.2f}")
    render_kpi_card("Placement status", _placement_status(history), f"{len(history)} applications")


def render_drives() -> None:
    student = _current_student()
    render_page_header(
        "Available Drives",
        "Search drives, review eligibility, and register when you meet the CGPA requirement.",
        breadcrumb="Student",
    )
    show_flash()
    companies = list_companies()
    history = get_student_application_history(int(student["student_id"]))
    applied = {int(item["company_id"]): item["status"] for item in history}
    if not companies:
        render_empty_state("No company drives are available yet.")
        return

    filter_cols = st.columns(4)
    search = filter_cols[0].text_input("Search companies")
    min_package = filter_cols[1].number_input("Minimum package (LPA)", min_value=0.0, value=0.0, step=1.0)
    eligibility_filter = filter_cols[2].selectbox("Eligibility", ["All", "Eligible", "Not eligible"])
    date_filter = filter_cols[3].date_input("Drive date from", value=date(2025, 1, 1))

    rows = []
    for company in companies:
        if search and search.lower() not in company["company_name"].lower() and search.lower() not in company["job_role"].lower():
            continue
        if float(company["package_lpa"]) < float(min_package):
            continue
        if company["drive_date"] < date_filter.isoformat():
            continue
        explanation = explain_eligibility(float(student["cgpa"]), float(company["min_cgpa"]))
        if eligibility_filter != "All" and explanation["result"] != eligibility_filter:
            continue
        status = applied.get(int(company["company_id"]), "Not applied")
        rows.append(
            {
                "Company": company["company_name"],
                "Role": company["job_role"],
                "Package (LPA)": company["package_lpa"],
                "Min CGPA": company["min_cgpa"],
                "Drive date": company["drive_date"],
                "Eligibility": explanation["result"],
                "Application": status,
                "Explanation": explanation["explanation"],
                "company_id": company["company_id"],
                "job_description": company.get("job_description") or "",
            }
        )

    if not rows:
        render_empty_state("No drives match the current filters.")
        return

    frame = pd.DataFrame(rows)
    display_table(
        paginate_frame(
            frame.drop(columns=["company_id", "Explanation", "job_description"]),
            key="student_drives_page",
        )
    )

    eligible_open = [
        row for row in rows if row["Eligibility"] == "Eligible" and row["Application"] == "Not applied"
    ]
    if not eligible_open:
        render_empty_state("No eligible unapplied drives remain for the current filters.")
        return

    options = {
        f"{row['Company']} · {row['Role']} · {row['Drive date']}": row for row in eligible_open
    }
    selected = options[st.selectbox("Apply to an eligible drive", list(options.keys()))]
    render_job_card(
        selected["Company"],
        selected["Role"],
        f"{float(selected['Package (LPA)']):.2f} LPA · Min CGPA {float(selected['Min CGPA']):.2f} · {selected['Drive date']}",
        selected.get("job_description") or "",
        badge=selected["Eligibility"],
    )
    st.info(selected["Explanation"])
    if st.button("Register for this drive", type="primary"):
        try:
            application = register_application(
                int(selected["company_id"]),
                int(student["student_id"]),
                date.today(),
            )
            set_flash(
                "success",
                f"Application submitted to {application['company_name']} with status Applied.",
            )
            st.rerun()
        except (ValidationError, PlacementError, DatabaseError) as exc:
            st.error(str(exc))


def render_applications() -> None:
    student = _current_student()
    render_page_header(
        "My Applications",
        "Follow shortlisting updates and review your application history.",
        breadcrumb="Student",
    )
    show_flash()
    history = get_student_application_history(int(student["student_id"]))
    if not history:
        render_empty_state("You have not applied to any drives yet.")
        return
    display_table(
        pd.DataFrame(history).rename(
            columns={
                "company_name": "Company",
                "job_role": "Role",
                "package_lpa": "Package (LPA)",
                "status": "Status",
                "applied_date": "Applied on",
                "drive_date": "Drive date",
            }
        )[["Company", "Role", "Package (LPA)", "Drive date", "Status", "Applied on"]]
    )


def render_listings() -> None:
    render_page_header(
        "Career Listings",
        "Open roles published by recruiting companies, including the full job description.",
        breadcrumb="Student",
    )
    show_flash()
    listings = list_listings(status="Open")
    if not listings:
        render_empty_state("No open career listings are available.")
        return
    search = st.text_input("Search listings", placeholder="Company or role")
    for listing in listings:
        haystack = f"{listing['company_name']} {listing['title']}".lower()
        if search and search.lower() not in haystack:
            continue
        render_job_card(
            listing["company_name"],
            listing["title"],
            (
                f"{float(listing['package_lpa']):.2f} LPA · Min CGPA {float(listing['min_cgpa']):.2f} · "
                f"{listing['location']} · Apply by {listing['deadline']}"
            ),
            listing["description"],
            badge=listing["status"],
        )
