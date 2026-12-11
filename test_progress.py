import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

import progress
from schedule import DEFAULTS

TODAY = date(2026, 12, 11)


def at(h, m=0):
    return datetime(2026, 12, 11, h, m)


class Progress(unittest.TestCase):
    def test_saved_today_but_reset_tomorrow(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "progress.json"
            progress.save({**progress.fresh(TODAY), "sips": 3}, path)
            self.assertEqual(progress.load(TODAY, path)["sips"], 3)
            self.assertEqual(progress.load(date(2026, 12, 12), path)["sips"], 0)

    def test_new_day_starts_at_four_in_the_morning(self):
        self.assertEqual(progress.day_of(at(3, 59)), date(2026, 12, 10))
        self.assertEqual(progress.day_of(at(4)), TODAY)
        self.assertEqual(progress.day_of(at(23, 59)), TODAY)

    def test_campfire_can_still_happen_after_midnight(self):
        full = {**progress.fresh(TODAY), "sips": 8}
        late = datetime(2026, 12, 12, 0, 30)               # still the 11th
        self.assertTrue(progress.campfire_due(full, DEFAULTS, late))

    def test_streak_counts_days_in_a_row_and_forgives_weekends(self):
        state = progress.fresh(date(2026, 12, 10))                 # a Thursday
        progress.record_goal(state, date(2026, 12, 10))
        progress.record_goal(state, date(2026, 12, 10))            # only once a day
        self.assertEqual(state["streak"], 1)
        progress.record_goal(state, date(2026, 12, 11))            # Friday
        progress.record_goal(state, date(2026, 12, 14))            # Monday
        self.assertEqual(state["streak"], 3)
        self.assertEqual(progress.streak(state, date(2026, 12, 15)), 3)
        self.assertEqual(progress.streak(state, date(2026, 12, 16)), 0)   # missed Tuesday
        progress.record_goal(state, date(2026, 12, 16))
        self.assertEqual(state["streak"], 1)

    def test_streak_survives_the_night(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "progress.json"
            state = progress.fresh(TODAY)
            progress.record_goal(state, TODAY)
            progress.save(state, path)
            tomorrow = progress.load(date(2026, 12, 12), path)
            self.assertEqual(progress.streak(tomorrow, date(2026, 12, 12)), 1)

    def test_friends_join_along_the_way(self):
        self.assertEqual([progress.friend_count(n, 6) for n in range(8)],
                         [0, 0, 1, 1, 2, 2, 2, 2])

    def test_friends_are_not_your_own_pet(self):
        for _ in range(100):
            names = progress.friends(DEFAULTS, DEFAULTS["goal"])
            self.assertEqual(len(set(names)), 2)
            self.assertNotIn(DEFAULTS["animal"], names)

    def test_campfire_needs_goal_and_end_time(self):
        full = {**progress.fresh(TODAY), "sips": 8}
        self.assertTrue(progress.campfire_due(full, DEFAULTS, at(16)))
        self.assertFalse(progress.campfire_due(full, DEFAULTS, at(15, 59)))
        self.assertFalse(progress.campfire_due({**full, "sips": 7}, DEFAULTS, at(17)))
        self.assertFalse(progress.campfire_due({**full, "celebrated": True}, DEFAULTS, at(17)))

    def test_midnight_end_celebrates_before_the_day_is_over(self):
        cfg = {**DEFAULTS, "active_to": "00:00"}
        self.assertEqual(progress.day_end(at(12), cfg), at(23, 59))


if __name__ == "__main__":
    unittest.main()
