# AI-Assisted Development Notes

## 1. Project objective

Build a production-quality Placement Drive Management System for a college placement cell. The application manages company drives, student records, eligibility checks, applications, shortlisting, and placement statistics, and is suitable for a college project demonstration.

A later revision rebranded the prototype as the BMSIT&M Placement Portal, added login, and split the product into college, student, and company portals. Company seed data was replaced with the supplied BMSIT&M CTC sheet.

A further polish revision redesigned the sign-in screen, compacted navigation, expanded dashboard KPIs, and upgraded the student and company workflows while preserving existing database records.

## 2. Requirement analysis

The mandatory stack is Python 3.11+, Streamlit, SQLite, Pandas, Plotly, Pytest, and a local virtual environment. The database file must be `placement_drives.db`.

The supplied schema treats each `companies` row as one recruitment drive. Repeat campus visits are stored as additional rows with a new drive date and, when needed, a different role or package.

Core rules implemented from the requirements:

- CGPA must be between 0 and 10 inclusive
- USN values must be unique
- A student is eligible when `student.cgpa >= company.min_cgpa`
- A student cannot apply twice to the same drive
- Eligibility is rechecked at registration
- Application status defaults to Applied and may later become Shortlisted, Selected, or Rejected
- Analytics must be calculated from live database records
- Demo seeding must be repeatable and must not overwrite existing user data

## 3. Architecture decisions

The application uses a layered structure:

- `src/database.py` and `src/schema.py` own connections, transactions, and schema creation
- `src/repositories.py` owns parameterized SQL
- `src/validators.py` owns input rules
- `src/services.py` owns placement workflows
- `src/analytics.py` owns dashboard and report queries
- `src/ui_components.py` and `src/pages/` own the Streamlit interface
- `app.py` initializes the database and routes sidebar navigation

This keeps SQL and business rules out of page files and makes the Pytest suite able to exercise services against temporary databases.

SQLite connections always enable `PRAGMA foreign_keys = ON`. Schema initialization uses `CREATE TABLE IF NOT EXISTS`, so existing records are preserved.

Deletes are blocked when applications still reference a company or student. That preserves history and avoids orphaned application rows.

## 4. Database design

Tables:

- `companies(company_id, company_name, job_role, package_lpa, min_cgpa, drive_date)`
- `students(student_id, usn, name, department, cgpa)`
- `drive_applications(application_id, company_id, student_id, status, applied_date)`

Constraints and indexes:

- Primary keys on all three tables
- Unique `students.usn`
- Unique `(company_id, student_id)` on applications
- Check constraints for package, CGPA, and status
- Foreign keys from applications to companies and students
- Indexes on names, departments, drive dates, application status, and foreign keys

Dates are stored as ISO-8601 `YYYY-MM-DD` strings.

## 5. AI capabilities used

The implementation used Cursor agent capabilities for:

- Workspace inspection
- Multi-file creation and editing
- Terminal execution
- Virtual environment creation
- Dependency installation
- Pytest execution
- Streamlit launch
- Browser preview of the running application
- Project rule creation

No paid AI API or API key is required to run PlacementHub.

## 6. Example development prompts

The original project request asked for a complete Placement Drive Management System with six pages, SQLite persistence, demo data, tests, and documentation.

Follow-up implementation decisions were made from that request, including:

- Treat each company record as one drive
- Keep database operations out of UI modules
- Use temporary SQLite files for tests
- Seed demo data only when matching records are missing

## 7. Implementation workflow

1. Inspected the empty workspace
2. Confirmed that Python 3.11 was not installed, then installed Python 3.11.9
3. Created the package structure, schema, repositories, validators, services, and analytics
4. Built the six Streamlit pages and shared UI components
5. Added the repeatable demo seed script
6. Wrote Pytest coverage and executed it
7. Launched Streamlit and verified the pages in the browser
8. Fixed issues found during testing and preview
9. Wrote README, Cursor rules, and this development note

## 8. Testing methodology

Tests use temporary SQLite databases created by Pytest fixtures. They do not run against `placement_drives.db`.

Executed command:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Latest executed result after the BMSIT&M portal revision: 27 passed.

Latest executed result after the visual and workflow polish revision: 29 passed.

Covered areas:

- Database initialization and data preservation
- Company and student creation and editing
- Duplicate USN rejection
- Invalid CGPA rejection
- Eligibility boundary conditions
- Ineligible application rejection
- Duplicate application rejection
- Status updates and invalid status handling
- Analytics calculations
- CSV export content
- Foreign key behavior
- Demo seed repeatability
- Streamlit page rendering through AppTest

## 9. Actual issues encountered and fixes

1. Python 3.11 was missing on the development machine. Python 3.11.9 was installed so the documented `py -3.11` commands work.
2. The first Streamlit AppTest failed because a relative `app.py` path was resolved against the `tests/` directory. The test now uses an absolute path.
3. Streamlit 1.69 warned that `use_container_width` is deprecated. Charts and tables now use `width="stretch"`.
4. Streamlit tabs reset to the first tab after search reruns. Tabs now use a widget `key` so the selected tab is preserved.
5. An early department-statistics date filter was rewritten to join students against a filtered application subquery, so department totals stay correct when company or date filters are applied.
6. Browser verification added one temporary company and one temporary application. Those verification records were removed afterward so the demo database returned to 10 companies, 40 students, and 42 applications.

7. The BMSIT&M revision added login, three portals, official logo assets, and company CTC seed data from the supplied placement sheet. The previous fictional recruiter seed was replaced.

## 10. Current limitations

- The application is a local single-user prototype without authentication
- Eligibility uses CGPA only
- Records with existing applications cannot be deleted
- Repeat recruiter visits are stored as separate drive rows
- Streamlit text search applies on Enter
- The Streamlit Deploy control remains visible in the header

## 11. Future enhancements

- User authentication for placement officers
- Additional eligibility rules such as backlog limits or department restrictions
- Parent company records with multiple drive visits
- Email or notice generation for shortlisted students
- Hosted deployment with a managed database
