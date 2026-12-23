"""Official BMSIT&M placement statistics from the supplied batch sheet."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.analytics import dataframe_to_csv
from src.services import list_batch_statistics, list_companies
from src.ui_components import (
    bar_chart,
    display_table,
    render_empty_state,
    render_kpi_card,
    render_page_header,
    show_flash,
)


def render() -> None:
    render_page_header(
        "Placement Statistics",
        "BT-CSE batch outcomes, CTC distribution, and company-wise hiring from the placement sheet.",
    )
    show_flash()

    stats = list_batch_statistics()
    companies = list_companies()
    cse = next((item for item in stats if item["program"] == "BT-CSE"), None)

    if cse:
        cols = st.columns(4)
        with cols[0]:
            render_kpi_card("Registered", cse["registered"], "BT-CSE")
        with cols[1]:
            render_kpi_card("Placed", cse["placed"], f"{cse['placed_pct']:.2f}% placed")
        with cols[2]:
            render_kpi_card("Highest CTC", f"{float(cse['max_ctc']):.2f} LPA")
        with cols[3]:
            render_kpi_card("Average CTC", f"{float(cse['avg_ctc']):.2f} LPA")

        summary = pd.DataFrame(
            [
                {
                    "Program": item["program"],
                    "Registered": item["registered"] or "—",
                    "Placed": item["placed"] or "—",
                    "Placed %": item["placed_pct"],
                    "Median CTC": item["median_ctc"],
                    "Average CTC": item["avg_ctc"],
                    "Max CTC": item["max_ctc"],
                    "Min CTC": item["min_ctc"],
                }
                for item in stats
            ]
        )
        st.markdown("### Program summary")
        display_table(summary)

    if not companies:
        render_empty_state("Seed company placement data to view the recruiter sheet.")
        return

    frame = pd.DataFrame(companies)
    sheet = frame.rename(
        columns={
            "company_name": "Company",
            "package_lpa": "CTC",
            "first_year_ctc": "1st Yr CTC",
            "base_lpa": "Base",
            "hired_count": "Hired",
            "notes": "Notes",
            "drive_date": "Drive date",
        }
    )
    visible = [column for column in ["Company", "CTC", "1st Yr CTC", "Base", "Hired", "Notes", "Drive date"] if column in sheet.columns]
    st.markdown("### Company CTC sheet")
    display_table(sheet[visible].sort_values("CTC", ascending=False))
    st.download_button(
        "Export company CTC sheet",
        data=dataframe_to_csv(sheet[visible]),
        file_name="bmsit_company_ctc_sheet.csv",
        mime="text/csv",
    )

    chart_frame = sheet[["Company", "CTC"]].sort_values("CTC", ascending=False).head(15)
    st.plotly_chart(
        bar_chart(chart_frame, "Company", "CTC", "Top CTC offers (LPA)"),
        width="stretch",
    )
