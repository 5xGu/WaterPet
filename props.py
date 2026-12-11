"""Pixel art that is not a pet: things they travel with, and scenery. No GUI code.

Every function returns rows of colors, like sprites.compose.
"""
from functools import lru_cache

from raster import ellipse, grid, paint, polygon, rect, stroke, text

BLOSSOM_COLORS = ["#ff9fc0", "#fff1d6", "#ffd35c", "#b995ee", "#ff7f6e"]


@lru_cache(maxsize=None)
def balloon():
    knot = polygon([(10, 22), (7.5, 25.5), (12.5, 25.5)], 0.7)
    shine = ellipse(6.5, 7, 2.2, 3.8, 30)
    return grid(21, 27, paint(knot, "#f0606a"),
                paint(ellipse(10.5, 11.5, 10, 11.5), "#f0606a", [(shine, "#ffc6ca")]))


@lru_cache(maxsize=None)
def drop(full):
    """One sip of the daily goal."""
    shape = ellipse(4.5, 7.5, 4.2) | polygon([(4.5, 0.5), (1.2, 6), (7.8, 6)], 0.3)
    water = "#5cc2f0" if full else "#fffaf0"
    marks = [(ellipse(2.9, 7.5, 1, 1.8), "#ffffff")] if full else []
    return grid(9, 12, paint(shape, water, marks, shade=full))


@lru_cache(maxsize=None)
def blossom(color):
    stem = stroke([(4.5, 5), (4.5, 12)], 0.9) | ellipse(6.5, 9.5, 2, 1, -35)
    petals = (ellipse(4.5, 2.4, 2.2) | ellipse(4.5, 7, 2.2)
              | ellipse(2.2, 4.7, 2.2) | ellipse(6.8, 4.7, 2.2))
    return grid(9, 12, paint(stem, "#5fae4a", line=False, shade=False), paint(petals, color),
                paint(ellipse(4.5, 4.7, 1.5), "#ffb43c", line=False, shade=False))
