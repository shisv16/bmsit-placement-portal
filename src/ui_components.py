"""Reusable Streamlit UI components and the centralized visual system."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.branding import (
    APP_NAME,
    BACKGROUND,
    BORDER,
    CAMPUS_PATH,
    COLLEGE_SHORT,
    DEEP_NAVY,
    ERROR,
    LOGO_PATH,
    MUTED,
    PRIMARY_ACCENT,
    PRIMARY_NAVY,
    RADIUS,
    ROLE_WORKSPACE,
    SECONDARY_TEAL,
    SIDEBAR_MUTED,
    SIDEBAR_TEXT,
    SUCCESS,
    SURFACE,
    SURFACE_TINT,
    TEXT,
    WARNING,
)

NAVY = PRIMARY_NAVY
TEAL = SECONDARY_TEAL
ACCENT = PRIMARY_ACCENT

STATUS_COLORS = {
    "Applied": PRIMARY_ACCENT,
    "Shortlisted": SECONDARY_TEAL,
    "Selected": SUCCESS,
    "Rejected": ERROR,
    "Eligible": SUCCESS,
    "Not eligible": ERROR,
    "Open": SECONDARY_TEAL,
    "Closed": MUTED,
}

CHART_COLORS = [PRIMARY_NAVY, PRIMARY_ACCENT, SECONDARY_TEAL, SUCCESS, WARNING, MUTED]


def _logo_path() -> Path | None:
    return LOGO_PATH if LOGO_PATH.exists() else None


def inject_styles(*, hide_sidebar: bool = False) -> None:
    """Apply the institutional visual system."""
    sidebar_display = "none" if hide_sidebar else "flex"
    content_max = "1180px" if hide_sidebar else "1280px"
    content_top = "2.2rem" if hide_sidebar else "1.1rem"
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');

        html, body, .stApp {{
            font-family: "IBM Plex Sans", "Segoe UI", sans-serif;
            color: {TEXT};
        }}

        .stApp, [data-testid="stAppViewContainer"] {{
            background:
                radial-gradient(circle at top left, rgba(106, 90, 155, 0.10), transparent 28%),
                linear-gradient(180deg, #F7F5FB 0%, {BACKGROUND} 42%, #F1EEF6 100%);
        }}

        [data-testid="stHeader"] {{
            background: transparent;
            height: 0;
        }}

        [data-testid="stToolbar"], .stDeployButton, footer {{
            display: none !important;
            visibility: hidden;
        }}

        [data-testid="stSidebar"] {{
            display: {sidebar_display};
            background: linear-gradient(180deg, {DEEP_NAVY} 0%, {PRIMARY_NAVY} 100%);
            border-right: 0;
        }}

        [data-testid="stSidebarNav"] {{
            display: none !important;
        }}

        [data-testid="stSidebarContent"] {{
            padding: 1.15rem 0.85rem 1.4rem 0.85rem;
        }}

        [data-testid="stSidebar"] * {{
            color: {SIDEBAR_TEXT};
        }}

        [data-testid="stSidebarNav"] {{
            padding-top: 0.4rem;
        }}

        [data-testid="stSidebarNav"] a {{
            border-radius: 10px;
            margin: 2px 0;
            padding: 0.45rem 0.7rem;
        }}

        [data-testid="stSidebarNav"] a:hover {{
            background: #F4F7FB;
        }}

        [data-testid="stSidebarNav"] a[aria-current="page"] {{
            background: #EAF0F8;
            color: {PRIMARY_NAVY};
            font-weight: 600;
        }}

        [data-testid="stSidebar"] [role="radiogroup"] {{
            gap: 4px;
        }}

        [data-testid="stSidebar"] [data-testid="stRadioOption"] {{
            background: transparent;
            border-radius: 10px;
            padding: 8px 10px;
            margin: 0;
        }}

        [data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {{
            background: rgba(255, 255, 255, 0.08);
        }}

        [data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {{
            background: {PRIMARY_ACCENT};
            font-weight: 600;
        }}

        [data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {{
            display: none;
        }}

        [data-testid="stSidebar"] .stButton > button,
        [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {{
            background: rgba(255, 255, 255, 0.08) !important;
            color: {SIDEBAR_TEXT} !important;
            border: 1px solid rgba(244, 241, 250, 0.35) !important;
            width: 100%;
        }}

        [data-testid="stSidebar"] .stButton > button:hover,
        [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover {{
            background: {PRIMARY_ACCENT} !important;
            border-color: {PRIMARY_ACCENT} !important;
            color: #FFFFFF !important;
        }}

        [data-testid="stSidebar"] hr {{
            border-color: rgba(244, 241, 250, 0.16);
        }}

        [data-testid="stSidebar"] [data-testid="stIconMaterial"],
        [data-testid="stSidebarCollapseButton"] button,
        [data-testid="stSidebar"] [data-testid="stBaseButton-header"] {{
            color: {SIDEBAR_TEXT} !important;
        }}

        .block-container {{
            padding-top: {content_top};
            padding-bottom: 2.6rem;
            padding-left: 1.6rem;
            padding-right: 1.6rem;
            max-width: {content_max};
        }}

        .brand-kicker {{
            color: {PRIMARY_ACCENT};
            font-size: 0.72rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            font-weight: 700;
        }}

        .sidebar-brand {{
            padding: 4px 8px 14px 8px;
            border-bottom: 1px solid rgba(244, 241, 250, 0.16);
            margin-bottom: 10px;
        }}

        .sidebar-brand .brand-kicker {{
            color: #D7CFF0;
        }}

        .sidebar-brand .brand-title {{
            color: {SIDEBAR_TEXT};
            font-size: 1.05rem;
            font-weight: 700;
            line-height: 1.25;
            margin-top: 2px;
        }}

        .sidebar-brand .brand-sub {{
            color: {SIDEBAR_MUTED};
            font-size: 0.8rem;
            margin-top: 4px;
        }}

        .app-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            gap: 16px;
            margin-bottom: 18px;
        }}

        .app-header h1 {{
            color: {PRIMARY_NAVY};
            font-size: 1.55rem;
            margin: 2px 0 0 0;
            font-weight: 700;
            letter-spacing: -0.02em;
        }}

        .app-header p {{
            color: {MUTED};
            margin: 4px 0 0 0;
            font-size: 0.94rem;
        }}

        .page-header {{
            margin-bottom: 18px;
        }}

        .page-header h1 {{
            color: {PRIMARY_NAVY};
            font-size: 1.55rem;
            margin: 2px 0 0 0;
            font-weight: 700;
            letter-spacing: -0.02em;
        }}

        .page-header p {{
            color: {MUTED};
            margin: 6px 0 0 0;
            font-size: 0.94rem;
            max-width: 46rem;
        }}

        .kpi-card {{
            background: {SURFACE};
            border: 1px solid {BORDER};
            border-top: 3px solid {PRIMARY_ACCENT};
            border-radius: {RADIUS};
            padding: 14px 16px 13px 16px;
            min-height: 104px;
            box-shadow: 0 10px 24px rgba(28, 36, 84, 0.06);
        }}

        .kpi-label {{
            color: {MUTED};
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }}

        .kpi-value {{
            color: {PRIMARY_NAVY};
            font-size: 1.55rem;
            font-weight: 700;
            margin-top: 8px;
            line-height: 1.1;
        }}

        .kpi-hint {{
            color: {SECONDARY_TEAL};
            font-size: 0.78rem;
            margin-top: 6px;
            line-height: 1.35;
        }}

        .empty-state {{
            background: {SURFACE};
            border: 1px dashed {BORDER};
            border-radius: {RADIUS};
            padding: 22px 16px;
            color: {MUTED};
            text-align: center;
        }}

        .status-badge {{
            display: inline-block;
            border-radius: 999px;
            padding: 2px 9px;
            font-size: 0.72rem;
            font-weight: 700;
            color: white;
            vertical-align: middle;
        }}

        .login-copy {{
            padding-top: 12px;
        }}

        .login-copy h1 {{
            color: {PRIMARY_NAVY};
            font-size: 2.15rem;
            margin: 8px 0 10px 0;
            letter-spacing: -0.03em;
            line-height: 1.15;
        }}

        .login-copy p {{
            color: {MUTED};
            margin: 0 0 18px 0;
            max-width: 32rem;
            font-size: 1.02rem;
            line-height: 1.5;
        }}

        .login-meta {{
            display: flex;
            gap: 18px;
            margin-top: 16px;
            color: {MUTED};
            font-size: 0.84rem;
        }}

        .login-meta strong {{
            display: block;
            color: {PRIMARY_NAVY};
            font-size: 0.92rem;
        }}

        [data-testid="stImage"] img {{
            border-radius: 16px;
            object-fit: cover;
            max-height: 340px;
            width: 100%;
        }}

        .stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {{
            border-radius: 10px;
            font-weight: 600;
            min-height: 42px;
        }}

        .stButton > button[kind="primary"],
        .stFormSubmitButton > button,
        [data-testid="stFormSubmitButton"] button,
        [data-testid="stBaseButton-primary"] {{
            background: {PRIMARY_NAVY} !important;
            color: #FFFFFF !important;
            border: 0 !important;
        }}

        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button:hover,
        [data-testid="stFormSubmitButton"] button:hover,
        [data-testid="stBaseButton-primary"]:hover {{
            background: {PRIMARY_ACCENT} !important;
        }}

        .stButton > button[kind="secondary"],
        .stDownloadButton > button {{
            background: {SURFACE};
            color: {PRIMARY_NAVY};
            border: 1px solid {BORDER};
        }}

        .stFormSubmitButton > button,
        [data-testid="stFormSubmitButton"] button {{
            width: 100%;
        }}

        .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {{
            border-radius: 10px;
        }}

        [data-testid="stForm"] {{
            background: transparent;
            border: 0;
            padding: 0;
        }}

        [data-testid="stAlert"] {{
            border-radius: 10px;
        }}

        [data-testid="stVerticalBlockBorderWrapper"] {{
            background: {SURFACE};
            border: 1px solid {BORDER} !important;
            border-radius: 16px !important;
            box-shadow: 0 16px 36px rgba(28, 36, 84, 0.08);
        }}

        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
            color: {SIDEBAR_MUTED} !important;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            gap: 6px;
            border-bottom: 1px solid {BORDER};
        }}

        .stTabs [data-baseweb="tab"] {{
            border-radius: 8px 8px 0 0;
            padding: 8px 14px;
            color: {MUTED};
        }}

        .stTabs [aria-selected="true"] {{
            color: {PRIMARY_NAVY} !important;
            border-bottom-color: {PRIMARY_ACCENT} !important;
        }}

        .job-card {{
            background: {SURFACE};
            border: 1px solid {BORDER};
            border-left: 4px solid {PRIMARY_ACCENT};
            border-radius: 14px;
            padding: 16px 18px 14px 18px;
            margin-bottom: 8px;
            box-shadow: 0 8px 20px rgba(28, 36, 84, 0.04);
        }}

        .job-card h3 {{
            color: {PRIMARY_NAVY};
            margin: 0 0 6px 0;
            font-size: 1.05rem;
            line-height: 1.35;
        }}

        .job-meta {{
            color: {MUTED};
            font-size: 0.86rem;
            margin-bottom: 8px;
        }}

        .job-card p {{
            color: {TEXT};
            margin: 0;
            white-space: pre-line;
            font-size: 0.92rem;
            line-height: 1.5;
        }}

        .notice-card {{
            background: {SURFACE_TINT};
            border: 1px solid {BORDER};
            border-left: 3px solid {SECONDARY_TEAL};
            border-radius: 12px;
            padding: 12px 14px;
            margin-bottom: 10px;
        }}

        .section-title {{
            color: {PRIMARY_NAVY};
            font-size: 1.02rem;
            font-weight: 700;
            margin: 18px 0 10px 0;
        }}

        @media (max-width: 768px) {{
            .block-container {{
                padding-left: 12px;
                padding-right: 12px;
            }}
            .login-copy h1 {{
                font-size: 1.7rem;
            }}
            .kpi-value {{
                font-size: 1.3rem;
            }}
            [data-testid="stImage"] img {{
                max-height: 180px;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand(user: dict[str, Any] | None = None) -> None:
    workspace = APP_NAME
    if user:
        workspace = ROLE_WORKSPACE.get(user["role"], user["role"].title())
    st.sidebar.markdown(
        f"""
        <div class="sidebar-brand">
            <div class="brand-kicker">{COLLEGE_SHORT}</div>
            <div class="brand-title">Placement Portal</div>
            <div class="brand-sub">{workspace}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, description: str, breadcrumb: str = "") -> None:
    crumb = f'<div class="brand-kicker">{breadcrumb}</div>' if breadcrumb else ""
    st.markdown(
        f"""
        <div class="page-header">
            {crumb}
            <h1>{title}</h1>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_heading(title: str) -> None:
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def render_kpi_card(label: str, value: Any, hint: str = "", icon: str = "") -> None:
    hint_html = f'<div class="kpi-hint">{hint}</div>' if hint else ""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {hint_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(message: str) -> None:
    st.markdown(f'<div class="empty-state">{message}</div>', unsafe_allow_html=True)


def render_job_card(
    company: str,
    role: str,
    meta: str,
    description: str,
    badge: str = "",
) -> None:
    badge_html = status_badge(badge) if badge else ""
    full_description = str(description or "Job description will be published by the placement cell.")
    preview = full_description.strip().split("\n\n")[0]
    if len(preview) > 280:
        preview = preview[:277].rstrip() + "..."
    st.markdown(
        f"""
        <div class="job-card">
            <h3>{_escape(company)} · {_escape(role)} {badge_html}</h3>
            <div class="job-meta">{_escape(meta)}</div>
            <p>{_escape(preview)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if full_description.strip() and full_description.strip() != preview:
        with st.expander("Full job description"):
            st.write(full_description)


def _escape(value: str) -> str:
    return (
        str(value or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def render_notice_card(title: str, body: str, created_at: str = "") -> None:
    st.markdown(
        f"""
        <div class="notice-card">
            <strong>{_escape(title)}</strong>
            <div class="job-meta">{_escape(created_at)}</div>
            <p>{_escape(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge(status: str) -> str:
    color = STATUS_COLORS.get(status, PRIMARY_ACCENT)
    return f'<span class="status-badge" style="background:{color};">{_escape(status)}</span>'


def set_flash(kind: str, message: str) -> None:
    st.session_state["_flash"] = (kind, message)


def show_flash() -> None:
    flash = st.session_state.pop("_flash", None)
    if not flash:
        return
    kind, message = flash
    if kind == "success":
        st.success(message)
    elif kind == "error":
        st.error(message)
    elif kind == "warning":
        st.warning(message)
    else:
        st.info(message)


def apply_chart_layout(figure: go.Figure, title: str) -> go.Figure:
    figure.update_layout(
        title=title,
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(family="IBM Plex Sans, Segoe UI, sans-serif", color=TEXT),
        margin=dict(l=16, r=16, t=48, b=16),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        colorway=CHART_COLORS,
    )
    figure.update_xaxes(showgrid=False, tickangle=-20, automargin=True)
    figure.update_yaxes(gridcolor="#E7E2F0", automargin=True)
    return figure


def bar_chart(frame: pd.DataFrame, x: str, y: str, title: str, color: str | None = None) -> go.Figure:
    figure = px.bar(frame, x=x, y=y, color=color, color_discrete_sequence=CHART_COLORS)
    return apply_chart_layout(figure, title)


def line_chart(frame: pd.DataFrame, x: str, y: str, title: str) -> go.Figure:
    figure = px.line(frame, x=x, y=y, markers=True, color_discrete_sequence=[PRIMARY_ACCENT])
    return apply_chart_layout(figure, title)


def pie_chart(frame: pd.DataFrame, names: str, values: str, title: str) -> go.Figure:
    figure = px.pie(
        frame,
        names=names,
        values=values,
        color=names,
        color_discrete_map=STATUS_COLORS,
        hole=0.45,
    )
    return apply_chart_layout(figure, title)


def histogram_chart(frame: pd.DataFrame, x: str, title: str) -> go.Figure:
    figure = px.histogram(frame, x=x, nbins=8, color_discrete_sequence=[PRIMARY_NAVY])
    return apply_chart_layout(figure, title)


def funnel_chart(frame: pd.DataFrame, title: str) -> go.Figure:
    figure = go.Figure(
        go.Funnel(
            y=frame["status"],
            x=frame["total"],
            marker=dict(color=[STATUS_COLORS.get(status, PRIMARY_NAVY) for status in frame["status"]]),
        )
    )
    return apply_chart_layout(figure, title)


def display_table(frame: pd.DataFrame, *, hide_index: bool = True) -> None:
    if frame.empty:
        render_empty_state("No records match the current filters.")
        return
    st.dataframe(frame, hide_index=hide_index, width="stretch")


def paginate_frame(frame: pd.DataFrame, *, key: str, page_size: int = 12) -> pd.DataFrame:
    """Return one page of a DataFrame and render a compact pager."""
    if frame.empty:
        return frame
    total_pages = max((len(frame) - 1) // page_size + 1, 1)
    pager_cols = st.columns([0.22, 0.78])
    page = pager_cols[0].number_input(
        "Page",
        min_value=1,
        max_value=total_pages,
        value=1,
        step=1,
        key=key,
    )
    start = (int(page) - 1) * page_size
    pager_cols[1].caption(
        f"Showing {start + 1}-{min(start + page_size, len(frame))} of {len(frame)} records"
    )
    return frame.iloc[start : start + page_size]


def drive_label(company: dict[str, Any]) -> str:
    return (
        f"{company['company_name']} · {company['job_role']} · "
        f"{company['drive_date']} · {float(company['package_lpa']):.2f} LPA"
    )


def render_login_intro() -> None:
    """Login branding is rendered by the login page without the college seal."""
    return None


def campus_image_path() -> Path | None:
    return CAMPUS_PATH if CAMPUS_PATH.exists() else None
