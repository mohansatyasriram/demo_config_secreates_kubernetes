import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import admin.app as admin_app
import dashboard.app as dashboard_app


def test_separate_databases(monkeypatch, tmp_path):

    admin_db = tmp_path / "login.db"
    people_db = tmp_path / "people.db"

    monkeypatch.setattr(admin_app, "DB_PATH", str(admin_db))
    monkeypatch.setattr(dashboard_app, "DB_PATH", people_db)

    admin_app.init_db()
    dashboard_app.init_db()

    # Check Admin database
    conn = sqlite3.connect(admin_db)

    admin_tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()

    conn.close()

    # Check Dashboard database
    conn = sqlite3.connect(people_db)

    people_tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()

    conn.close()

    assert ("admin",) in admin_tables
    assert ("people",) not in admin_tables

    assert ("people",) in people_tables
    assert ("admin",) not in people_tables