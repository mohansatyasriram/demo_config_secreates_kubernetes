import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import admin.app as admin_app


def test_admin_login(monkeypatch, tmp_path):

    monkeypatch.setattr(
        admin_app, "DB_PATH", str(tmp_path / "login.db")
    )

    admin_app.app.secret_key = "ci-test-secret"

    admin_app.init_db()
    admin_app.create_admin()

    client = admin_app.app.test_client()

    response = client.post("/login", data={
        "username": "admin",
        "password": "admin123"
    })

    assert response.status_code == 302


def test_invalid_login(monkeypatch, tmp_path):

    monkeypatch.setattr(
        admin_app, "DB_PATH", str(tmp_path / "login.db")
    )

    admin_app.app.secret_key = "ci-test-secret"

    admin_app.init_db()
    admin_app.create_admin()

    client = admin_app.app.test_client()

    response = client.post("/login", data={
        "username": "wrong",
        "password": "wrong"
    })

    assert response.status_code == 200
    assert b"Invalid username or password" in response.data