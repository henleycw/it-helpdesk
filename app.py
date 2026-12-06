
import os
import sqlite3
from datetime import datetime
from flask import Flask, g, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "development-key")

DB_PATH = os.environ.get("DATABASE_PATH", "helpdesk.db")

STATUSES = ["Open", "In Progress", "Resolved"]
PRIORITIES = ["Low", "Medium", "High"]


def db():
    if "database" not in g:
        g.database = sqlite3.connect(DB_PATH)
        g.database.row_factory = sqlite3.Row
    return g.database


def init_db():
    connection = sqlite3.connect(DB_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            requester TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


@app.teardown_appcontext
def close_db(error=None):
    connection = g.pop("database", None)

    if connection is not None:
        connection.close()


@app.route("/")
def index():
    connection = db()

    counts = {
        "total": connection.execute(
            "SELECT COUNT(*) FROM tickets"
        ).fetchone()[0],

        "open": connection.execute(
            "SELECT COUNT(*) FROM tickets WHERE status='Open'"
        ).fetchone()[0],

        "progress": connection.execute(
            "SELECT COUNT(*) FROM tickets WHERE status='In Progress'"
        ).fetchone()[0],

        "resolved": connection.execute(
            "SELECT COUNT(*) FROM tickets WHERE status='Resolved'"
        ).fetchone()[0]
    }

    recent = connection.execute(
        "SELECT * FROM tickets ORDER BY id DESC LIMIT 5"
    ).fetchall()

    return render_template(
        "index.html",
        counts=counts,
        tickets=recent
    )


@app.route("/tickets")
def tickets():
    rows = db().execute(
        "SELECT * FROM tickets ORDER BY id DESC"
    ).fetchall()

    return render_template(
        "tickets.html",
        tickets=rows,
        statuses=STATUSES
    )


@app.route("/tickets/new", methods=["POST"])
def new_ticket():

    fields = [
        "title",
        "requester",
        "category",
        "priority",
        "description"
    ]

    values = [
        request.form.get(field, "").strip()
        for field in fields
    ]

    if not all(values):
        flash("Please complete every field.", "error")
        return redirect(url_for("index"))

    if values[3] not in PRIORITIES:
        flash("Choose a valid priority.", "error")
        return redirect(url_for("index"))

    db().execute(
        """INSERT INTO tickets
        (title, requester, category, priority,
        description, status, created_at)
        VALUES (?, ?, ?, ?, ?, 'Open', ?)""",

        (*values, datetime.now().strftime("%Y-%m-%d %H:%M"))
    )

    db().commit()

    flash("Ticket submitted successfully.", "success")

    return redirect(url_for("tickets"))


@app.route("/tickets/<int:ticket_id>/status", methods=["POST"])
def change_status(ticket_id):

    status = request.form.get("status", "")

    if status not in STATUSES:
        flash("Choose a valid status.", "error")
        return redirect(url_for("tickets"))

    result = db().execute(
        "UPDATE tickets SET status=? WHERE id=?",
        (status, ticket_id)
    )

    db().commit()

    if result.rowcount == 0:
        flash("Ticket not found.", "error")
    else:
        flash("Ticket status updated.", "success")

    return redirect(url_for("tickets"))


@app.route("/health")
def health():
    return {"status": "healthy"}, 200


if __name__ == "__main__":
    init_db()

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000"))
    )
