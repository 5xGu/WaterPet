"""Pixel art for the pets. No GUI code: `compose` returns a grid of colors.

Each animal is built from rounded shapes on a 64 x 64 square (see raster.py), in named
parts such as "tail", "ear_l" or "head", so that poses can move them separately.
Eyes and mouths are drawn as text, one letter per pixel.
"""
from functools import lru_cache
from math import cos, pi, sin

from raster import ellipse, grid, mix, paint, polygon, rect, stroke, text

WIDTH, HEIGHT = 88, 84
LEFT, TOP = 12, 20          # where the 64 x 64 animal sits on the canvas
SIZE = 64
DEFAULT = "foxling"
ACCESSORIES = ["party hat", "crown", "headphones", "glasses", "bow tie", "scarf", "flower"]

CREAM = "#fff0d6"
PINK = "#ff9fb0"
ORANGE = "#ffa43a"
INK = "#2a1430"

# parts that move down when the animal crouches
UPPER = {"ear_l", "ear_r", "head", "face", "arm_l", "arm_r", "arm_up"}


def _pair(group, shape, color, marks=()):
    """A left part and its mirror image."""
    mirrored = [(mark.mirrored(), tint) for mark, tint in marks]
    return [(group + "_l", paint(shape, color, marks)),
            (group + "_r", paint(shape.mirrored(), color, mirrored))]


def _both(shape):
    return shape | shape.mirrored()


def _arms(color, shape=None, raised=None):
    shape = shape or ellipse(22.5, 51.5, 4.2, 6.8, 22)
    raised = raised or stroke([(43, 51), (52, 47), (58, 39)], [3.8, 3.8, 5])
    return _pair("arm", shape, color) + [("arm_up", paint(raised, color))]


def _feet(color, x=23.5, y=59.5, rx=6.5, ry=4.6, marks=()):
    return _pair("foot", ellipse(x, y, rx, ry), color, marks)


def _split_arms(arms):
    """The resting paws go behind the head, the waving one in front of it."""
    return arms[:2], arms[2:]


def _assemble(back, arms, head):
    resting, raised = _split_arms(arms)
    return back + resting + head + raised


def _foxling(main):
    tip, inner = mix(main, "#2e1410", 0.5), mix(main, "#ffb6bc", 0.7)
    tail = stroke([(42, 57), (54, 54), (62, 45), (63, 32)], [5, 9, 10.5, 2.5])
    collar = ellipse(32, 47, 15, 4.5)
    for x, y, r in ((17, 47.5, 5.5), (23.5, 51, 6.5), (32, 53, 7), (40.5, 51, 6.5), (47, 47.5, 5.5)):
        collar |= ellipse(x, y, r)
    head = (ellipse(32, 26.5, 20, 17.5) | ellipse(32, 31, 23, 13)
            | _both(polygon([(12, 29), (7, 37), (15, 38)], 1.5))
            | polygon([(26, 12), (29, 4), (33, 9), (39, 5), (38, 13)], 1))
    back = [("tail", paint(tail, main, [(ellipse(64, 30, 12, 11), CREAM)]))]
    back += _pair("ear", ellipse(12.5, 12.5, 8, 16.5, -40), main,
                  [(ellipse(3, 1, 10.5), tip), (ellipse(14, 15, 4.2, 10.5, -40), inner)])
    back += [("body", paint(ellipse(32, 51, 13.5, 12), main))]
    back += _feet(main)
    return _assemble(back, _arms(main), [("head", paint(head, main)),
                                         ("head", paint(collar, CREAM))])


def _cat(main):
    stripe, inner = mix(main, "#7a2a10", 0.35), PINK
    tail = stroke([(43, 59), (55, 58), (61, 51), (57, 42), (61, 34)], [4.5, 4.5, 4.2, 4, 3.8])
    rings = [(ellipse(61, 52, 6, 2, -35), stripe), (ellipse(58, 43, 6, 2, 25), stripe),
             (ellipse(61, 33, 5.5), CREAM)]
    stripes = (stroke([(32, 11), (32, 18)], 1.4) | _both(stroke([(25, 12), (26.5, 17)], 1.2))
               | _both(stroke([(8, 28), (14, 29)], 1.2)) | _both(stroke([(8, 33), (13, 33)], 1.2)))
    head = ellipse(32, 27, 21, 16.5) | ellipse(32, 31.5, 23.5, 12.5)
    whiskers = (_both(stroke([(13, 37), (2, 35)], 0.6)) | _both(stroke([(13, 40), (3, 42)], 0.6)))
    back = [("tail", paint(tail, main, rings))]
    back += _pair("ear", polygon([(12, 22), (12.5, 8), (25, 13)], 3.5), main,
                  [(polygon([(14.5, 19), (14.5, 11), (21, 14)], 1.5), inner)])
    back += [("body", paint(ellipse(32, 51, 13.5, 12.5), main, [(ellipse(32, 53, 8, 9), CREAM)]))]
    back += _feet(main, marks=[(ellipse(23.5, 63, 7, 3.5), CREAM)])
    face = [("head", paint(head, main, [(ellipse(32, 40, 11, 6.5), CREAM), (stripes, stripe)])),
            ("head", paint(whiskers, mix(main, INK, 0.55), line=False, shade=False))]
    return _assemble(back, _arms(main), face)


def _bunny(main):
    inner = mix(PINK, "#ffffff", 0.15)
    fluff = mix(main, "#ffffff", 0.6)
    tail = ellipse(46, 55, 5.5) | ellipse(50, 52, 4.5) | ellipse(50, 58, 4.2)
    left = stroke([(23, 18), (19, 5), (18, -4)], [6, 7, 5.5])
    right = stroke([(41, 18), (45, 5), (53, 2), (59, 8), (60, 13)], [6, 6.5, 6, 5.5, 4.5])
    back = [("tail", paint(tail, fluff)),
            ("ear_l", paint(left, main, [(stroke([(22.5, 14), (19.5, 4), (18.5, -3)],
                                                 [2.4, 3.6, 2.4]), inner)])),
            ("ear_r", paint(right, main, [(stroke([(43, 12), (46, 6), (53, 4), (58, 10)],
                                                  [2.4, 3, 2.8, 2]), inner)])),
            ("body", paint(ellipse(32, 52, 13, 11.5), main, [(ellipse(32, 54, 8, 8), fluff)]))]
    back += _feet(main, rx=7.5)
    head = ellipse(32, 28, 20, 16) | ellipse(32, 32.5, 22.5, 12)
    return _assemble(back, _arms(main), [("head", paint(head, main))])


def _bear(main):
    muzzle = mix(main, "#fff0cc", 0.72)
    back = _pair("ear", ellipse(13.5, 14, 9), main,
                 [(ellipse(14, 14.5, 4.8), mix(main, PINK, 0.65))])
    back += [("body", paint(ellipse(32, 51, 15.5, 12.5), main, [(ellipse(32, 53, 9.5, 9), muzzle)]))]
    back += _feet(main, x=21.5, rx=7.5, marks=[(ellipse(21.5, 61, 3.2, 2.2), mix(main, PINK, 0.65))])
    head = ellipse(32, 28, 22, 17.5) | ellipse(32, 32, 23.5, 12.5)
    return _assemble(back, _arms(main, ellipse(20.5, 51.5, 4.8, 7, 24)),
                     [("head", paint(head, main, [(ellipse(32, 39, 11, 7), muzzle)]))])


def _frog(main):
    belly, spot = "#f4f9c4", mix(main, "#14501c", 0.25)
    head = ellipse(32, 33, 23.5, 13) | _both(ellipse(18, 19.5, 11))
    eyeballs = _both(ellipse(18, 19.5, 8))
    spots = ellipse(32, 15, 1.8) | _both(ellipse(11, 38, 1.8)) | ellipse(37, 23, 1.2)
    back = [("body", paint(ellipse(32, 52, 14, 11), main, [(ellipse(32, 54, 9.5, 8.5), belly)]))]
    back += _feet(main, x=19.5, y=60.5, rx=9, ry=3.8)
    return _assemble(back, _arms(main, ellipse(21, 52, 3.8, 7.5, 28)),
                     [("head", paint(head, main, [(spots, spot), (eyeballs, "#ffffff")]))])


def _penguin(main):
    white = "#fff6e6"
    body = (ellipse(32, 29, 19.5, 19) | ellipse(32, 45, 21, 18)
            | stroke([(32, 13), (33, 6), (38, 4)], [2.4, 1.7, 1.2])) & rect(0, 0, 64, 63)
    front = ellipse(24.5, 30, 10.5, 11.5) | ellipse(39.5, 30, 10.5, 11.5) | ellipse(32, 49, 14.5, 12.5)
    flippers = _arms(main, stroke([(14, 39), (7, 48), (7, 55)], [4.5, 3.8, 2]),
                     stroke([(50, 41), (57, 35), (60, 28)], [4.5, 3.6, 2]))
    resting, raised = _split_arms(flippers)
    return (resting + [("head", paint(body, main, [(front, white)]))]
            + _feet(ORANGE, x=23, y=61, rx=7.5, ry=3.2) + raised)


def _axolotl(main):
    frill = mix(main, "#e0206a", 0.55)
    gills = (stroke([(15, 23), (7, 16), (3, 13)], [3.5, 3, 4])
             | stroke([(12, 30), (5, 28), (1, 29)], [3.5, 3, 4])
             | stroke([(14, 37), (8, 41), (4, 44)], [3.5, 3, 4])
             | ellipse(6.5, 12, 2.2) | ellipse(0.5, 25.5, 2.2) | ellipse(2, 40.5, 2.2))
    tail = stroke([(42, 58), (53, 57), (61, 50), (62, 40)], [5, 6.5, 5, 1.8])
    light = mix(main, "#ffffff", 0.45)
    back = [("tail", paint(tail, main, [(stroke([(55, 52), (62, 38)], 3.2), frill)]))]
    back += _pair("ear", gills, frill)
    back += [("body", paint(ellipse(32, 52, 12.5, 11), main, [(ellipse(32, 54, 8, 8), light)]))]
    back += _feet(main, x=22.5, rx=5.8, ry=4)
    head = ellipse(32, 29, 21, 15.5) | ellipse(32, 32, 23, 12.5)
    freckles = _both(ellipse(13.5, 34, 0.9)) | _both(ellipse(16, 22, 0.9)) | _both(ellipse(20, 19.5, 0.9))
    return _assemble(back, _arms(main, ellipse(22, 52, 3.6, 6.4, 32)),
                     [("head", paint(head, main, [(freckles, frill)]))])


def _red_panda(main):
    white, dark = "#fff2e0", mix(main, "#1a0a12", 0.62)
    tail = stroke([(43, 57), (55, 55), (62, 46), (61, 33)], [5.5, 8, 8.5, 4.5])
    rings = [(ellipse(54, 57, 2.6, 11, -35), white), (ellipse(61, 47, 11, 2.7, -12), white),
             (ellipse(60, 37, 9, 2.2, 8), white), (ellipse(62, 28, 6), dark)]
    head = ellipse(32, 28, 21, 16.5) | ellipse(32, 32, 24, 12.5)
    marks = [(_both(ellipse(12.5, 37, 8, 6.5)), white), (ellipse(32, 40, 9.5, 6.5), white),
             (_both(ellipse(22, 20.5, 4.2, 2.6, -12)), white),
             (_both(stroke([(21, 37), (16, 43)], 1.5)), mix(main, dark, 0.4))]
    back = [("tail", paint(tail, main, rings))]
    back += _pair("ear", polygon([(11, 23), (10, 9), (24, 13)], 4), white,
                  [(polygon([(14, 19), (13.5, 12), (20, 14)], 2), dark)])
    back += [("body", paint(ellipse(32, 51, 13.5, 12.5), main, [(ellipse(32, 53, 9, 10), dark)]))]
    back += _feet(dark)
    return _assemble(back, _arms(dark), [("head", paint(head, main, marks))])


def _duckling(main):
    head = (ellipse(32, 27, 19.5, 17) | stroke([(31, 12), (29, 5), (33, 2)], [2.2, 1.6, 1.1])
            | stroke([(33, 12), (37, 6), (41, 7)], [2.2, 1.6, 1.1]))
    back = [("tail", paint(polygon([(45, 48), (58, 43), (53, 55)], 2.5), main)),
            ("body", paint(ellipse(32, 51, 17, 12.5), main,
                           [(ellipse(32, 54, 10, 8), mix(main, "#ffffff", 0.4))]))]
    back += _feet(ORANGE, x=23, y=61.5, rx=7.5, ry=3)
    wings = _arms(main, ellipse(17.5, 50, 5, 9, 30),
                  stroke([(46, 49), (56, 43), (60, 36)], [5, 4.2, 2.5]))
    return _assemble(back, wings, [("head", paint(head, main))])


def _otter(main):
    cream = mix(main, "#fff4dc", 0.78)
    tail = stroke([(40, 58), (53, 60), (62, 55), (64, 46)], [6, 5.5, 4.2, 2.5])
    head = ellipse(32, 28, 21.5, 16) | ellipse(32, 32, 23.5, 12)
    shell = ellipse(32, 55, 7, 6.5) & rect(0, 0, 64, 58) | rect(29, 56, 35, 60)
    ridges = stroke([(32, 59), (32, 49)], 0.7) | _both(stroke([(31, 59), (27, 51)], 0.7))
    whiskers = _both(stroke([(15, 37), (4, 35)], 0.6)) | _both(stroke([(15, 40), (5, 42)], 0.6))
    back = [("tail", paint(tail, main))]
    back += _pair("ear", ellipse(11.5, 18, 5.8), main, [(ellipse(12, 18.5, 2.6), mix(main, PINK, 0.6))])
    back += [("body", paint(ellipse(32, 51, 13, 13), main, [(ellipse(32, 52, 9, 11), cream)]))]
    back += _feet(main, x=23, rx=6.8)
    back += [("body", paint(shell, "#ffb7c5", [(ridges, "#e87c98")]))]
    face = [("head", paint(head, main, [(ellipse(32, 39, 17, 9.5), cream)])),
            ("head", paint(whiskers, mix(main, INK, 0.55), line=False, shade=False))]
    return _assemble(back, _arms(main, ellipse(23.5, 53, 3.8, 6.4, -48)), face)


# eyes: (distance from the middle, height). nose/mouth: (style, top row).
# hat: top of the head. neck: where ties and scarves go. flower: where it is pinned.
SPECIES = {
    "foxling": dict(draw=_foxling, color="#cc8a50", eyes=(11, 30), nose=("dot", 35),
                    mouth=("smile", 39), hat=10, neck=46, flower=(47, 14)),
    "cat": dict(draw=_cat, color="#f7a85c", eyes=(11, 29), nose=("pink", 35),
                mouth=("smile", 38), hat=11, neck=45, flower=(47, 14)),
    "bunny": dict(draw=_bunny, color="#e6dcef", eyes=(11, 30), nose=("pink", 35),
                  mouth=("bunny", 38), hat=12, neck=45, flower=(46, 18)),
    "bear": dict(draw=_bear, color="#b57d57", eyes=(11, 28), nose=("dot", 34),
                 mouth=("smile", 39), hat=10, neck=46, flower=(47, 15)),
    "frog": dict(draw=_frog, color="#8bd062", eyes=(14, 19), nose=None,
                 mouth=("wide", 33), blush=(18, 34), hat=19, neck=46, flower=(52, 32)),
    "penguin": dict(draw=_penguin, color="#566ba6", eyes=(9, 28), nose=None,
                    mouth=("beak", 34), blush=(15, 36), hat=11, neck=45, flower=(46, 15)),
    "axolotl": dict(draw=_axolotl, color="#ffb8cc", eyes=(13, 29), nose=None,
                    mouth=("smile", 36), hat=14, neck=45, flower=(44, 17)),
    "red panda": dict(draw=_red_panda, color="#d8683a", eyes=(11, 29), nose=("dot", 35),
                      mouth=("smile", 39), hat=11, neck=45, flower=(47, 15)),
    "duckling": dict(draw=_duckling, color="#ffd95a", eyes=(10, 26), nose=None,
                     mouth=("beak", 31), blush=(15, 34), hat=11, neck=45, flower=(45, 14)),
    "otter": dict(draw=_otter, color="#9d6c52", eyes=(11, 28), nose=("dot", 33),
                  mouth=("smile", 38), hat=12, neck=45, flower=(46, 17)),
}

# big shiny eyes are most of the cuteness
EYES = {
    "open": ["..kkkk..", ".kkkkkk.", "kwwwkkkk", "kwwwkkkk", "kwwwkkkk", "kkkkkkkk",
             "kkkkkkkk", "kkiikwwk", ".kiiiik.", "..kkkk.."],
    "closed": ["", "", "", "", "k......k", "kk....kk", ".kkkkkk.", "..kkkk.."],
    "happy": ["", "", "..kkkk..", ".kkkkkk.", "kkk..kkk", "kk....kk", "k......k"],
    "sad": ["..kkkk..", ".kkkkkk.", "kkkkkkkk", "kwwkkkkk", "kwwkkkkk", "kkkkkwwk",
            "kkkkkwwk", "kiiiiiik", ".kiwwik.", "..kkkk.."],
    "love": ["", ".rr..rr.", "rrrrrrrr", "rwwrrrrr", "rwrrrrrr", "rrrrrrrr", ".rrrrrr.",
             "..rrrr..", "...rr..."],
    "wow": ["..kkkk..", ".kwwwkk.", "kwwwwwkk", "kwwwwkkk", "kkwwkkkk", "kkkkkkkk",
            "kkkkkkkk", "kkkkkwkk", ".kkkkkk.", "..kkkk.."],
    "sleepy": ["", "", "", "", "kkkkkkkk", "kkkkkkkk", "kwwkkkkk", "kkkkkwkk", ".kkkkkk.",
               "..kkkk.."],
}

MOUTHS = {
    "smile": ["k...k...k", "k...k...k", ".kkk.kkk."],
    "bunny": ["k...k...k", ".kkk.kkk.", "..kwkwk..", "..kkkkk.."],
    "open": ["kkkkkkkkk", "kmmmmmmmk", ".kmqqqmk.", "..kqqqk..", "...kkk..."],
    "yawn": ["..kkk..", ".kmmmk.", "kmmmmmk", "kmmmmmk", "kmqqqmk", ".kqqqk.", "..kkk.."],
    "sad": ["...kkk...", "..k...k..", ".k.....k."],
    "wide": ["kk............kk", "..kk........kk..", "....kkkkkkkk...."],
    "beak": ["...OOOOOO...", ".OOyyyyyyOO.", "OyyyyyyyyyyO", ".OOYYYYYYOO.", "...OOOOOO..."],
    "beak open": ["...OOOOOO...", ".OOyyyyyyOO.", "OyyyyyyyyyyO", ".OOmmmmmmOO.",
                  ".OmmqqqqmmO.", "..OYYYYYYO..", "...OOOOOO..."],
}

NOSES = {
    "dot": [".kkkk.", "kkwkkk", ".kkkk.", "..kk.."],
    "pink": ["nnnn", ".nn."],
}

FACE_COLORS = {
    "k": INK, "w": "#ffffff", "i": "#8a5a8c", "r": "#f2456c", "m": "#8c2f4a",
    "q": "#ff7f93", "n": "#ee6b88", "y": "#ffc23d", "Y": "#f08a24", "O": "#7a3a18",
    "u": "#7fd0f5",
}

HEART = [".OO...OO.", "OrrO.OrrO", "OrwrOrrrO", "OrrrrrrrO", ".OrrrrrO.", "..OrrrO..",
         "...OrO...", "....O...."]

ZED = ["OOOOOOO", "OzzzzzO", "OOOOzOO", "..OzO..", ".OzOOOO", "OzzzzzO", "OOOOOOO"]


@lru_cache(maxsize=64)
def _body(animal, color):
    return tuple(SPECIES[animal]["draw"](color or SPECIES[animal]["color"]))


@lru_cache(maxsize=128)
def _accessory(name, animal):
    """The pixels of one accessory, fitted to this animal."""
    pet = SPECIES[animal]
    spread, eye = pet["eyes"]
    top, neck = pet["hat"], pet["neck"]
    if name == "party hat":
        cone = polygon([(23, top + 3), (41, top + 3), (32, top - 13)], 1.2)
        stripes = rect(0, top - 2, 64, top + 1) | rect(0, top - 9, 64, top - 6)
        return {**paint(cone, "#a874e8", [(stripes, "#ffd54a")]),
                **paint(ellipse(32, top - 14, 3.6), "#ffd54a")}
    if name == "crown":
        crown = polygon([(23, top + 4), (21.5, top - 7), (27.5, top - 1), (32, top - 9),
                         (36.5, top - 1), (42.5, top - 7), (41, top + 4)], 0.9)
        gems = [(ellipse(32, top + 1, 2.2), "#ef4f6c"),
                (_both(ellipse(26, top + 1.5, 1.4)), "#4fc0ee")]
        pixels = paint(crown, "#ffcb3d", gems)
        for x, y in ((21.5, top - 8), (32, top - 10), (42.5, top - 8)):
            pixels.update(paint(ellipse(x, y, 2.3), "#ffe27a"))
        return pixels
    if name == "headphones":
        height = eye - top + 3
        band = ((ellipse(32, eye, 26.5, height + 1.5) - ellipse(32, eye, 23, height - 2))
                & rect(0, -30, 64, eye))
        return {**paint(band, "#4cc4cc"),
                **paint(_both(ellipse(7.5, eye + 1, 5.2, 8.5)), "#4cc4cc",
                        [(_both(ellipse(7.5, eye + 1, 2.4, 5)), "#ff9fb0")])}
    if name == "glasses":
        rim = _both(ellipse(32 - spread, eye, 7, 7.6) - ellipse(32 - spread, eye, 5.4, 6))
        bridge = stroke([(32 - spread + 6, eye - 1), (32 + spread - 6, eye - 1)], 0.9)
        return paint(rim | bridge, "#3d58b8", line=False, shade=False)
    if name == "bow tie":
        wings = _both(polygon([(24, neck), (30, neck + 3.5), (24, neck + 7)], 1.4))
        return {**paint(wings, "#ee5562"), **paint(ellipse(32, neck + 3.5, 3), "#ee5562")}
    if name == "scarf":
        band = stroke([(16, neck - 2), (23, neck + 1.5), (32, neck + 3), (41, neck + 1.5),
                       (48, neck - 2)], 3.2)
        end = stroke([(40, neck + 3), (43.5, neck + 13)], 3.4)
        stripes = rect(20, 0, 23, 80) | rect(31, 0, 34, 80) | rect(0, neck + 8, 64, neck + 10)
        return {**paint(end, "#38b8a2", [(stripes, "#fff0d6")]),
                **paint(band, "#38b8a2", [(stripes, "#fff0d6")])}
    if name == "flower":
        x, y = pet["flower"]
        pixels = {}
        for n in range(5):
            angle = 2 * pi * n / 5 - pi / 2
            pixels.update(paint(ellipse(x + 4 * cos(angle), y + 4 * sin(angle), 3.3), "#ff93c8"))
        pixels.update(paint(ellipse(x, y, 2.8), "#ffd54a"))
        return pixels
    return {}


def _face(animal, eyes, mouth, look):
    """Eyes, cheeks, nose and mouth."""
    pet = SPECIES[animal]
    spread, eye = pet["eyes"]
    pixels = {}
    blush_x, blush_y = pet.get("blush", (spread + 6, eye + 8))
    for side in (-1, 1):                                       # rosy cheeks
        cheek = ellipse(32 + side * blush_x + look, blush_y, 3.8, 2.1)
        pixels.update(paint(cheek, "#ff93a4", line=False, shade=False))
    for side in (-1, 1):
        x = 32 + side * spread - 4 + look
        shape = eyes
        if eyes == "wink":
            shape = "open" if side < 0 else "happy"
        pixels.update(text(EYES[shape], x, eye - 5, FACE_COLORS))
        if eyes == "sad":
            brow = ["...kk", ".kk..", "kk..."] if side < 0 else ["kk...", "..kk.", "...kk"]
            pixels.update(text(brow, x + (1 if side < 0 else 2), eye - 10, FACE_COLORS))
            pixels.update(text([".u.", ".u.", "uuu", "uwu", ".u."],
                               x + (0 if side < 0 else 5), eye + 5, FACE_COLORS))

    style, top = pet["mouth"]
    if style == "beak":
        drawing = MOUTHS["beak open" if mouth in ("open", "yawn") else "beak"]
    else:
        drawing = MOUTHS[mouth if mouth in MOUTHS else style]
    if pet["nose"]:
        nose, y = pet["nose"]
        pixels.update(text(NOSES[nose], 32 - len(NOSES[nose][0]) // 2 + look, y, FACE_COLORS))
    # odd widths are centred on column 32, even ones around the middle line
    pixels.update(text(drawing, 32 - len(drawing[0]) // 2 + look, top, FACE_COLORS))
    return pixels


@lru_cache(maxsize=32)
def water_glass(tenths):
    """A glass with a straw, filled to `tenths` / 10."""
    cup = polygon([(1, 5), (15, 5), (13, 22), (3, 22)], 0.8)
    level = 21 - tenths * 1.35
    marks = []
    if tenths:
        marks = [(rect(0, level, 20, 30), "#6ccbf4"), (rect(0, 18, 20, 30), "#46a8e0"),
                 (rect(0, level, 20, level + 1.5), "#c4ecfc")]
    marks.append((rect(4, 8, 6, 19), "#f4fcff"))
    straw = paint(stroke([(9, 14), (11, 3), (15, -1)], 1.4), "#ff8fb0")
    return {**straw, **paint(cup, "#e2f5fc", marks, shade=False),
            **{(x, y): color for (x, y), color in straw.items() if y < 5}}


def compose(animal, color="", accessories=(), eyes="open", lift=0, wag=0, glass=True,
            step=0, lean=0, squash=0, hearts=None, mouth=None, look=0, twitch=0,
            wave=False, drink=None, zzz=None):
    """Return HEIGHT rows of WIDTH colors ("#rrggbb" or None).

    An empty color means the animal's natural color. `eyes` is a key of EYES or "wink";
    `mouth` can be "open", "yawn" or "sad".
    Poses: `lift` raises the animal, `wag` raises its tail, `step` lifts the left (-1)
    or right (1) foot, `lean` tilts the top sideways, `squash` makes it crouch, `look`
    turns the face, `twitch` flicks an ear, `wave` raises a paw.
    `drink` (0..1) lifts the glass to the mouth and empties it. A number for `hearts` or
    `zzz` adds floating hearts or Z's; counting it up makes them rise.
    """
    animal = animal if animal in SPECIES else DEFAULT
    if mouth is None and eyes in ("happy", "love"):
        mouth = "open"
    if mouth is None and eyes == "sad":
        mouth = "sad"
    layers = []

    def add(group, pixels):
        rise = 2 * lift
        down = 2 * squash if group in UPPER else 0
        if group == "tail":
            down -= 2 * wag
        elif group == "foot_l" and step < 0 or group == "foot_r" and step > 0:
            down -= 4
        elif group == "ear_l" and twitch < 0 or group == "ear_r" and twitch > 0:
            down += 2
        elif group.startswith("arm") and drink is not None:
            down -= 5
        moved = {}
        for (x, y), tint in pixels.items():
            y += down
            if lean:
                x += round(2 * lean * min(1, max(0, 62 - y) / 40))
            moved[LEFT + x, TOP + y - rise] = tint
        layers.append(moved)

    for group, pixels in _body(animal, color):
        if group == ("arm_r" if wave else "arm_up"):
            continue
        add(group, pixels)
    add("face", _face(animal, eyes, mouth, look))
    for name in ACCESSORIES:                       # a fixed order, so glasses end up on top
        if name in accessories:
            add("head", _accessory(name, animal))

    if drink is not None:                          # up to the mouth, then gulp
        raised = min(1.0, drink / 0.25)
        full = 1 - min(1.0, max(0.0, (drink - 0.25) / 0.65))
        mouth_top = SPECIES[animal]["mouth"][1]
        x, y = -10 + 36 * raised, 42 + (mouth_top - 4 - 42) * raised
        layers.append({(LEFT + round(x) + px, TOP + round(y) + py - 2 * lift): tint
                       for (px, py), tint in water_glass(round(full * 10)).items()})
    elif glass:
        layers.append({(LEFT - 10 + px, TOP + 42 + py): tint
                       for (px, py), tint in water_glass(10).items()})
    if hearts is not None:
        colors = {"O": INK, "r": "#f2557a", "w": "#ffd0dc"}
        for x, delay in ((1, 0), (WIDTH - 11, 11)):
            rise = (hearts * 2 + delay) % 28
            layers.append(text(HEART, x + (rise // 7) % 2, 34 - rise, colors))
    if zzz is not None:
        colors = {"O": INK, "z": "#c9d8ff"}
        for n in range(3):
            rise = (zzz + n * 10) % 30
            layers.append(text(ZED, WIDTH - 22 + rise // 2, 28 - rise, colors))
    return grid(WIDTH, HEIGHT, *layers)
