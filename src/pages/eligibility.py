"""Eligibility checker page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.analytics import dataframe_to_csv
from src.services import evaluate_eligibility, list_companies
from src.ui_components import (
    display_table,
    drive_label,
    render_empty_state,
    render_kpi_card,
    render_page_header,
    show_flash,
)
from src.validators import DEPARTMENTS


def _eligibility_frame(records: list[dict]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame()
    frame = pd.DataFrame(records)
    return frame.rename(
        columns={
            "usn": "USN",
            "name": "Name",
            "department": "Department",
            "cgpa": "CGPA",
            "eligibility_reason": "Eligibility explanation",
        }
    )[["USN", "Name", "Department", "CGPA", "Eligibility explanation"]]


def render() -> None:
    render_page_header(
        "Eligibility",
        "Compare student CGPA values with a drive requirement and export the eligible list.",
        breadcrumb="College",
    )
    show_flash()

    companies = list_companies()
    if not companies:
        render_empty_state("Add a company drive before checking student eligibility.")
        return

    options = {drive_label(company): company for company in companies}
    selected_label = st.selectbox("Select a company drive", list(options.keys()))
    selected = options[selected_label]
    department = st.selectbox("Filter by department", ["All departments", *DEPARTMENTS])

    evaluation = evaluate_eligibility(
        int(selected["company_id"]),
        department=None if department == "All departments" else department,
    )

    kpi_cols = st.columns(3)
    with kpi_cols[0]:
        render_kpi_card("Minimum required CGPA", f"{evaluation['min_cgpa']:.2f}")
    with kpi_cols[1]:
        render_kpi_card("Eligible students", evaluation["eligible_count"])
    with kpi_cols[2]:
        render_kpi_card("Ineligible students", evaluation["ineligible_count"])

    st.info(
        f"A student is eligible when CGPA is greater than or equal to "
        f"{evaluation['min_cgpa']:.2f} for {selected['company_name']}."
    )

    eligible_tab, ineligible_tab = st.tabs(
        ["Eligible", "Not eligible"],
        key="eligibility_tabs",
        on_change="rerun",
    )
    with eligible_tab:
        if not evaluation["eligible"]:
            render_empty_state("No students currently meet this drive requirement.")
        else:
            eligible_frame = _eligibility_frame(evaluation["eligible"])
            display_table(eligible_frame)
            st.download_button(
                "Export eligible students as CSV",
                data=dataframe_to_csv(eligible_frame),
                file_name=f"eligible_{selected['company_name'].replace(' ', '_').lower()}.csv",
                mime="text/csv",
            )

    with ineligible_tab:
        if not evaluation["ineligible"]:
            render_empty_state("Every listed student meets this drive requirement.")
        else:
            display_table(_eligibility_frame(evaluation["ineligible"]))
