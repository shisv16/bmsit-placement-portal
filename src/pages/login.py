"""Clean sign-in screen for the three BMSIT&M placement portals."""

from __future__ import annotations

import streamlit as st

from src.auth import authenticate
from src.branding import CAMPUS_PATH, DEMO_CREDENTIALS, PORTAL_GUIDANCE, PORTAL_USERNAME_LABEL
from src.ui_components import set_flash, show_flash
from src.validators import ValidationError

ROLE_OPTIONS = {
    "College": "college",
    "Student": "student",
    "Company": "company",
}


def render() -> None:
    show_flash()
    left, right = st.columns([1.15, 0.85], gap="large")

    with left:
        st.markdown(
            """
            <div class="login-copy">
                <div class="brand-kicker">BMSIT&M Training & Placement Cell</div>
                <h1>Placement Portal</h1>
                <p>One workspace for coordinators, students, and recruiting companies to manage campus hiring.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if CAMPUS_PATH.exists():
            st.image(str(CAMPUS_PATH), width="stretch")
        st.markdown(
            """
            <div class="login-meta">
                <div><strong>College</strong>Drives, eligibility, reports</div>
                <div><strong>Student</strong>Apply and track outcomes</div>
                <div><strong>Company</strong>Review applicants and results</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        with st.container(border=True):
            st.markdown("### Sign in")
            st.caption("Choose a portal and continue with your credentials.")
            portal = st.segmented_control(
                "Portal",
                list(ROLE_OPTIONS.keys()),
                default="College",
                key="login_portal",
            )
            if portal is None:
                portal = "College"
            st.caption(PORTAL_GUIDANCE[portal])
            with st.form("login_form"):
                username = st.text_input(PORTAL_USERNAME_LABEL[portal])
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", type="primary")
            if submitted:
                if not username.strip() or not password:
                    st.error("Enter both the username and password.")
                else:
                    try:
                        user = authenticate(username, password, ROLE_OPTIONS[portal])
                        st.session_state["user"] = user
                        set_flash("success", f"Welcome, {user['display_name']}.")
                        st.rerun()
                    except ValidationError as exc:
                        st.error(str(exc))

            with st.expander("Demo access"):
                st.caption("Prototype credentials for demonstration only.")
                for item in DEMO_CREDENTIALS:
                    st.write(f"{item['role']}: `{item['username']}` / `{item['password']}`")
