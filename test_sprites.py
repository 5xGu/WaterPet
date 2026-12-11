import unittest

import sprites


class Sprites(unittest.TestCase):
    def test_art_is_32_rows_of_16_pixels(self):
        for name, pet in sprites.SPECIES.items():
            with self.subTest(name):
                rows = pet["art"].split()
                self.assertEqual((len(rows), {len(r) for r in rows}), (32, {16}))

    def test_every_animal_draws_with_all_accessories(self):
        for name in sprites.SPECIES:
            with self.subTest(name):
                grid = sprites.compose(name, "#123456", sprites.ACCESSORIES,
                                       eyes="sad", lift=2, wag=1,
                                       step=1, lean=-3, squash=2, hearts=5)
                self.assertEqual((len(grid), len(grid[0])), (sprites.HEIGHT, sprites.WIDTH))

    def test_unknown_animal_falls_back(self):
        self.assertEqual(sprites.compose("dragon"), sprites.compose(sprites.DEFAULT))


if __name__ == "__main__":
    unittest.main()
