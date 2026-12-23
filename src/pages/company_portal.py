"""Company portal pages."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.analytics import dataframe_to_csv
from src.database import DatabaseError
from src.services import (
    PlacementError,
    evaluate_eligibility,
    list_applications,
    list_company_drives,
    update_application_status,
)
from src.ui_components import (
    display_table,
    paginate_frame,
    render_empty_state,
    render_job_card,
    render_kpi_card,
    render_page_header,
    set_flash,
    show_flash,
)
from src.validators import APPLICATION_STATUSES, DEPARTMENTS, ValidationError


def _company_name() -> str:
    user = st.session_state["user"]
    company_name = user.get("company_name")
    if not company_name:
        raise PlacementError("This company account is not linked to a recruiter profile.")
    return str(company_name)


def _company_applications(company_name: str) -> tuple[list[dict], list[dict]]:
    drives = list_company_drives(company_name)
    applications: list[dict] = []
    for drive in drives:
        applications.extend(list_applications(company_id=int(drive["company_id"])))
    return drives, applications


def render_home() -> None:
    company_name = _company_name()
    render_page_header(
        "Overview",
        f"{company_name} recruitment summary for BMSIT&M campus drives.",
        breadcrumb="Company",
    )
    show_flash()
    drives, applications = _company_applications(company_name)
    selected = [item for item in applications if item["status"] == "Selected"]
    shortlisted = [item for item in applications if item["status"] == "Shortlisted"]
    cols = st.columns(4)
    with cols[0]:
        render_kpi_card("Recruitment drives", len(drives), "Assigned campus drives")
    with cols[1]:
        render_kpi_card("Applicants", len(applications), "Across all drives")
    with cols[2]:
        render_kpi_card("Shortlisted", len(shortlisted), "Awaiting next round")
    with cols[3]:
        render_kpi_card("Selected", len(selected), "Offers recorded")

    if drives:
        latest = drives[0]
        st.markdown("### Latest drive")
        render_job_card(
            company_name,
            latest["job_role"],
            (
                f"{float(latest['package_lpa']):.2f} LPA · "
                f"Min CGPA {float(latest['min_cgpa']):.2f} · {latest['drive_date']}"
            ),
            latest.get("job_description") or "",
        )
    else:
        render_empty_state("No campus drives are linked to this company.")


def render_drives() -> None:
    company_name = _company_name()
    render_page_header("My Drives", "Review assigned BMSIT&M drives and eligible applicant counts.", breadcrumb="Company")
    show_flash()
    drives, _ = _company_applications(company_name)
    if not drives:
        render_empty_state("No campus drives are linked to this company.")
        return
    rows = []
    for drive in drives:
        evaluation = evaluate_eligibility(int(drive["company_id"]))
        rows.append(
            {
                "Role": drive["job_role"],
                "Package (LPA)": drive["package_lpa"],
                "Min CGPA": drive["min_cgpa"],
                "Drive date": drive["drive_date"],
                "Applicants": drive.get("applicant_count", 0),
                "Eligible students": evaluation["eligible_count"],
                "Hired": drive.get("hired_count") or 0,
            }
        )
    display_table(pd.DataFrame(rows))
    drive_options = {f"{drive['job_role']} · {drive['drive_date']}": drive for drive in drives}
    selected_drive = drive_options[st.selectbox("View job description", list(drive_options.keys()))]
    render_job_card(
        company_name,
        selected_drive["job_role"],
        (
            f"{float(selected_drive['package_lpa']):.2f} LPA · "
            f"Min CGPA {float(selected_drive['min_cgpa']):.2f} · {selected_drive['drive_date']}"
        ),
        selected_drive.get("job_description") or "",
    )


def render_applicants() -> None:
    company_name = _company_name()
    render_page_header("Applicants", "Search, filter, and update applicant outcomes for your drives.", breadcrumb="Company")
    show_flash()
    drives, applications = _company_applications(company_name)
    if not drives:
        render_empty_state("No campus drives are linked to this company.")
        return
    if not applications:
        render_empty_state("No applications have been received for this company.")
        return

    filter_cols = st.columns(4)
    search = filter_cols[0].text_input("Search name or USN")
    department = filter_cols[1].selectbox("Department", ["All departments", *DEPARTMENTS])
    status = filter_cols[2].selectbox("Status", ["All statuses", *APPLICATION_STATUSES])
    sort_by = filter_cols[3].selectbox("Sort by", ["Applied on", "CGPA", "Student"])

    filtered = applications
    if search:
        needle = search.lower()
        filtered = [
            item
            for item in filtered
            if needle in item["student_name"].lower() or needle in item["usn"].lower()
        ]
    if department != "All departments":
        filtered = [item for item in filtered if item["department"] == department]
    if status != "All statuses":
        filtered = [item for item in filtered if item["status"] == status]

    sort_map = {"Applied on": "applied_date", "CGPA": "cgpa", "Student": "student_name"}
    filtered = sorted(filtered, key=lambda item: item[sort_map[sort_by]], reverse=sort_by != "Student")
    if not filtered:
        render_empty_state("No applicants match the current filters.")
        return

    frame = pd.DataFrame(filtered).rename(
        columns={
            "student_name": "Student",
            "usn": "USN",
            "department": "Department",
            "cgpa": "CGPA",
            "applied_date": "Application date",
            "status": "Current status",
            "job_role": "Role",
        }
    )[["Student", "USN", "Department", "CGPA", "Role", "Application date", "Current status"]]
    display_table(paginate_frame(frame, key="company_applicants_page"))
    st.download_button(
        "Export filtered applicants",
        data=dataframe_to_csv(frame),
        file_name=f"{company_name.replace(' ', '_').lower()}_applicants.csv",
        mime="text/csv",
    )

    options = {
        f"{item['student_name']} · {item['usn']} · {item['status']}": item
        for item in filtered
    }
    selected = options[st.selectbox("Select an applicant", list(options.keys()))]
    new_status = st.selectbox("New status", APPLICATION_STATUSES, index=APPLICATION_STATUSES.index(selected["status"]))
    confirm = st.checkbox("I confirm this status change.")
    if st.button("Update status", type="primary"):
        if not confirm:
            st.warning("Confirm the status change before saving.")
        else:
            try:
                updated = update_application_status(int(selected["application_id"]), new_status)
                set_flash("success", f"{updated['student_name']} is now {updated['status']}.")
                st.rerun()
            except (ValidationError, PlacementError, DatabaseError) as exc:
                st.error(str(exc))


def render_results() -> None:
    company_name = _company_name()
    render_page_header("Results", "Selection outcomes and drive performance for this recruiter.", breadcrumb="Company")
    show_flash()
    drives, applications = _company_applications(company_name)
    selected = [item for item in applications if item["status"] == "Selected"]
    cols = st.columns(3)
    with cols[0]:
        render_kpi_card("Selected applications", len(selected))
    with cols[1]:
        render_kpi_card("Unique selected students", len({item["student_id"] for item in selected}))
    with cols[2]:
        rate = round((len(selected) / len(applications)) * 100, 2) if applications else 0.0
        render_kpi_card("Selection rate", f"{rate:.1f}%", "Selected applications / total applications")

    if not selected:
        render_empty_state("No selections have been recorded for this company yet.")
        return
    display_table(
        pd.DataFrame(selected).rename(
            columns={
                "student_name": "Student",
                "usn": "USN",
                "department": "Department",
                "cgpa": "CGPA",
                "job_role": "Role",
                "package_lpa": "Package (LPA)",
                "drive_date": "Drive date",
            }
        )[["Student", "USN", "Department", "CGPA", "Role", "Package (LPA)", "Drive date"]]
    )
