"""Secure Demo Shop build using parameterized SQLite queries.

This is the before/after comparison for the isolated SQLi lab. Logging is the
same sanitized JSONL format as app.py.
"""

from flask import Flask, g, render_template, request
import os
import sqlite3

from audit_logging import LOG_PATH, write_event


DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "shop.db")
app = Flask(__name__)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.after_request
def log_non_login_request(response):
    if not (request.path == "/login" and request.method == "POST"):
        write_event(request=request, event="HTTP_REQUEST", outcome="observed", status_code=response.status_code)
    return response


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    user = None
    status_code = 200

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        query = "SELECT id, username, is_admin FROM users WHERE username = ? AND password = ?"

        try:
            row = get_db().execute(query, (username, password)).fetchone()
        except sqlite3.Error:
            error = "Unable to complete the login request."
            status_code = 500
            row = None

        if row:
            user = {"id": row[0], "username": row[1], "is_admin": bool(row[2])}
            write_event(request=request, event="LOGIN_SUCCESS", outcome="success", status_code=status_code)
        else:
            if not error:
                error = "Invalid username or password."
            write_event(request=request, event="LOGIN_FAILED", outcome="failure", status_code=status_code)

    return render_template("login.html", error=error, user=user), status_code


@app.route("/search")
def search():
    q = request.args.get("q", "")
    results = []
    error = None

    if q:
        query = "SELECT name, description, price FROM products WHERE name LIKE ?"
        try:
            results = get_db().execute(query, (f"%{q}%",)).fetchall()
        except sqlite3.Error:
            error = "Unable to complete the search request."

    return render_template("search.html", q=q, results=results, error=error)


if __name__ == "__main__":
    print(f"Structured application events: {LOG_PATH}")
    app.run(host="0.0.0.0", port=5000, debug=False)
