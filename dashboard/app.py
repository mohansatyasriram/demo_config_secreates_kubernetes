import os
import sqlite3
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, session
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY", "demo-secret-key")

PORT = int(os.getenv("DASHBOARD_PORT", 5002))
ADMIN_URL = os.getenv("ADMIN_URL", "http://localhost:5001")

DB_PATH = BASE_DIR / "database" / "people.db"


# Database connection
def get_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


# Create database table
def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS people (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            age INTEGER NOT NULL,
            city TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Check admin login
def login_required():
    if "admin" not in session:
        return False
    return True


# Dashboard - Display people
@app.route("/dashboard")
def dashboard():

    if not login_required():
        return redirect(ADMIN_URL)

    conn = get_db()

    people = conn.execute(
        "SELECT * FROM people ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("dashboard.html", people=people)


# Add person
@app.route("/dashboard/add", methods=["GET", "POST"])
def add_person():

    if not login_required():
        return redirect(ADMIN_URL)

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        age = request.form["age"]
        city = request.form["city"]

        conn = get_db()

        conn.execute(
            "INSERT INTO people (name, email, age, city) VALUES (?, ?, ?, ?)",
            (name, email, age, city)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("dashboard"))

    return render_template("add_person.html")


# Logout
@app.route("/dashboard/logout")
def logout():

    session.clear()

    return redirect(ADMIN_URL)


if __name__ == "__main__":

    init_db()

    app.run(
        host="0.0.0.0",
        port=PORT,
        debug=False
    )