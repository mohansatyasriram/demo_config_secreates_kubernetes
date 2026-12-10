import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import admin.app as admin_app
import dashboard.app as dashboard_app


def test_add_and_display_person(monkeypatch, tmp_path):

    monkeypatch.setattr(
        dashboard_app, "DB_PATH", tmp_path / "people.db"
    )

    dashboard_app.app.secret_key = "ci-test-secret"

    dashboard_app.init_db()

    client = dashboard_app.app.test_client()

    with client.session_transaction() as session:
        session["admin"] = "admin"

    response = client.post("/dashboard/add", data={
        "name": "John",
        "email": "john@example.com",
        "age": "25",
        "city": "Hyderabad"
    })

    assert response.status_code == 302

    response = client.get("/dashboard")

    assert response.status_code == 200
    assert b"John" in response.data


def test_admin_dashboard_connection(monkeypatch, tmp_path):

    monkeypatch.setattr(
        admin_app, "DB_PATH", str(tmp_path / "login.db")
    )

    monkeypatch.setattr(
        dashboard_app, "DB_PATH", tmp_path / "people.db"
    )

    admin_app.app.secret_key = "ci-test-secret"
    dashboard_app.app.secret_key = "ci-test-secret"

    admin_app.init_db()
    admin_app.create_admin()
    dashboard_app.init_db()

    # Login through Admin
    admin_client = admin_app.app.test_client()

    admin_client.post("/login", data={
        "username": "admin",
        "password": "admin123"
    })

    # Transfer the signed session cookie to Dashboard
    cookie = admin_client.get_cookie("session")

    dashboard_client = dashboard_app.app.test_client()
    dashboard_client.set_cookie("session", cookie.value)

    response = dashboard_client.get("/dashboard")

    assert response.status_code == 200