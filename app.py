"""Disha Hall — badminton court booking app.

Single-file Flask app. Database is a single SQLite file (``disha_hall.db``)
in the project root, initialized from ``schema.sql`` and seeded with six
courts on first run.

Run with::

    python app.py

Serves on http://0.0.0.0:5000 so any device on the same WiFi can reach it.
"""

import os
from datetime import date
import random
from flask import Flask, make_response, render_template, request

from database import get_db, init_db

app = Flask(__name__)
app.config["DATABASE"] = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "disha_hall.db"
)

# Operating hours and slot grid for the availability view.
OPENING_TIME = "08:00"
CLOSING_TIME = "22:00"
SLOT_STEP_MINUTES = 60

# Court placement modes. Defaults to 2 rows x 3 columns (grid).
PLACEMENT_MODES = ("2x3", "random")
DEFAULT_PLACEMENT = "2x3"
PLACEMENT_LABELS = {
    "2x3": "2 rows &times; 3 columns (grid)",
    "random": "Random scatter",
}


def generate_slots(start=OPENING_TIME, end=CLOSING_TIME, step_minutes=SLOT_STEP_MINUTES):
    """Return hourly slot start times between *start* and *end* (HH:MM)."""
    slots = []
    hour, minute = (int(part) for part in start.split(":"))
    end_hour, end_minute = (int(part) for part in end.split(":"))
    while (hour, minute) < (end_hour, end_minute):
        slots.append(f"{hour:02d}:{minute:02d}")
        total_minutes = hour * 60 + minute + step_minutes
        hour, minute = divmod(total_minutes, 60)
    return slots


SLOTS = generate_slots()


def random_positions(courts):
    """Deterministic scatter positions (in % of container) per court id."""
    positions = {}
    for court in courts:
        rng = random.Random(court["id"])
        positions[court["id"]] = {
            "left": f"{rng.uniform(0, 72)}%",
            "top": f"{rng.uniform(4, 86)}%",
        }
    return positions


@app.cli.command("init-db")
def init_db_command():
    """CLI command: initialize the database and seed the six courts."""
    init_db(app.config["DATABASE"])
    print("Initialized the database.")


# Seed on first run so `python app.py` works out of the box.
if not os.path.exists(app.config["DATABASE"]):
    init_db(app.config["DATABASE"])


@app.route("/")
def index():
    """Home page: court grid + availability by date.

    Reads the placement mode setting (query param or cookie, default ``2x3``)
    and the selected date (default today), queries the courts and the slots
    already booked for that date, and renders ``index.html`` with the courts
    laid out in the chosen placement mode.
    """
    placement = request.args.get("placement") or request.cookies.get("placement")
    if placement not in PLACEMENT_MODES:
        placement = DEFAULT_PLACEMENT

    selected_date = request.args.get("date")
    try:
        date.fromisoformat(selected_date)
    except (TypeError, ValueError):
        selected_date = date.today().isoformat()

    conn = get_db(app.config["DATABASE"])
    try:
        courts = conn.execute(
            "SELECT id, name FROM courts WHERE is_active = 1 ORDER BY id"
        ).fetchall()
        booked_rows = conn.execute(
            "SELECT court_id, start_time FROM bookings WHERE date = ?",
            (selected_date,),
        ).fetchall()
    finally:
        conn.close()

    booked_by_court = {}
    for row in booked_rows:
        booked_by_court.setdefault(row["court_id"], set()).add(row["start_time"])

    availability = {
        court["id"]: [
            slot for slot in SLOTS if slot not in booked_by_court.get(court["id"], set())
        ]
        for court in courts
    }

    response = make_response(
        render_template(
            "index.html",
            courts=courts,
            availability=availability,
            placement_mode=placement,
            placement_label=PLACEMENT_LABELS[placement],
            positions=random_positions(courts),
            selected_date=selected_date,
            today=date.today().isoformat(),
        )
    )
    response.set_cookie("placement", placement, max_age=60 * 60 * 24 * 365)
    return response


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
