import unittest
from datetime import datetime

from shutdown_reminder import should_trigger_reminder


class ReminderTriggerTests(unittest.TestCase):
    def test_matches_current_time_when_no_days_are_set(self):
        reminder = {"id": 1, "title": "Vitamin", "time": "08:30", "days": "", "active": True}
        now = datetime(2024, 1, 10, 8, 30)  # Wednesday
        self.assertTrue(should_trigger_reminder(reminder, now))

    def test_skips_when_day_does_not_match(self):
        reminder = {"id": 2, "title": "Vitamin", "time": "08:30", "days": "mon", "active": True}
        now = datetime(2024, 1, 10, 8, 30)  # Wednesday
        self.assertFalse(should_trigger_reminder(reminder, now))

    def test_matches_selected_day(self):
        reminder = {"id": 3, "title": "Vitamin", "time": "08:30", "days": "wed", "active": True}
        now = datetime(2024, 1, 10, 8, 30)  # Wednesday
        self.assertTrue(should_trigger_reminder(reminder, now))


if __name__ == "__main__":
    unittest.main()
