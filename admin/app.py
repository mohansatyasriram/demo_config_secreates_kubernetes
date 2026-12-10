import os
import sqlite3

from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY", "demo-secret-key")
DASHBOARD_URL = os.getenv("DASHBOARD_URL")
ADMIN_PORT = int(os.getenv("ADMIN_PORT", 5001))
# Database configuration
DB_PATH = "database/login.db"


# Create database and table
def init_db():
    os.makedirs("database", exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Create first admin account
def create_admin():
    conn = sqlite3.connect(DB_PATH)

    username = "admin"
    password = "admin123"

    existing = conn.execute(
        "SELECT * FROM admin WHERE username = ?", (username,)
    ).fetchone()

    if not existing:
        conn.execute(
            "INSERT INTO admin (username, password) VALUES (?, ?)",
            (username, generate_password_hash(password))
        )

    conn.commit()
    conn.close()


# Login page
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DB_PATH)

        admin = conn.execute(
            "SELECT * FROM admin WHERE username = ?", (username,)
        ).fetchone()

        conn.close()

        if admin and check_password_hash(admin[2], password):

            session["admin"] = username

            return redirect(DASHBOARD_URL)

        return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")


# Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


if __name__ == "__main__":

    init_db()
    create_admin()

    app.run(
        host="0.0.0.0",
        port=ADMIN_PORT,
        debug=False
    )