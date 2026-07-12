from pathlib import Path
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import sqlite3

DB_PATH = Path(__file__).parent / "reminders.db"

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = 'change-me-to-a-secure-secret'
app.config['VALID_USER'] = {'username': 'admin', 'password': 'admin'}


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get('user'):
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped_view


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            time TEXT NOT NULL,
            days TEXT,
            active INTEGER DEFAULT 1
        )
        """
    )
    conn.commit()
    conn.close()


def dict_from_row(row):
    return {"id": row[0], "title": row[1], "time": row[2], "days": row[3] or "", "active": bool(row[4])}


# Initialize DB at module import time to avoid decorator issues
init_db()


@app.route('/')
@login_required
def index():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if username and password:
            session['user'] = username
            return redirect(url_for('index'))
        error = 'Enter both username and password to sign in.'
    return render_template('login.html', error=error)


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))


@app.route('/api/reminders', methods=['GET', 'POST'])
@login_required
def reminders():
    if request.method == 'GET':
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT id, title, time, days, active FROM reminders')
        rows = [dict_from_row(r) for r in c.fetchall()]
        conn.close()
        return jsonify(rows)

    # POST -> create
    data = request.get_json() or {}
    title = data.get('title', '').strip()
    time = data.get('time', '').strip()
    days = data.get('days', '')
    if not title or not time:
        return jsonify({'error': 'title and time required'}), 400

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO reminders (title, time, days, active) VALUES (?, ?, ?, ?)', (title, time, days, 1))
    conn.commit()
    rid = c.lastrowid
    conn.close()
    return jsonify({'id': rid}), 201


@app.route('/api/reminders/<int:rid>', methods=['DELETE', 'PUT'])
@login_required
def reminder_item(rid):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if request.method == 'DELETE':
        c.execute('DELETE FROM reminders WHERE id=?', (rid,))
        conn.commit()
        conn.close()
        return ('', 204)

    # PUT -> update active state or full update
    data = request.get_json() or {}
    if 'active' in data:
        active = 1 if data.get('active') else 0
        c.execute('UPDATE reminders SET active=? WHERE id=?', (active, rid))
        conn.commit()
        conn.close()
        return ('', 204)

    title = data.get('title')
    time = data.get('time')
    days = data.get('days')
    if title is None and time is None and days is None:
        conn.close()
        return jsonify({'error': 'no fields to update'}), 400

    if title is not None:
        c.execute('UPDATE reminders SET title=? WHERE id=?', (title, rid))
    if time is not None:
        c.execute('UPDATE reminders SET time=? WHERE id=?', (time, rid))
    if days is not None:
        c.execute('UPDATE reminders SET days=? WHERE id=?', (days, rid))
    conn.commit()
    conn.close()
    return ('', 204)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
