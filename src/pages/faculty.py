"""College faculty coordination page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.branding import PLACEMENT_EMAIL, PLACEMENT_PHONE, PLACEMENT_TEAM
from src.services import list_notices, list_students
from src.ui_components import display_table, render_page_header, show_flash
from src.validators import DEPARTMENTS


def render() -> None:
    render_page_header(
        "Faculty Coordination",
        "Placement-cell contacts, department coordination, and internal notices for BMSIT&M faculty.",
    )
    show_flash()

    st.markdown("### Training and Placement Cell")
    display_table(pd.DataFrame(PLACEMENT_TEAM).rename(columns={"name": "Name", "role": "Role"}))
    st.caption(f"{PLACEMENT_EMAIL} · {PLACEMENT_PHONE}")

    st.markdown("### Department student strength")
    students = list_students()
    if students:
        frame = pd.DataFrame(students)
        summary = (
            frame.groupby("department")
            .agg(Students=("student_id", "count"), Average_CGPA=("cgpa", "mean"))
            .reset_index()
            .rename(columns={"department": "Department", "Average_CGPA": "Average CGPA"})
        )
        summary["Average CGPA"] = summary["Average CGPA"].round(2)
        display_table(summary)
    department = st.selectbox("Review a department roster", DEPARTMENTS)
    roster = [student for student in students if student["department"] == department]
    if roster:
        display_table(
            pd.DataFrame(roster).rename(
                columns={"usn": "USN", "name": "Name", "cgpa": "CGPA", "department": "Department"}
            )[["USN", "Name", "Department", "CGPA"]]
        )

    st.markdown("### Coordination notices")
    notices = list_notices(audience="college")
    for notice in notices:
        st.markdown(f"**{notice['title']}**")
        st.write(notice["body"])
        st.caption(notice["created_at"])
