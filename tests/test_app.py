"""Streamlit smoke tests for login and portal rendering."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

from scripts.seed_demo import seed_demo_data

APP_PATH = Path(__file__).resolve().parent.parent / "app.py"


def _login(app: AppTest, portal: str, username: str, password: str) -> AppTest:
    app.run()
    app.segmented_control(key="login_portal").set_value(portal).run()
    app.text_input[0].set_value(username)
    app.text_input[1].set_value(password)
    app.button[0].click().run()
    return app


def test_login_page_renders(tmp_path: Path, monkeypatch) -> None:
    db_path = tmp_path / "app_test.db"
    monkeypatch.setenv("PLACEMENT_DB_PATH", str(db_path))
    seed_demo_data(db_path)

    app = AppTest.from_file(str(APP_PATH), default_timeout=30)
    app.run()
    assert not app.exception
    assert any("Sign in" in str(item.value) for item in app.markdown) or app.button


def test_college_portal_pages_render(tmp_path: Path, monkeypatch) -> None:
    db_path = tmp_path / "app_test.db"
    monkeypatch.setenv("PLACEMENT_DB_PATH", str(db_path))
    seed_demo_data(db_path)

    app = AppTest.from_file(str(APP_PATH), default_timeout=50)
    _login(app, "College", "coordinator", "Bmsit@2026")
    assert not app.exception
    sidebar_labels = [list(radio.options) for radio in app.sidebar.radio]
    assert sidebar_labels
    assert "Reports" in sidebar_labels[0]
    assert "Drives" in sidebar_labels[0]
    for page_name in sidebar_labels[0]:
        app.sidebar.radio[0].set_value(page_name).run()
        assert not app.exception, f"{page_name} raised an exception"


def test_student_and_company_portals_render(tmp_path: Path, monkeypatch) -> None:
    db_path = tmp_path / "app_test.db"
    monkeypatch.setenv("PLACEMENT_DB_PATH", str(db_path))
    seed_demo_data(db_path)

    student_app = AppTest.from_file(str(APP_PATH), default_timeout=40)
    _login(student_app, "Student", "1BY22CS001", "Student@2026")
    assert not student_app.exception
    for page_name in [list(radio.options) for radio in student_app.sidebar.radio][0]:
        student_app.sidebar.radio[0].set_value(page_name).run()
        assert not student_app.exception, f"{page_name} raised an exception"

    company_app = AppTest.from_file(str(APP_PATH), default_timeout=40)
    _login(company_app, "Company", "google", "Company@2026")
    assert not company_app.exception
    for page_name in [list(radio.options) for radio in company_app.sidebar.radio][0]:
        company_app.sidebar.radio[0].set_value(page_name).run()
        assert not company_app.exception, f"{page_name} raised an exception"
