"""Recruitment drive listing and applicant review."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from src.services import list_applications, list_companies
from src.ui_components import (
    display_table,
    paginate_frame,
    render_empty_state,
    render_job_card,
    render_page_header,
    show_flash,
)


def render() -> None:
    render_page_header(
        "Drives",
        "Review recruitment drives, applicant counts, package, and minimum CGPA.",
        breadcrumb="College",
    )
    show_flash()

    filter_cols = st.columns(3)
    search = filter_cols[0].text_input("Search company or role")
    use_date = filter_cols[1].checkbox("Filter by drive date")
    drive_date = filter_cols[2].date_input("Drive date", value=date.today(), disabled=not use_date)

    records = list_companies(search=search or None, drive_date=drive_date if use_date else None)
    if not records:
        render_empty_state("No drives match the current filters.")
        return

    frame = pd.DataFrame(records).rename(
        columns={
            "company_name": "Company",
            "job_role": "Role",
            "package_lpa": "Package (LPA)",
            "min_cgpa": "Min CGPA",
            "drive_date": "Drive date",
            "applicant_count": "Applicants",
        }
    )[["Company", "Role", "Package (LPA)", "Min CGPA", "Drive date", "Applicants"]]
    display_table(paginate_frame(frame, key="drives_page"))

    options = {
        f"{item['company_name']} · {item['job_role']} · {item['drive_date']}": item
        for item in records
    }
    selected = options[st.selectbox("View drive details and applicants", list(options.keys()))]
    render_job_card(
        selected["company_name"],
        selected["job_role"],
        (
            f"{float(selected['package_lpa']):.2f} LPA · Min CGPA {float(selected['min_cgpa']):.2f} · "
            f"{selected['drive_date']} · {int(selected['applicant_count'])} applicants"
        ),
        selected.get("job_description") or "",
    )
    applicants = list_applications(company_id=int(selected["company_id"]))
    st.markdown("### Drive applicants")
    if not applicants:
        render_empty_state("No applications have been submitted for this drive.")
        return
    display_table(
        pd.DataFrame(applicants).rename(
            columns={
                "student_name": "Student",
                "usn": "USN",
                "department": "Department",
                "cgpa": "CGPA",
                "status": "Status",
                "applied_date": "Applied on",
            }
        )[["Student", "USN", "Department", "CGPA", "Status", "Applied on"]]
    )
