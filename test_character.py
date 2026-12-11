import unittest

import antics
import gaits
import personality
import props
import sprites
from schedule import DEFAULTS


class Personality(unittest.TestCase):
    def test_every_pet_has_a_voice_and_a_gait(self):
        self.assertEqual(set(personality.PETS), set(sprites.SPECIES))
        for name, pet in personality.PETS.items():
            with self.subTest(name):
                self.assertIn(pet["gait"], gaits.GAITS)
                for kind in ("remind", "insist", "happy", "later", "petted"):
                    self.assertGreaterEqual(len(pet[kind]), 2)
                for kind in ("sleepy", "woke", "landed"):
                    self.assertTrue(pet[kind][0])
                self.assertTrue(pet["campfire"])

    def test_does_not_repeat_itself(self):
        first = personality.line(DEFAULTS, "remind")
        for _ in range(50):
            self.assertNotEqual(personality.line(DEFAULTS, "remind", avoid=first), first)

    def test_own_message_replaces_reminders_only(self):
        cfg = {**DEFAULTS, "message": "Drink, Sam!"}
        self.assertEqual(personality.line(cfg, "remind"), "Drink, Sam!")
        self.assertNotEqual(personality.line(cfg, "happy"), "Drink, Sam!")


class Antics(unittest.TestCase):
    def test_every_pose_can_be_drawn(self):
        moments = [*antics.IDLE.values(), antics.drink(), antics.petted(), antics.startled(),
                   [antics.asleep(i) for i in range(30)], [antics.dangling(i) for i in range(8)]]
        seen = []
        for poses in moments:
            for pose in poses:
                if pose not in seen:
                    seen.append(pose)
                    sprites.compose("frog", **pose)       # unknown arguments would raise


class Gaits(unittest.TestCase):
    def test_every_gait_goes_all_the_way_and_stands_still(self):
        for name in gaits.GAITS:
            with self.subTest(name):
                self.assertAlmostEqual(gaits.move(name, 0)[0], 0)
                self.assertEqual(gaits.move(name, 1), (1.0, 0, {}))
                last = 0
                for i in range(201):
                    progress, height, pose = gaits.move(name, i / 200)
                    self.assertGreaterEqual(progress, last - 1e-9)    # never walks backwards
                    self.assertLessEqual(progress, 1 + 1e-9)
                    self.assertGreaterEqual(height, -1e-9)            # never under the floor
                    last = progress

    def test_every_entrance_ends_in_place(self):
        for name in gaits.ENTRANCES:
            for gait in gaits.GAITS:
                with self.subTest(name, gait=gait):
                    self.assertEqual(gaits.enter(name, gait, 1), gaits.REST)

    def test_every_prop_used_on_the_way_can_be_drawn(self):
        frames = [gaits.enter(name, "hop", i / 60) for name in gaits.ENTRANCES for i in range(61)]
        frames += [gaits.leave(name, "hop", i / 60) for name in gaits.EXITS for i in range(61)]
        used = set()
        for frame in frames:
            for name, amount in frame.props:
                used.add(name)
                picture = props.place(name, amount)[0]
                self.assertEqual(len({len(row) for row in picture}), 1)
        self.assertEqual(used, set(props.PROPS))

    def test_pets_avoid_sides_with_another_monitor(self):
        main = (0, 0, 1920, 1080)
        self.assertEqual(gaits.open_sides(main, []), [1, -1])
        right, left = (1920, 0, 1920, 1080), (-1280, 0, 1280, 1024)
        self.assertEqual(gaits.open_sides(main, [right]), [-1])
        self.assertEqual(gaits.open_sides(main, [left]), [1])
        self.assertEqual(gaits.open_sides(main, [left, right]), [1, -1])   # no choice
        above = (0, -1080, 1920, 1080)
        self.assertEqual(gaits.open_sides(main, [above]), [1, -1])

    def test_every_exit_starts_in_place_and_ends_out_of_sight(self):
        for name in gaits.EXITS:
            for gait in gaits.GAITS:
                with self.subTest(name, gait=gait):
                    start, end = gaits.leave(name, gait, 0), gaits.leave(name, gait, 1)
                    self.assertAlmostEqual(start.away + start.across + start.sky + start.sink, 0)
                    self.assertGreaterEqual(max(end.away, end.across, end.sky, end.sink),
                                            1 - 1e-9)


if __name__ == "__main__":
    unittest.main()
