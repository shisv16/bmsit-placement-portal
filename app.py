"""BMSIT&M Placement Portal entry point."""

from __future__ import annotations

import streamlit as st

from src.branding import APP_NAME
from src.database import initialize_database
from src.logging_config import get_logger
from src.pages import (
    applications,
    companies,
    company_portal,
    dashboard,
    drives,
    eligibility,
    login,
    reports,
    student_portal,
    students,
)
from src.ui_components import inject_styles, render_sidebar_brand

LOGGER = get_logger()

COLLEGE_PAGES = {
    "Dashboard": dashboard.render,
    "Companies": companies.render,
    "Students": students.render,
    "Drives": drives.render,
    "Eligibility": eligibility.render,
    "Applications": applications.render,
    "Reports": reports.render,
}

STUDENT_PAGES = {
    "Overview": student_portal.render_home,
    "Available Drives": student_portal.render_drives,
    "My Applications": student_portal.render_applications,
    "Career Listings": student_portal.render_listings,
    "My Profile": student_portal.render_profile,
}

COMPANY_PAGES = {
    "Overview": company_portal.render_home,
    "My Drives": company_portal.render_drives,
    "Applicants": company_portal.render_applicants,
    "Results": company_portal.render_results,
}

ROLE_PAGES = {
    "college": COLLEGE_PAGES,
    "student": STUDENT_PAGES,
    "company": COMPANY_PAGES,
}


def _logout() -> None:
    st.session_state.pop("user", None)
    st.session_state.pop("nav_page", None)
    st.rerun()


def main() -> None:
    st.set_page_config(
        page_title=APP_NAME,
        page_icon="▣",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    initialize_database()

    user = st.session_state.get("user")
    if not user:
        inject_styles(hide_sidebar=True)
        login.render()
        return

    inject_styles()
    pages = ROLE_PAGES[user["role"]]
    render_sidebar_brand(user)
    selected_page = st.sidebar.radio(
        "Go to",
        list(pages.keys()),
        label_visibility="collapsed",
        key="nav_page",
    )
    st.sidebar.markdown("---")
    st.sidebar.caption(user["display_name"])
    if st.sidebar.button("Sign out"):
        _logout()
    try:
        pages[selected_page]()
    except Exception:
        LOGGER.exception("Unhandled page error")
        st.error("The page could not be loaded. Please try again or contact the placement cell.")


if __name__ == "__main__":
    main()
