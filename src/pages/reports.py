"""Analytics and reports page."""

from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from src.analytics import (
    dataframe_to_csv,
    get_company_selection_rates,
    get_department_statistics,
    get_drive_statistics,
    get_filtered_applications,
    get_median_package,
    get_monthly_placement_trends,
    get_package_distribution,
    get_placement_funnel,
    get_report_totals,
)
from src.services import list_companies
from src.ui_components import (
    bar_chart,
    display_table,
    drive_label,
    funnel_chart,
    histogram_chart,
    line_chart,
    render_empty_state,
    render_kpi_card,
    render_page_header,
    show_flash,
)
from src.validators import DEPARTMENTS


def render() -> None:
    render_page_header(
        "Reports",
        "Review drive outcomes, department performance, and package trends from live records.",
        breadcrumb="College",
    )
    show_flash()

    companies = list_companies()
    filter_cols = st.columns(4)
    company_choice = filter_cols[0].selectbox(
        "Company",
        ["All companies", *[drive_label(company) for company in companies]],
    )
    department = filter_cols[1].selectbox("Department", ["All departments", *DEPARTMENTS])
    date_from = filter_cols[2].date_input("From date", value=date.today() - timedelta(days=180))
    date_to = filter_cols[3].date_input("To date", value=date.today() + timedelta(days=180))

    if date_from > date_to:
        st.error("The start date must be on or before the end date.")
        return

    company_id = None
    if company_choice != "All companies":
        selected = next(company for company in companies if drive_label(company) == company_choice)
        company_id = int(selected["company_id"])
    department_filter = None if department == "All departments" else department

    totals = get_report_totals(
        company_id=company_id,
        department=department_filter,
        date_from=date_from,
        date_to=date_to,
    )

    median_package = get_median_package(
        company_id=company_id,
        date_from=date_from,
        date_to=date_to,
    )
    kpi_row = st.columns(4)
    with kpi_row[0]:
        render_kpi_card("Highest package", f"{totals['highest_package']:.2f} LPA")
    with kpi_row[1]:
        render_kpi_card("Average package", f"{totals['average_package']:.2f} LPA", f"Median {median_package:.2f} LPA")
    with kpi_row[2]:
        render_kpi_card(
            "Selected students",
            totals["total_selected_students"],
            "Unique students with a Selected status",
        )
    with kpi_row[3]:
        render_kpi_card(
            "Selected applications",
            totals["selected_applications"],
            f"Selection rate {totals['selection_rate']:.1f}%",
        )

    st.caption(
        "Selected applications count every offer record. Selected students count each student once, "
        "even if that student received more than one offer."
    )

    drive_stats = get_drive_statistics(
        company_id=company_id,
        department=department_filter,
        date_from=date_from,
        date_to=date_to,
    )
    department_stats = get_department_statistics(
        company_id=company_id,
        department=department_filter,
        date_from=date_from,
        date_to=date_to,
    )
    company_rates = get_company_selection_rates(
        company_id=company_id,
        department=department_filter,
        date_from=date_from,
        date_to=date_to,
    )
    applications = get_filtered_applications(
        company_id=company_id,
        department=department_filter,
        date_from=date_from,
        date_to=date_to,
    )
    funnel = get_placement_funnel(
        company_id=company_id,
        department=department_filter,
        date_from=date_from,
        date_to=date_to,
    )

    st.markdown("### Drive-wise statistics")
    if drive_stats.empty:
        render_empty_state("No drives match the selected filters.")
    else:
        display_table(
            drive_stats.rename(
                columns={
                    "company_name": "Company",
                    "job_role": "Role",
                    "package_lpa": "Package (LPA)",
                    "min_cgpa": "Min CGPA",
                    "drive_date": "Drive date",
                    "applications": "Applications",
                    "shortlisted": "Shortlisted",
                    "selected_applications": "Selected applications",
                    "selected_students": "Selected students",
                    "rejected": "Rejected",
                    "selection_rate": "Selection rate (%)",
                }
            )[
                [
                    "Company",
                    "Role",
                    "Package (LPA)",
                    "Min CGPA",
                    "Drive date",
                    "Applications",
                    "Shortlisted",
                    "Selected applications",
                    "Selected students",
                    "Rejected",
                    "Selection rate (%)",
                ]
            ]
        )
        st.download_button(
            "Export drive statistics CSV",
            data=dataframe_to_csv(drive_stats),
            file_name="drive_statistics.csv",
            mime="text/csv",
        )

    chart_left, chart_right = st.columns(2)
    with chart_left:
        st.markdown("### Department-wise placement statistics")
        if department_stats.empty:
            render_empty_state("No department statistics are available for these filters.")
        else:
            display_table(
                department_stats.rename(
                    columns={
                        "department": "Department",
                        "students": "Students",
                        "applications": "Applications",
                        "selected_students": "Selected students",
                        "selected_applications": "Selected applications",
                        "placement_rate": "Placement rate (%)",
                    }
                )
            )
            st.plotly_chart(
                bar_chart(
                    department_stats,
                    "department",
                    "selected_students",
                    "Selected students by department",
                ),
                width="stretch",
            )

    with chart_right:
        st.markdown("### Company-wise selection rates")
        if company_rates.empty or int(company_rates["applications"].sum()) == 0:
            render_empty_state("Selection rates will appear after applications are recorded.")
        else:
            display_table(
                company_rates.rename(
                    columns={
                        "company_name": "Company",
                        "job_role": "Role",
                        "package_lpa": "Package (LPA)",
                        "applications": "Applications",
                        "selected_applications": "Selected applications",
                        "selected_students": "Selected students",
                        "selection_rate": "Selection rate (%)",
                    }
                )[
                    [
                        "Company",
                        "Role",
                        "Package (LPA)",
                        "Applications",
                        "Selected applications",
                        "Selected students",
                        "Selection rate (%)",
                    ]
                ]
            )
            st.plotly_chart(
                bar_chart(
                    company_rates,
                    "company_name",
                    "selection_rate",
                    "Company selection rate (%)",
                ),
                width="stretch",
            )

    package_col, funnel_col = st.columns(2)
    packages = get_package_distribution()
    if company_id is not None and not packages.empty:
        selected_company = next(company for company in companies if int(company["company_id"]) == company_id)
        packages = packages[packages["company_name"] == selected_company["company_name"]]
    with package_col:
        st.markdown("### Package comparisons")
        if packages.empty:
            render_empty_state("No package data is available for comparison.")
        else:
            st.plotly_chart(
                histogram_chart(packages, "package_lpa", "Package comparison (LPA)"),
                width="stretch",
            )
            display_table(
                packages.rename(
                    columns={
                        "company_name": "Company",
                        "job_role": "Role",
                        "package_lpa": "Package (LPA)",
                        "drive_date": "Drive date",
                    }
                )
            )

    with funnel_col:
        st.markdown("### Placement funnel")
        if int(funnel["total"].sum()) == 0:
            render_empty_state("The placement funnel will appear after applications are recorded.")
        else:
            st.plotly_chart(funnel_chart(funnel, "Application status funnel"), width="stretch")

    st.markdown("### Monthly placement trends")
    trends = get_monthly_placement_trends()
    if trends.empty:
        render_empty_state("Monthly trends will appear after drives are recorded.")
    else:
        st.plotly_chart(line_chart(trends, "month", "selections", "Selections by month"), width="stretch")

    st.markdown("### Application report")
    if applications.empty:
        render_empty_state("No applications match the selected report filters.")
    else:
        display_table(applications)
        st.download_button(
            "Export application report CSV",
            data=dataframe_to_csv(applications),
            file_name="application_report.csv",
            mime="text/csv",
        )

    if not department_stats.empty:
        st.download_button(
            "Export department statistics CSV",
            data=dataframe_to_csv(department_stats),
            file_name="department_statistics.csv",
            mime="text/csv",
        )
