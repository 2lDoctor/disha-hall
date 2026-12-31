import os

import pytest


def test_database_creates_tables_and_seeds_six_courts(tmp_path):
    from app import init_db, get_db

    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    conn = get_db(db_path)
    try:
        courts = conn.execute("SELECT id, name FROM courts ORDER BY id").fetchall()
        assert len(courts) == 6
        assert [row[1] for row in courts] == [
            "Court 1",
            "Court 2",
            "Court 3",
            "Court 4",
            "Court 5",
            "Court 6",
        ]
    finally:
        conn.close()


def test_database_schema_has_expected_tables(tmp_path):
    from app import init_db, get_db

    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    conn = get_db(db_path)
    try:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        assert {"courts", "bookings", "payments"} <= tables
    finally:
        conn.close()


def test_unique_constraint_prevents_double_booking(tmp_path):
    from app import init_db, get_db

    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    conn = get_db(db_path)
    try:
        conn.execute(
            "INSERT INTO courts (name, is_active) VALUES ('Court 1', 1)"
        )
        conn.execute(
            "INSERT INTO bookings "
            "(court_id, date, start_time, end_time, customer_name) "
            "VALUES (1, '2026-01-15', '10:00', '11:00', 'Alice')"
        )
        conn.commit()
        with pytest.raises(Exception):
            conn.execute(
                "INSERT INTO bookings "
                "(court_id, date, start_time, end_time, customer_name) "
                "VALUES (1, '2026-01-15', '10:00', '11:00', 'Bob')"
            )
            conn.commit()
    finally:
        conn.close()


@pytest.fixture
def client(tmp_path):
    from app import app, init_db

    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    app.config["DATABASE"] = db_path
    app.testing = True
    with app.test_client() as client:
        yield client


def test_home_renders_court_grid(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Court 1" in html
    assert "Court 6" in html
    assert "placement" in html.lower()  # placement mode selector present


def test_home_placement_defaults_to_2x3(client):
    response = client.get("/")
    html = response.get_data(as_text=True)
    assert "2x3" in html  # default placement shown/selected
