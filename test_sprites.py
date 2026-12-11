import unittest

import props
import sprites


class Sprites(unittest.TestCase):
    def test_every_animal_draws_every_pose_with_all_accessories(self):
        for name in sprites.SPECIES:
            with self.subTest(name):
                for eyes in [*sprites.EYES, "wink"]:
                    grid = sprites.compose(name, "#123456", sprites.ACCESSORIES, eyes=eyes,
                                           lift=2, wag=1, step=1, lean=-3, squash=2,
                                           hearts=5, zzz=3, look=2, twitch=1, wave=True,
                                           drink=0.5, mouth="yawn")
                    self.assertEqual((len(grid), len(grid[0])), (sprites.HEIGHT, sprites.WIDTH))

    def test_animals_look_different(self):
        looks = {str(sprites.compose(name)) for name in sprites.SPECIES}
        self.assertEqual(len(looks), len(sprites.SPECIES))

    def test_every_accessory_changes_every_animal(self):
        for name in sprites.SPECIES:
            for accessory in sprites.ACCESSORIES:
                with self.subTest(name, accessory=accessory):
                    self.assertNotEqual(sprites.compose(name, accessories=[accessory]),
                                        sprites.compose(name))

    def test_unknown_animal_falls_back(self):
        self.assertEqual(sprites.compose("dragon"), sprites.compose(sprites.DEFAULT))


class Props(unittest.TestCase):
    def test_props_are_rectangles(self):
        for rows in (props.balloon(), props.drop(True), props.drop(False),
                     props.blossom("#ff9fc0")):
            self.assertEqual(len({len(row) for row in rows}), 1)


if __name__ == "__main__":
    unittest.main()
