"""Company and drive management page."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from src.database import DatabaseError
from src.services import (
    PlacementError,
    create_company,
    delete_company,
    list_companies,
    update_company,
)
from src.ui_components import display_table, render_empty_state, render_page_header, set_flash, show_flash
from src.validators import ValidationError


def _company_frame(records: list[dict]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame()
    frame = pd.DataFrame(records)
    return frame.rename(
        columns={
            "company_id": "ID",
            "company_name": "Company",
            "job_role": "Role",
            "package_lpa": "Package (LPA)",
            "min_cgpa": "Min CGPA",
            "drive_date": "Drive date",
            "applicant_count": "Applicants",
        }
    )[["ID", "Company", "Role", "Package (LPA)", "Min CGPA", "Drive date", "Applicants"]]


def render() -> None:
    render_page_header(
        "Companies",
        "Create, search, update, and review recruiting companies and their campus drives.",
        breadcrumb="College",
    )
    show_flash()

    add_tab, manage_tab = st.tabs(
        ["Add drive", "View and manage drives"],
        key="company_tabs",
        on_change="rerun",
    )

    with add_tab:
        with st.form("add_company_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            company_name = col1.text_input("Company name")
            job_role = col2.text_input("Job role")
            package_lpa = col1.number_input("Package in LPA", min_value=0.0, max_value=500.0, step=0.1)
            min_cgpa = col2.number_input("Minimum CGPA", min_value=0.0, max_value=10.0, step=0.1)
            drive_date = st.date_input("Drive date", value=date.today())
            submitted = st.form_submit_button("Save company drive", type="primary")
        if submitted:
            try:
                company = create_company(company_name, job_role, package_lpa, min_cgpa, drive_date)
                set_flash(
                    "success",
                    f"{company['company_name']} drive for {company['job_role']} was saved.",
                )
                st.rerun()
            except (ValidationError, PlacementError, DatabaseError) as exc:
                st.error(str(exc))

    with manage_tab:
        filter_col, date_col = st.columns([2, 1])
        search = filter_col.text_input("Search companies", placeholder="Company name or job role")
        use_date_filter = date_col.checkbox("Filter by drive date")
        drive_date = date_col.date_input("Drive date filter", value=date.today(), disabled=not use_date_filter)

        records = list_companies(
            search=search or None,
            drive_date=drive_date if use_date_filter else None,
        )
        if not records:
            render_empty_state("No company drives match the current search or date filter.")
            return

        display_table(_company_frame(records))

        options = {
            f"{item['company_name']} · {item['job_role']} · {item['drive_date']}": item
            for item in records
        }
        selected_label = st.selectbox("Select a drive to review or edit", list(options.keys()))
        selected = options[selected_label]

        detail_cols = st.columns(4)
        detail_cols[0].metric("Package", f"{float(selected['package_lpa']):.2f} LPA")
        detail_cols[1].metric("Minimum CGPA", f"{float(selected['min_cgpa']):.2f}")
        detail_cols[2].metric("Drive date", selected["drive_date"])
        detail_cols[3].metric("Applicants", int(selected["applicant_count"]))

        with st.form("edit_company_form"):
            st.markdown("#### Edit drive details")
            edit_col1, edit_col2 = st.columns(2)
            edit_name = edit_col1.text_input("Company name", value=selected["company_name"])
            edit_role = edit_col2.text_input("Job role", value=selected["job_role"])
            edit_package = edit_col1.number_input(
                "Package in LPA",
                min_value=0.0,
                max_value=500.0,
                step=0.1,
                value=float(selected["package_lpa"]),
            )
            edit_cgpa = edit_col2.number_input(
                "Minimum CGPA",
                min_value=0.0,
                max_value=10.0,
                step=0.1,
                value=float(selected["min_cgpa"]),
            )
            edit_date = st.date_input(
                "Drive date",
                value=date.fromisoformat(selected["drive_date"]),
            )
            save_edit = st.form_submit_button("Update drive", type="primary")
        if save_edit:
            try:
                updated = update_company(
                    int(selected["company_id"]),
                    edit_name,
                    edit_role,
                    edit_package,
                    edit_cgpa,
                    edit_date,
                )
                set_flash("success", f"{updated['company_name']} drive details were updated.")
                st.rerun()
            except (ValidationError, PlacementError, DatabaseError) as exc:
                st.error(str(exc))

        st.markdown("#### Delete drive")
        st.caption("Deletion is blocked when applications already exist for the drive.")
        confirm = st.checkbox("I confirm that I want to delete this company drive.")
        if st.button("Delete selected drive", type="secondary"):
            if not confirm:
                st.warning("Confirm the deletion before removing the drive.")
            else:
                try:
                    delete_company(int(selected["company_id"]))
                    set_flash("success", f"{selected['company_name']} drive was deleted.")
                    st.rerun()
                except (PlacementError, DatabaseError) as exc:
                    st.error(str(exc))
