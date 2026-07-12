# Medicine Reminder

Simple Flask-backed medicine reminder app. Runs on localhost and stores reminders in a local SQLite database.

Quick start:

1. Create a virtualenv and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

2. Run the app:

```bash
python app.py
```

3. Open http://127.0.0.1:5000 in your browser. Allow notifications when prompted.

Notes:
- The app uses client-side checks (every 30s) to trigger browser notifications at the scheduled `HH:MM` time. For consistent notifications use the app in a browser tab or run as a PWA / on localhost (notifications require permission).
- Data is stored in `reminders.db` in the project folder.
