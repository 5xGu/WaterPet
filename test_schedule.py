import unittest
from datetime import datetime

from schedule import DEFAULTS, next_reminder


def at(h, m=0, day=10):
    return datetime(2026, 12, day, h, m)


class NextReminder(unittest.TestCase):
    def test_interval(self):
        self.assertEqual(next_reminder(at(9), DEFAULTS), at(9, 45))

    def test_evening_moves_to_next_morning(self):
        self.assertEqual(next_reminder(at(15, 30), DEFAULTS), at(8, day=11))

    def test_early_morning_waits_for_start(self):
        self.assertEqual(next_reminder(at(5), DEFAULTS), at(8))

    def test_fixed_time_wins_if_earlier(self):
        self.assertEqual(next_reminder(at(9), {**DEFAULTS, "times": ["09:10"]}), at(9, 10))

    def test_night_shift_window(self):
        cfg = {**DEFAULTS, "active_from": "22:00", "active_to": "06:00"}
        self.assertEqual(next_reminder(at(23, 30), cfg), at(0, 15, day=11))

    def test_nothing_configured(self):
        self.assertIsNone(next_reminder(at(9), {**DEFAULTS, "use_interval": False}))


if __name__ == "__main__":
    unittest.main()
