"""Disha Hall — badminton court booking app.

Single-file Flask app. Database is a single SQLite file (``disha_hall.db``)
in the project root, initialized from ``schema.sql`` and seeded with six
courts on first run.

Run with::

    python app.py

Serves on http://0.0.0.0:5000 so any device on the same WiFi can reach it.
"""

import os
from flask import Flask

from database import get_db, init_db

app = Flask(__name__)
app.config["DATABASE"] = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "disha_hall.db"
)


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
    return "Disha Hall - Badminton Court Booking"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
