"""Drive application registration and status management."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from src.database import DatabaseError
from src.services import (
    PlacementError,
    list_applications,
    list_companies,
    list_eligible_unapplied_students,
    register_application,
    update_application_status,
)
from src.validators import DEPARTMENTS
from src.ui_components import (
    display_table,
    drive_label,
    render_empty_state,
    render_page_header,
    set_flash,
    show_flash,
)
from src.validators import APPLICATION_STATUSES, ValidationError


def _application_frame(records: list[dict]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame()
    frame = pd.DataFrame(records)
    return frame.rename(
        columns={
            "application_id": "ID",
            "student_name": "Student",
            "usn": "USN",
            "department": "Department",
            "company_name": "Company",
            "job_role": "Role",
            "status": "Status",
            "applied_date": "Applied on",
            "cgpa": "CGPA",
        }
    )[["ID", "Student", "USN", "Department", "CGPA", "Company", "Role", "Status", "Applied on"]]


def render() -> None:
    render_page_header(
        "Applications",
        "Register eligible students, prevent duplicate applications, and update shortlisting outcomes.",
        breadcrumb="College",
    )
    show_flash()

    companies = list_companies()
    if not companies:
        render_empty_state("Add a company drive before registering applications.")
        return

    register_tab, manage_tab = st.tabs(
        ["Register application", "Review applications"],
        key="application_tabs",
        on_change="rerun",
    )

    with register_tab:
        options = {drive_label(company): company for company in companies}
        selected_label = st.selectbox("Select drive", list(options.keys()), key="apply_drive")
        selected_drive = options[selected_label]
        eligible_students = list_eligible_unapplied_students(int(selected_drive["company_id"]))

        st.caption(
            f"Minimum CGPA for this drive: {float(selected_drive['min_cgpa']):.2f}. "
            "Only eligible students without an existing application are listed."
        )

        if not eligible_students:
            render_empty_state(
                "No eligible students remain for this drive. Check CGPA requirements or existing applications."
            )
        else:
            student_options = {
                f"{student['name']} · {student['usn']} · CGPA {float(student['cgpa']):.2f}": student
                for student in eligible_students
            }
            with st.form("register_application_form"):
                student_label = st.selectbox("Select eligible student", list(student_options.keys()))
                applied_date = st.date_input("Application date", value=date.today())
                submitted = st.form_submit_button("Register application", type="primary")
            if submitted:
                student = student_options[student_label]
                try:
                    application = register_application(
                        int(selected_drive["company_id"]),
                        int(student["student_id"]),
                        applied_date,
                    )
                    set_flash(
                        "success",
                        f"{application['student_name']} was registered for "
                        f"{application['company_name']} with status Applied.",
                    )
                    st.rerun()
                except (ValidationError, PlacementError, DatabaseError) as exc:
                    st.error(str(exc))

    with manage_tab:
        search = st.text_input("Search applications", placeholder="Student, USN, company, role, or status")
        filter_cols = st.columns(3)
        status_filter = filter_cols[0].selectbox("Filter by status", ["All statuses", *APPLICATION_STATUSES])
        department_filter = filter_cols[1].selectbox("Filter by department", ["All departments", *DEPARTMENTS])
        company_names = ["All companies", *sorted({item["company_name"] for item in companies})]
        company_filter = filter_cols[2].selectbox("Filter by company", company_names)
        records = list_applications(
            search=search or None,
            status=None if status_filter == "All statuses" else status_filter,
            department=None if department_filter == "All departments" else department_filter,
        )
        if company_filter != "All companies":
            records = [item for item in records if item["company_name"] == company_filter]
        if not records:
            render_empty_state("No applications match the current search or status filter.")
            return

        display_table(_application_frame(records))

        options = {
            (
                f"{item['student_name']} · {item['company_name']} · "
                f"{item['job_role']} · {item['status']}"
            ): item
            for item in records
        }
        selected_label = st.selectbox("Select an application to update", list(options.keys()))
        selected = options[selected_label]
        st.write(
            f"Current status for **{selected['student_name']}** at "
            f"**{selected['company_name']}**: {selected['status']}"
        )
        st.caption(
            f"USN {selected['usn']} · {selected['department']} · CGPA {float(selected['cgpa']):.2f} · "
            f"Applied on {selected['applied_date']}"
        )

        with st.form("update_status_form"):
            new_status = st.selectbox(
                "New status",
                APPLICATION_STATUSES,
                index=APPLICATION_STATUSES.index(selected["status"]),
            )
            submitted = st.form_submit_button("Update status", type="primary")
        if submitted:
            try:
                updated = update_application_status(int(selected["application_id"]), new_status)
                set_flash(
                    "success",
                    f"Application status for {updated['student_name']} is now {updated['status']}.",
                )
                st.rerun()
            except (ValidationError, PlacementError, DatabaseError) as exc:
                st.error(str(exc))
