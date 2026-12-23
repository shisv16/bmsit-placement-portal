"""SQLite schema definitions for the BMSIT&M Placement Portal.

Each row in ``companies`` represents a single recruitment drive. Repeat
campus visits are stored as additional company rows with a new drive date
and, when needed, a different job role or package.
"""

from __future__ import annotations

COMPANIES_TABLE = """
CREATE TABLE IF NOT EXISTS companies (
    company_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    job_role TEXT NOT NULL,
    package_lpa REAL NOT NULL CHECK (package_lpa > 0),
    min_cgpa REAL NOT NULL CHECK (min_cgpa >= 0 AND min_cgpa <= 10),
    drive_date TEXT NOT NULL,
    first_year_ctc REAL,
    base_lpa REAL,
    hired_count INTEGER DEFAULT 0,
    notes TEXT,
    sector TEXT,
    website TEXT,
    job_description TEXT
)
"""

STUDENTS_TABLE = """
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    usn TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    cgpa REAL NOT NULL CHECK (cgpa >= 0 AND cgpa <= 10)
)
"""

DRIVE_APPLICATIONS_TABLE = """
CREATE TABLE IF NOT EXISTS drive_applications (
    application_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'Applied'
        CHECK (status IN ('Applied', 'Shortlisted', 'Selected', 'Rejected')),
    applied_date TEXT NOT NULL,
    FOREIGN KEY (company_id) REFERENCES companies (company_id),
    FOREIGN KEY (student_id) REFERENCES students (student_id),
    UNIQUE (company_id, student_id)
)
"""

USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('college', 'student', 'company')),
    display_name TEXT NOT NULL,
    email TEXT,
    student_id INTEGER,
    company_name TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (student_id) REFERENCES students (student_id)
)
"""

JOB_LISTINGS_TABLE = """
CREATE TABLE IF NOT EXISTS job_listings (
    listing_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    package_lpa REAL NOT NULL CHECK (package_lpa > 0),
    min_cgpa REAL NOT NULL CHECK (min_cgpa >= 0 AND min_cgpa <= 10),
    location TEXT NOT NULL,
    deadline TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Open' CHECK (status IN ('Open', 'Closed')),
    created_by INTEGER,
    created_at TEXT NOT NULL,
    FOREIGN KEY (created_by) REFERENCES users (user_id)
)
"""

NOTICES_TABLE = """
CREATE TABLE IF NOT EXISTS notices (
    notice_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    audience TEXT NOT NULL CHECK (audience IN ('all', 'college', 'student', 'company')),
    created_at TEXT NOT NULL
)
"""

BATCH_STATISTICS_TABLE = """
CREATE TABLE IF NOT EXISTS batch_statistics (
    stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_year TEXT NOT NULL,
    program TEXT NOT NULL,
    registered INTEGER NOT NULL,
    placed INTEGER NOT NULL,
    placed_pct REAL NOT NULL,
    median_ctc REAL,
    avg_ctc REAL,
    max_ctc REAL,
    min_ctc REAL,
    median_first_year REAL,
    avg_first_year REAL,
    max_first_year REAL,
    min_first_year REAL,
    median_base REAL,
    avg_base REAL,
    max_base REAL,
    min_base REAL,
    UNIQUE (batch_year, program)
)
"""

COMPANY_EXTRA_COLUMNS = {
    "first_year_ctc": "REAL",
    "base_lpa": "REAL",
    "hired_count": "INTEGER DEFAULT 0",
    "notes": "TEXT",
    "sector": "TEXT",
    "website": "TEXT",
    "job_description": "TEXT",
}

INDEXES = (
    "CREATE INDEX IF NOT EXISTS idx_companies_name ON companies (company_name)",
    "CREATE INDEX IF NOT EXISTS idx_companies_drive_date ON companies (drive_date)",
    "CREATE INDEX IF NOT EXISTS idx_students_department ON students (department)",
    "CREATE INDEX IF NOT EXISTS idx_students_name ON students (name)",
    "CREATE INDEX IF NOT EXISTS idx_applications_company ON drive_applications (company_id)",
    "CREATE INDEX IF NOT EXISTS idx_applications_student ON drive_applications (student_id)",
    "CREATE INDEX IF NOT EXISTS idx_applications_status ON drive_applications (status)",
    "CREATE INDEX IF NOT EXISTS idx_applications_applied_date ON drive_applications (applied_date)",
    "CREATE INDEX IF NOT EXISTS idx_users_role ON users (role)",
    "CREATE INDEX IF NOT EXISTS idx_listings_company ON job_listings (company_name)",
    "CREATE INDEX IF NOT EXISTS idx_listings_status ON job_listings (status)",
)

SCHEMA_META_TABLE = """
CREATE TABLE IF NOT EXISTS schema_meta (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL
)
"""

CURRENT_SCHEMA_VERSION = 3

SCHEMA_STATEMENTS = (
    COMPANIES_TABLE,
    STUDENTS_TABLE,
    DRIVE_APPLICATIONS_TABLE,
    USERS_TABLE,
    JOB_LISTINGS_TABLE,
    NOTICES_TABLE,
    BATCH_STATISTICS_TABLE,
    SCHEMA_META_TABLE,
    *INDEXES,
)
