"""College placement coordinator dashboard."""

from __future__ import annotations

from datetime import date, timedelta

import streamlit as st

from src.analytics import (
    get_active_company_count,
    get_applications_by_company,
    get_dashboard_metrics,
    get_eligible_student_count,
    get_monthly_placement_trends,
    get_package_distribution,
    get_placement_rate,
    get_recent_applications,
    get_recent_selections,
    get_selections_by_department,
    get_shortlisted_count,
    get_status_breakdown,
    get_upcoming_drives,
)
from src.ui_components import (
    bar_chart,
    display_table,
    histogram_chart,
    line_chart,
    pie_chart,
    render_empty_state,
    render_kpi_card,
    render_page_header,
    render_section_heading,
    show_flash,
)
from src.validators import DEPARTMENTS


def render() -> None:
    render_page_header(
        "Dashboard",
        "Placement metrics, upcoming drives, and recent outcomes.",
        breadcrumb="College",
    )
    show_flash()

    with st.container(border=True):
        filter_cols = st.columns(3)
        department = filter_cols[0].selectbox("Department", ["All departments", *DEPARTMENTS])
        date_from = filter_cols[1].date_input("From date", value=date.today() - timedelta(days=400))
        date_to = filter_cols[2].date_input("To date", value=date.today() + timedelta(days=120))
    if date_from > date_to:
        st.error("The start date must be on or before the end date.")
        return

    metrics = get_dashboard_metrics()
    placement_rate = get_placement_rate()
    cards = [
        ("Registered students", metrics["total_students"], "Active records"),
        ("Eligible students", get_eligible_student_count(), "Meet lowest open CGPA"),
        ("Active companies", get_active_company_count(), "Recruiting partners"),
        ("Upcoming drives", metrics["upcoming_drives"], "Scheduled from today"),
        ("Total applications", metrics["total_applications"], "Submitted applications"),
        ("Shortlisted", get_shortlisted_count(), "Currently shortlisted"),
        ("Selected students", metrics["total_selected_students"], "Students with an offer"),
        ("Placement rate", f"{placement_rate:.1f}%", "Selected / registered"),
    ]
    for index in range(0, len(cards), 4):
        columns = st.columns(4)
        for column, (label, value, hint) in zip(columns, cards[index : index + 4]):
            with column:
                render_kpi_card(label, value, hint)

    action_cols = st.columns(4)
    if action_cols[0].button("Add student"):
        st.session_state["nav_page"] = "Students"
        st.rerun()
    if action_cols[1].button("Create drive"):
        st.session_state["nav_page"] = "Drives"
        st.rerun()
    if action_cols[2].button("Check eligibility"):
        st.session_state["nav_page"] = "Eligibility"
        st.rerun()
    if action_cols[3].button("Open reports"):
        st.session_state["nav_page"] = "Reports"
        st.rerun()

    render_section_heading("Upcoming drives")
    upcoming = get_upcoming_drives()
    if upcoming.empty:
        render_empty_state("No upcoming drives are scheduled.")
    else:
        display_table(
            upcoming.rename(
                columns={
                    "company_name": "Company",
                    "job_role": "Role",
                    "package_lpa": "Package (LPA)",
                    "min_cgpa": "Min CGPA",
                    "drive_date": "Drive date",
                    "applicant_count": "Applicants",
                }
            )[["Company", "Role", "Package (LPA)", "Min CGPA", "Drive date", "Applicants"]]
        )

    chart_left, chart_right = st.columns(2)
    applications = get_applications_by_company()
    with chart_left:
        render_section_heading("Applications by company")
        if applications.empty or int(applications["applications"].sum()) == 0:
            render_empty_state("Application volume will appear after students register.")
        else:
            st.plotly_chart(
                bar_chart(applications.head(12), "company_name", "applications", "Applications by company"),
                width="stretch",
            )

    selections = get_selections_by_department()
    if department != "All departments" and not selections.empty:
        selections = selections[selections["department"] == department]
    with chart_right:
        render_section_heading("Selections by department")
        if selections.empty or int(selections["selected_students"].sum()) == 0:
            render_empty_state("Department selection counts will appear after offers are recorded.")
        else:
            st.plotly_chart(
                bar_chart(selections, "department", "selected_students", "Selected students by department"),
                width="stretch",
            )

    trend_col, status_col = st.columns(2)
    trends = get_monthly_placement_trends()
    with trend_col:
        render_section_heading("Placement trends over time")
        if trends.empty:
            render_empty_state("Monthly trends will appear after drives are recorded.")
        else:
            st.plotly_chart(line_chart(trends, "month", "selections", "Selections by month"), width="stretch")

    statuses = get_status_breakdown()
    with status_col:
        render_section_heading("Application status distribution")
        if statuses.empty:
            render_empty_state("Status distribution will appear after applications are submitted.")
        else:
            st.plotly_chart(pie_chart(statuses, "status", "total", "Application status distribution"), width="stretch")

    package_col, dept_col = st.columns(2)
    packages = get_package_distribution()
    with package_col:
        render_section_heading("Package comparison")
        if packages.empty:
            render_empty_state("Package data will appear after drives are added.")
        else:
            st.plotly_chart(histogram_chart(packages, "package_lpa", "Drive package comparison (LPA)"), width="stretch")

    with dept_col:
        render_section_heading("Department placement performance")
        if selections.empty:
            render_empty_state("Department performance will appear after selections are recorded.")
        else:
            display_table(selections.rename(columns={
                "department": "Department",
                "selected_students": "Selected students",
                "applications": "Applications",
            }))

    recent_col, selected_col = st.columns(2)
    with recent_col:
        render_section_heading("Recent activity")
        recent = get_recent_applications()
        if recent.empty:
            render_empty_state("No applications have been recorded yet.")
        else:
            display_table(
                recent.rename(
                    columns={
                        "student_name": "Student",
                        "company_name": "Company",
                        "status": "Status",
                        "applied_date": "Applied on",
                    }
                )[["Student", "Company", "Status", "Applied on"]]
            )
    with selected_col:
        render_section_heading("Recent selections")
        selected = get_recent_selections()
        if selected.empty:
            render_empty_state("No selections have been recorded yet.")
        else:
            display_table(
                selected.rename(
                    columns={
                        "student_name": "Student",
                        "company_name": "Company",
                        "package_lpa": "Package (LPA)",
                        "department": "Department",
                    }
                )[["Student", "Department", "Company", "Package (LPA)"]]
            )
