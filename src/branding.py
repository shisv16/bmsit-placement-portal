"""BMSIT&M institutional branding and design tokens."""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"

COLLEGE_NAME = "BMS Institute of Technology & Management"
COLLEGE_SHORT = "BMSIT&M"
COLLEGE_TAGLINE = "Training & Placement Cell"
APP_NAME = "BMSIT&M Placement Portal"
CAMPUS_ADDRESS = (
    "Doddaballapur Main Road, Avalahalli, Yelahanka, Bengaluru – 560119"
)
PLACEMENT_EMAIL = "placement@bmsit.in"
PLACEMENT_PHONE = "080-68730426"
WEBSITE = "https://bmsit.ac.in/"

# Palette drawn from the BMSIT&M seal: indigo navy, seal purple, and cool stone.
PRIMARY_NAVY = "#1C2454"
DEEP_NAVY = "#12183A"
PRIMARY_ACCENT = "#6A5A9B"
SECONDARY_TEAL = "#1F7A72"
BACKGROUND = "#F4F2F8"
SURFACE = "#FFFFFF"
SURFACE_TINT = "#EEEAF6"
TEXT = "#1A1F36"
MUTED = "#5C6478"
BORDER = "#DDD8E8"
SUCCESS = "#1B7A45"
WARNING = "#B45309"
ERROR = "#B42318"
SIDEBAR_TEXT = "#F4F1FA"
SIDEBAR_MUTED = "#C9C3DC"

# Backward-compatible aliases used by existing modules.
NAVY = PRIMARY_NAVY
PURPLE = PRIMARY_ACCENT
ACCENT = ERROR

SPACE_1 = "8px"
SPACE_2 = "16px"
SPACE_3 = "24px"
RADIUS = "12px"

LOGO_PATH = ASSETS_DIR / "bmsit_logo.jpg"
SEAL_PATH = ASSETS_DIR / "bmsit_og.png"
CAMPUS_PATH = ASSETS_DIR / "campus_placement.jpg"
NAAC_PATH = ASSETS_DIR / "naac.png"
NBA_PATH = ASSETS_DIR / "nba.png"
VTU_PATH = ASSETS_DIR / "vtu.png"

PLACEMENT_TEAM = (
    {"name": "Dr. Saneesh Cleatus T", "role": "Dean – Career Guidance"},
    {"name": "Dr. Ambika R Subhash", "role": "Training & Placement Officer"},
    {"name": "Dr. Dankan Gowda V", "role": "Deputy Placement Officer"},
    {"name": "Dr. Chandrashekharappa Agasnalli", "role": "Deputy Placement Officer"},
    {"name": "Dr. Keerthi Kumar N", "role": "Deputy Placement Officer"},
    {"name": "Mr. Sanjay M Belgaonkar", "role": "Deputy Placement Officer"},
)

DEMO_CREDENTIALS = (
    {"role": "College", "username": "coordinator", "password": "Bmsit@2026"},
    {"role": "College", "username": "faculty.cse", "password": "Bmsit@2026"},
    {"role": "Student", "username": "1BY22CS001", "password": "Student@2026"},
    {"role": "Company", "username": "google", "password": "Company@2026"},
)

PORTAL_GUIDANCE = {
    "College": "Use your placement-cell username to manage drives, students, and reports.",
    "Student": "Sign in with your USN to review eligibility, apply, and track outcomes.",
    "Company": "Sign in with your recruiter username to review drives and applicants.",
}

PORTAL_USERNAME_LABEL = {
    "College": "Username",
    "Student": "USN",
    "Company": "Company username",
}

ROLE_WORKSPACE = {
    "college": "College workspace",
    "student": "Student workspace",
    "company": "Recruiter workspace",
}
