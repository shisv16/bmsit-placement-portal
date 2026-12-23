# BMSIT&M Placement Portal

The BMSIT&M Placement Portal is a Training and Placement Cell application for BMS Institute of Technology & Management. It provides separate College, Student, and Company workspaces for drives, eligibility, applications, and reporting.

The application stores data locally in `placement_drives.db` and does not require a paid API or API key.

## Features

- Redesigned sign-in screen with College, Student, and Company portals
- College dashboard with live KPIs, filters, charts, upcoming drives, and recent selections
- Company and drive management with search, date filters, applicant counts, and confirmed deletes
- Student directory with CGPA filters, placement status, history, and CSV export
- Eligibility engine using `student.cgpa >= drive.min_cgpa`
- Application tracking with status, company, and department filters
- Student portal for overview, available drives, applications, and profile
- Company portal for overview, drives, applicants, and results
- Analytics reports with median package, monthly trends, and CSV export

## Demo logins

| Portal | Username | Password |
| --- | --- | --- |
| College | `coordinator` | `Bmsit@2026` |
| Student | `1BY22CS001` | `Student@2026` |
| Company | `google` | `Company@2026` |

## Placement rate

Placement rate is defined as unique selected students divided by registered students. Selected applications are counted separately so a student with more than one offer is not double-counted in the student total.

## Technology stack

- Python 3.11+
- Streamlit
- SQLite
- Pandas
- Plotly
- Pytest

## Architecture

- `src/database.py` manages connections, transactions, and schema initialization
- `src/schema.py` defines tables, constraints, indexes, and schema versioning
- `src/auth.py` hashes passwords and authenticates portal users
- `src/eligibility.py` contains reusable eligibility explanations
- `src/repositories.py` contains parameterized SQL
- `src/services.py` implements placement workflows
- `src/analytics.py` calculates dashboard and report metrics from live records
- `src/ui_components.py` centralizes the design system
- `src/pages/` contains login and role-specific pages
- `app.py` initializes the database and routes users after login

## Database

Existing tables and records are preserved on startup. Schema initialization uses `CREATE TABLE IF NOT EXISTS` and additive migrations. Each `companies` row is one recruitment drive.

## Windows PowerShell setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/seed_demo.py
python -m streamlit run app.py
python -m pytest
```

If PowerShell activation is unavailable:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/seed_demo.py
.\.venv\Scripts\python.exe -m streamlit run app.py
.\.venv\Scripts\python.exe -m pytest
```

## macOS/Linux setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/seed_demo.py
python -m streamlit run app.py
python -m pytest
```

## Demo seeding

```powershell
python scripts/seed_demo.py
```

Seeding inserts missing records only and does not overwrite existing data.

## Verification

Latest executed test command: `python -m pytest`

Latest executed result: 29 passed.

## Known limitations

- Prototype authentication is local and intended for demonstration
- Eligibility is based only on CGPA
- Records with existing applications cannot be deleted
- Streamlit reruns the script on each interaction
