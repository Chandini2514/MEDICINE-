"""
Background service that monitors scheduled medicine reminders and shows
notifications at the configured time.

Run this script in the background alongside app.py.
"""

import importlib
import sqlite3
from datetime import datetime
from pathlib import Path
import time

try:
    wmi = importlib.import_module("wmi")
except ImportError:
    wmi = None

DB_PATH = Path(__file__).parent / "reminders.db"

ToastNotifier = None
try:
    win10toast = importlib.import_module("win10toast")
    ToastNotifier = win10toast.ToastNotifier
except ImportError:
    ToastNotifier = None

DAY_NAMES = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def get_active_reminders():
    """Fetch all active medicine reminders from the database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT id, title, time, days, active FROM reminders WHERE active=1')
        reminders = []
        for row in c.fetchall():
            reminders.append({
                'id': row[0],
                'title': row[1],
                'time': row[2],
                'days': row[3] or "",
                'active': bool(row[4])
            })
        conn.close()
        return reminders
    except Exception as e:
        print(f"Error fetching reminders: {e}")
        return []


def parse_days(days):
    if not days:
        return []
    if isinstance(days, (list, tuple, set)):
        return [str(d).strip().lower() for d in days if str(d).strip()]
    return [d.strip().lower() for d in str(days).split(",") if d.strip()]


def should_trigger_reminder(reminder, now=None):
    """Return True when the reminder should fire right now."""
    if not reminder or not reminder.get("active", True):
        return False

    time_value = reminder.get("time", "")
    if not time_value:
        return False

    try:
        hour, minute = [int(part) for part in str(time_value).split(":", 1)]
    except (ValueError, TypeError):
        return False

    current_time = now or datetime.now()
    if current_time.hour != hour or current_time.minute != minute:
        return False

    selected_days = parse_days(reminder.get("days", ""))
    if not selected_days:
        return True

    return DAY_NAMES[current_time.weekday()] in selected_days


def show_shutdown_reminder(reminder=None):
    """Show medicine reminders before shutdown or at the scheduled time."""
    reminders = [reminder] if reminder else get_active_reminders()

    if not reminders:
        message = "Remember to take your medicine before closing!"
    else:
        reminder_list = "\n".join([f"• {r['title']} at {r['time']}" for r in reminders])
        message = f"Remember to take your medicine:\n\n{reminder_list}"

    try:
        toaster = ToastNotifier()
        toaster.show_toast(
            "Medicine Reminder",
            message,
            duration=10,
            threaded=True
        )
    except Exception as e:
        print(f"Error showing notification: {e}")


def monitor_scheduled_reminders():
    """Poll the database every 10 seconds and show notifications at the scheduled time."""
    print("Scheduled reminder monitor started. Waiting for active reminders...")
    last_minute = None
    notified_ids = set()

    while True:
        try:
            now = datetime.now()
            current_minute = now.strftime("%Y-%m-%d %H:%M")
            if current_minute != last_minute:
                last_minute = current_minute
                notified_ids.clear()

            for reminder in get_active_reminders():
                if should_trigger_reminder(reminder, now) and reminder['id'] not in notified_ids:
                    print(f"Reminder triggered: {reminder['title']} at {reminder['time']}")
                    show_shutdown_reminder(reminder)
                    notified_ids.add(reminder['id'])

            time.sleep(10)
        except KeyboardInterrupt:
            print("Shutdown reminder service stopped.")
            break
        except Exception as e:
            print(f"Error in reminder monitor: {e}")
            time.sleep(10)


if __name__ == '__main__':
    print("Medicine Shutdown Reminder Service Starting...")
    print(f"Database path: {DB_PATH}")

    try:
        monitor_scheduled_reminders()
    except KeyboardInterrupt:
        print("\nShutdown reminder service stopped by user.")
