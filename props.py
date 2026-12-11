"""Pixel art that is not a pet: things they travel with, and scenery. No GUI code.

Pictures are rows of colors, like sprites.compose returns. "#aarrggbb" is see-through.
`place` also says where a travel prop belongs on its pet.
"""
from functools import lru_cache
from math import atan2, cos, pi, sin

from raster import ellipse, grid, paint, polygon, rect, stroke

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


# ---- things the pets travel with ------------------------------------------------------
# Positions are in art pixels from the top left of the pet's sprite (88 x 84, floor at 84).


@lru_cache(maxsize=None)
def _balloon_on_string():
    string = {(10, y): "#2b1b2e" for y in range(26, 66)}
    body = {(x, y): c for y, row in enumerate(balloon()) for x, c in enumerate(row) if c}
    return grid(21, 66, string, body)


@lru_cache(maxsize=None)
def _umbrella():
    canopy = ellipse(35, 27, 33, 24) & rect(0, 0, 70, 27)
    for x in (8, 22, 35, 48, 62):                      # scalloped edge
        canopy = canopy - ellipse(x, 29, 5.5, 4)
    stripes = (polygon([(35, 2), (11, 27), (24, 27)]) | polygon([(35, 2), (46, 27), (59, 27)]))
    handle = stroke([(35, 22), (35, 64), (38, 68), (42, 67), (43, 63)], 1.4)
    return grid(70, 72, paint(handle, "#a87046"), paint(canopy, "#f0606a", [(stripes, "#fff1d6")]),
                paint(stroke([(35, 3), (35, 1)], 1.6), "#a87046"))


@lru_cache(maxsize=None)
def _box():
    flaps = (polygon([(3, 6), (0, 1), (24, 1), (31, 6)])
             | polygon([(37, 6), (44, 1), (68, 1), (65, 6)]))
    label = ellipse(34, 22, 5) | polygon([(34, 12), (30, 20), (38, 20)])
    return grid(69, 33, paint(flaps, "#e8bd80"),
                paint(rect(3, 6, 66, 33), "#d6a463", [(rect(29, 6, 40, 33), "#f1d9a4")]),
                paint(label, "#5cc2f0", [(ellipse(32, 21, 1.2, 2), "#ffffff")]))


@lru_cache(maxsize=None)
def _puddle(step):
    if not step:
        return grid(80, 12)
    wide, high = 38 * step / 12, 2 + 3.5 * step / 12
    water = ellipse(40, 6, wide, high)
    shine = ellipse(40 - wide * 0.4, 4.6, wide * 0.25, 1)
    return grid(80, 12, paint(water, "#6cc4f2", [(shine, "#e0f6ff")]))


@lru_cache(maxsize=None)
def _splash(step):
    """Droplets thrown up and falling back."""
    u = step / 12
    layers = []
    if 0 < step < 12:
        for sideways, up in ((-40, 50), (-30, 84), (-14, 62), (12, 70), (28, 88), (41, 46)):
            x, y = 44 + sideways * u, 80 - 4 * up * u * (1 - u)
            size = 3.2 - 1.8 * u
            drop_shape = ellipse(x, y, size, size) | ellipse(x, y - size, size * 0.5, size * 0.9)
            layers.append(paint(drop_shape, "#7fd0f5", shade=False))
    return grid(88, 84, *layers)


@lru_cache(maxsize=None)
def _poof(step):
    """A cloud of smoke: billows up, then breaks apart."""
    u = step / 14
    grown = min(1.0, u / 0.3)
    fading = max(0.0, (u - 0.45) / 0.55)
    spread = 0.5 + 0.5 * grown + 0.55 * fading
    cloud = None
    for dx, dy, r in ((0, 0, 25), (-23, 5, 17), (23, 5, 17), (-13, -17, 18), (15, -15, 17),
                      (0, 19, 19), (-26, 21, 13), (26, 21, 13)):
        size = r * grown * (1 - fading)
        if size > 0.8:
            part = ellipse(44 + dx * spread, 52 + dy * spread, size)
            cloud = part if cloud is None else cloud | part
    layers = [paint(cloud, "#f6f1fb")] if cloud else []
    if 0.35 < u < 0.95:
        for x, y in ((8, 26), (78, 22), (14, 70), (76, 66), (44, 8)):
            reach = 2 + 3 * fading
            star = (stroke([(x - reach, y), (x + reach, y)], 0.7)
                    | stroke([(x, y - reach), (x, y + reach)], 0.7))
            layers.append(paint(star, "#ffd84d", line=False, shade=False))
    return grid(88, 84, *layers)


@lru_cache(maxsize=None)
def _bubble(step):
    if not step:
        return grid(88, 84)
    size = step / 10
    rx, ry = 42 * size, 40 * size
    outside = ellipse(44, 44, rx, ry).pixels()
    inside = ellipse(44, 44, rx - 1.7, ry - 1.7).pixels()
    film = {p: "#30a8dcff" for p in inside}
    rim = {(x, y): "#d8ffc4ee" if x + y > 108 else "#d8bfe6ff" for x, y in outside - inside}
    shine = (ellipse(44 - rx * 0.5, 44 - ry * 0.48, rx * 0.12, ry * 0.24, 42).pixels()
             | ellipse(44 - rx * 0.66, 44 - ry * 0.12, rx * 0.06).pixels())
    return grid(88, 84, film, rim, {p: "#e8ffffff" for p in shine})


@lru_cache(maxsize=None)
def _pop(step):
    u = step / 8
    layers = []
    if step < 8:
        for i in range(12):
            angle = i * pi / 6
            near, far = 34 + 12 * u, 34 + 12 * u + 9 * (1 - u)
            ray = stroke([(44 + near * cos(angle), 44 + near * sin(angle)),
                          (44 + far * cos(angle), 44 + far * sin(angle))], 1.2)
            layers.append({p: "#e0e0f6ff" if i % 2 else "#e0ffd4f2" for p in ray.pixels()})
    return grid(88, 84, *layers)


@lru_cache(maxsize=None)
def _flame(flicker):
    long = 19 if flicker else 15
    outer = polygon([(5, 2), (21, 2), (17, long - 4), (13, long), (9, long - 4)], 1.5)
    inner = polygon([(9, 2), (17, 2), (13, long - 6)], 1)
    return grid(27, 22, paint(outer, "#ff9332", [(inner, "#ffe36e")], shade=False))


# name: (picture for an amount 0..1, x, y, in front of the pet?, jumps along with it?)
PROPS = {
    "balloon": (lambda a: _balloon_on_string(), 34, -12, False, True),
    "umbrella": (lambda a: _umbrella(), 15, -22, False, True),
    "flame": (lambda a: _flame(int(a)), 31, 70, False, True),
    "puddle": (lambda a: _puddle(round(a * 12)), 4, 73, False, False),
    "box": (lambda a: _box(), 10, 51, True, False),
    "splash": (lambda a: _splash(round(a * 12)), 0, 0, True, False),
    "poof": (lambda a: _poof(round(a * 14)), 0, 0, True, False),
    "bubble": (lambda a: _bubble(round(a * 10)), 0, 0, True, True),
    "pop": (lambda a: _pop(round(a * 8)), 0, 0, True, True),
}


def place(name, amount):
    """(picture, x, y, in front, follows the pet) for one prop of a transition."""
    picture, x, y, front, follows = PROPS[name]
    if name == "box":
        y += round(amount * 36)                   # it drops into the ground when done
    return picture(amount), x, y, front, follows


# ---- rewards ---------------------------------------------------------------------------

RAINBOW = ["#c0ff6b7a", "#c0ffa552", "#c0ffe066", "#c07ed67a", "#c05cc2f0", "#c0a98be8"]


@lru_cache(maxsize=None)
def butterfly(open_wings):
    spread = 3.4 if open_wings else 1.9
    wing = (ellipse(7 - spread, 4, spread, 3.6, -20)
            | ellipse(7.3 - spread * 0.75, 8.6, spread * 0.8, 2.4, 20))
    wings = wing | wing.mirrored(7.5)
    dots = ellipse(7 - spread, 3.6, 1.1)
    body = {(7, y): "#4a2d52" for y in range(3, 11)}
    feelers = {(6, 2): "#4a2d52", (5, 1): "#4a2d52", (8, 2): "#4a2d52", (9, 1): "#4a2d52"}
    return grid(15, 12, paint(wings, "#ffb04d", [(dots | dots.mirrored(7.5), "#fff1d6")]),
                body, feelers)


@lru_cache(maxsize=8)
def _arch(width, height):
    """Every pixel of a rainbow with its angle, so that it can appear bit by bit."""
    middle, pixels = width / 2, {}
    for y in range(height):
        for x in range(width):
            dx, dy = x + 0.5 - middle, y + 0.5 - height
            for i, color in enumerate(RAINBOW):
                rx, ry = middle - 3 * i, height - 3 * i
                if ((dx / rx) ** 2 + (dy / ry) ** 2 <= 1
                        and (dx / (rx - 3)) ** 2 + (dy / (ry - 3)) ** 2 > 1):
                    pixels[x, y] = (color, atan2(-dy, dx))
                    break
    return pixels


@lru_cache(maxsize=64)
def rainbow(width, height, step):
    """An arch of the given size, drawn from the left up to `step` twelfths."""
    return grid(width, height, {p: color for p, (color, angle) in _arch(width, height).items()
                                if angle >= pi * (1 - step / 12)})


# ---- the campfire ----------------------------------------------------------------------


@lru_cache(maxsize=None)
def moon():
    crescent = ellipse(14, 14, 13) - ellipse(21, 10, 11.5)
    return grid(28, 28, paint(crescent, "#fff1c4", line=False))


@lru_cache(maxsize=None)
def fire(flicker):
    """One of four frames of a camp fire with logs and a ring of stones."""
    a, b, c = ((0, 0, 0), (4, -3, 2), (-2, 3, -3), (2, 1, 4))[flicker % 4]
    outer = polygon([(24 + b / 2, 5 + a), (31, 17), (37 + c / 3, 14 + b), (39, 31), (34, 42),
                     (14, 42), (9, 31), (11 - a / 3, 16 + c), (18, 21)], 1.5)
    middle = polygon([(25 - a / 2, 15 + b), (32, 29), (31, 39), (24, 43), (17, 39),
                      (16, 29), (20, 23 + a)], 1.5)
    inner = polygon([(23 + c / 2, 25 + c), (29, 35), (27, 41), (21, 41), (19, 35)], 1)
    logs = [paint(stroke([(7, 49), (40, 40)], 3.4), "#8a5636"),
            paint(stroke([(8, 40), (41, 49)], 3.4), "#a06a42")]
    stones = [paint(ellipse(x, y, 4.6, 3.2), "#8f8aa6")
              for x, y in ((5, 49), (13, 52), (24, 53), (35, 52), (43, 49))]
    sparks = {}
    for n, x in enumerate((13, 34, 21, 30)):
        y = 14 - (flicker * 4 + n * 5) % 16
        sparks[x + (flicker + n) % 3, y] = "#ffd35c"
    return grid(48, 57,
                paint(outer, "#ee5b3a", [(middle, "#ff9b36"), (inner, "#ffe36e")], shade=False),
                *logs, *stones, sparks)


@lru_cache(maxsize=None)
def glow(strong):
    """Warm light on the grass."""
    layers = []
    for rx, ry in ((44 + strong, 15), (31, 11 + strong / 2), (19, 7)):
        layers.append({p: "#22ffaa46" for p in ellipse(46, 17, rx, ry).pixels()})
    # stack the rings, so that the light is brightest in the middle
    pixels = {}
    for level, layer in zip(("#1cffaa46", "#34ffaa46", "#4cffb050"), layers):
        pixels.update({p: level for p in layer})
    return grid(94, 35, pixels)
