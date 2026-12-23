"""Student management page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.database import DatabaseError
from src.analytics import dataframe_to_csv
from src.services import (
    PlacementError,
    create_student,
    delete_student,
    get_student_application_history,
    list_applications,
    list_students,
    update_student,
)
from src.ui_components import display_table, render_empty_state, render_page_header, set_flash, show_flash
from src.validators import DEPARTMENTS, ValidationError


def _student_frame(records: list[dict]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame()
    frame = pd.DataFrame(records)
    return frame.rename(
        columns={
            "student_id": "ID",
            "usn": "USN",
            "name": "Name",
            "department": "Department",
            "cgpa": "CGPA",
        }
    )[["ID", "USN", "Name", "Department", "CGPA"]]


def render() -> None:
    render_page_header(
        "Students",
        "Maintain student records, review application history, and keep USN values unique.",
        breadcrumb="College",
    )
    show_flash()

    add_tab, manage_tab = st.tabs(
        ["Add student", "View and manage students"],
        key="student_tabs",
        on_change="rerun",
    )

    with add_tab:
        with st.form("add_student_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            usn = col1.text_input("USN")
            name = col2.text_input("Student name")
            department = col1.selectbox("Department", DEPARTMENTS)
            cgpa = col2.number_input("CGPA", min_value=0.0, max_value=10.0, step=0.01)
            submitted = st.form_submit_button("Save student", type="primary")
        if submitted:
            try:
                student = create_student(usn, name, department, cgpa)
                set_flash("success", f"{student['name']} ({student['usn']}) was added.")
                st.rerun()
            except (ValidationError, PlacementError, DatabaseError) as exc:
                st.error(str(exc))

    with manage_tab:
        search_col, dept_col, cgpa_col = st.columns([2, 1, 1])
        search = search_col.text_input("Search by name or USN")
        department = dept_col.selectbox("Filter by department", ["All departments", *DEPARTMENTS])
        min_cgpa = cgpa_col.number_input("Minimum CGPA", min_value=0.0, max_value=10.0, value=0.0, step=0.1)
        records = list_students(
            search=search or None,
            department=None if department == "All departments" else department,
        )
        records = [item for item in records if float(item["cgpa"]) >= float(min_cgpa)]
        selected_ids = {
            int(item["student_id"])
            for item in list_applications(status="Selected")
        }
        for item in records:
            item["placement_status"] = "Placed" if int(item["student_id"]) in selected_ids else "Not placed"
        if not records:
            render_empty_state("No students match the current search, department, or CGPA filter.")
            return

        student_table = _student_frame(records)
        student_table["Placement"] = [item["placement_status"] for item in records]
        display_table(student_table)
        st.download_button(
            "Export filtered students",
            data=dataframe_to_csv(student_table),
            file_name="students.csv",
            mime="text/csv",
        )

        options = {f"{item['name']} · {item['usn']}": item for item in records}
        selected_label = st.selectbox("Select a student to review or edit", list(options.keys()))
        selected = options[selected_label]

        metric_cols = st.columns(3)
        metric_cols[0].metric("Department", selected["department"])
        metric_cols[1].metric("CGPA", f"{float(selected['cgpa']):.2f}")
        metric_cols[2].metric("USN", selected["usn"])

        history = get_student_application_history(int(selected["student_id"]))
        st.markdown("#### Application history")
        if not history:
            render_empty_state("This student has not applied to any drives yet.")
        else:
            history_frame = pd.DataFrame(history).rename(
                columns={
                    "company_name": "Company",
                    "job_role": "Role",
                    "drive_date": "Drive date",
                    "status": "Status",
                    "applied_date": "Applied on",
                    "package_lpa": "Package (LPA)",
                }
            )[["Company", "Role", "Drive date", "Package (LPA)", "Status", "Applied on"]]
            display_table(history_frame)

        with st.form("edit_student_form"):
            st.markdown("#### Edit student details")
            edit_col1, edit_col2 = st.columns(2)
            edit_usn = edit_col1.text_input("USN", value=selected["usn"])
            edit_name = edit_col2.text_input("Student name", value=selected["name"])
            edit_department = edit_col1.selectbox(
                "Department",
                DEPARTMENTS,
                index=DEPARTMENTS.index(selected["department"])
                if selected["department"] in DEPARTMENTS
                else 0,
            )
            edit_cgpa = edit_col2.number_input(
                "CGPA",
                min_value=0.0,
                max_value=10.0,
                step=0.01,
                value=float(selected["cgpa"]),
            )
            save_edit = st.form_submit_button("Update student", type="primary")
        if save_edit:
            try:
                updated = update_student(
                    int(selected["student_id"]),
                    edit_usn,
                    edit_name,
                    edit_department,
                    edit_cgpa,
                )
                set_flash("success", f"{updated['name']} was updated.")
                st.rerun()
            except (ValidationError, PlacementError, DatabaseError) as exc:
                st.error(str(exc))

        st.markdown("#### Delete student")
        st.caption("Deletion is blocked when the student already has applications.")
        confirm = st.checkbox("I confirm that I want to delete this student record.")
        if st.button("Delete selected student", type="secondary"):
            if not confirm:
                st.warning("Confirm the deletion before removing the student.")
            else:
                try:
                    delete_student(int(selected["student_id"]))
                    set_flash("success", f"{selected['name']} was deleted.")
                    st.rerun()
                except (PlacementError, DatabaseError) as exc:
                    st.error(str(exc))
