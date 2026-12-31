# disha-hall

Badminton court booking web app — Python + Flask + SQLite. No Node, no build
step. Runs on any device on the same WiFi via one URL, addable to mobile home
screens.

## Run locally

```bash
# Create virtual environment and install dependencies
uv venv
uv pip install -r requirements.txt

# Run the app
python app.py
```

Or with uv:

```bash
uv run python app.py
```

The app serves on `http://0.0.0.0:5000`. From another device on the same WiFi,
open `http://<host-ip>:5000`.

## Database

The SQLite database (`disha_hall.db`) is created and seeded with 6 courts on
first run. To (re)initialize:

```bash
flask init-db
```

## Tests

```bash
uv pip install pytest
pytest tests/test_app.py
```
