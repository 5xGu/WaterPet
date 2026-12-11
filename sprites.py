"""Pixel art for the pets. No GUI code: `compose` returns a grid of colors.

Each animal is the LEFT half of a 32 x 32 sprite and gets mirrored. Tails, faces and
accessories are stamped on separately. One letter is one pixel, "." is transparent:

    o outline   b main color   s shadow   h highlight   d dark accent
    c cream     C cream shadow p pink     k eyes        w white       y yellow
"""

WIDTH, HEIGHT = 44, 37
LEFT, TOP = 6, 5          # where the 32 x 32 animal sits on the canvas
DEFAULT = "foxling"
ACCESSORIES = ["party hat", "glasses", "bow tie", "flower"]

FOXLING = """
................
................
................
...ooo..........
..odddoo........
.odddddbo.......
.oddbppbbo......
.odbpppppbo.....
.obbppppppbooooo
.obbpppppppbohhh
..obbppppbbbbhhh
...obbppbbbbbbbb
....obbbbbbbbbbb
....obbbbbbbbbbb
....obbbbbbbbbbb
....obbbbbbbbbbb
....obbbbbbbbbbb
....osbbbbbbbbbb
.....osbbbbbbbbb
......ossbbbbbbb
....oooooossbbbb
...occccccoooooo
..occccccccccccc
.occcccccccccccc
..oooccccccccccc
....occCcccccccc
.....oooCcccCccc
.....obboCcooCcc
....obbbboCobooC
....obbbbsobhbbo
....obbsbsobbbbo
.....ooooooooooo
"""

FOXLING_TAIL = """
......oo.....
.....occo....
....occcco...
...occcccco..
...ocCccccco.
..obbCcCcCco.
..obbbCbCbbo.
.obbbbbbbbbbo
.obbbbbbbbbbo
obbbbbbbbbbso
obbbbbbbbbbso
obbbbbbbbbso.
obbbbbbbbsso.
.obbbbbbsso..
..obbbsssoo..
...ooooo.....
"""

CAT = """
................
................
................
................
................
................
....ooo.........
...obbboo.......
...obppbbo......
...obpppbbo.oooo
...obpppbboobbbb
...obbppbbbbbbsb
...obbbbbbbbbbsb
...obbbbbbbbbbbb
..obbbbbbbbbbbbb
..obbbbbbbbbbbbb
..ossbbbbbbbbbbb
..obbbbbbbbbcccc
..ossbbbbbbccccc
...obbbbbbcccccc
....obbbbbbccccc
.....ooobbbbbccc
........oooooooo
.......obbbbbccc
......obbbbbcccc
......obbbbccccc
......obbbbccccc
.....obbbbbccccc
.....osbbbobbbcc
.....osbbbobbbbo
.....osbbbobbbbo
......oooooooooo
"""

CAT_TAIL = """
...ooo...
..occco..
..occcbo.
..obbbbo.
...oobbbo
.....obbo
.....osso
.....obbo
....obbbo
...obbbo.
.oobbbbo.
obbbbbo..
obbbbo...
.oooo....
"""

BUNNY = """
........ooo.....
.......obbbo....
.......obpbbo...
.......obppbo...
.......obppbo...
.......obppbo...
........obppbo..
........obppbo..
........obppbo..
........obbbbooo
......ooobbbbbbb
.....obbbbbbbbbb
....obbbbbbbbbbb
...obbbbbbbbbbbb
...obbbbbbbbbbbb
...obbbbbbbbbbbb
...obbbbbbbbbbbb
...obbbbbbbbbbcc
...osbbbbbbbbccc
....osbbbbbbbccc
.....oossbbbbbbc
.......ooooooooo
........obbbbccc
.......obbbbcccc
......obbbbccccc
......obbbbccccc
......obbbbccccc
.....obbbbbbcccc
.....osbbbbbbbbb
....obbbbbboobbb
....obbbbbbbobbb
.....ooooooooooo
"""

BUNNY_TAIL = """
.ooo.
occco
occCo
oCCCo
.ooo.
"""

BEAR = """
................
................
................
................
................
................
....oooo........
...obbbbo.......
..obbppbbo......
..obppppbo..oooo
..obpppboooobbbb
..obbpbobbbbbbbb
...obbobbbbbbbbb
....obbbbbbbbbbb
...obbbbbbbbbbbb
...obbbbbbbbbbbb
...obbbbbbbbbbbb
...obbbbbbbbcccc
...obbbbbbbccccc
....obbbbbbccccc
....osbbbbbbcccc
.....oossbbbbbbb
.......ooooooooo
......obbbbbbccc
.....obbbbbccccc
....obbbbbcccccc
....obsbbbcccccc
....obsbbbcccccc
.....oosbbbccccc
.....obbbbbobbbb
.....obppbbobbbb
......oooooooooo
"""

FROG = """
................
................
................
................
................
................
................
................
................
....ooooo.......
...obbbbbo......
..obwwwwwbo.....
.obwwwwwwwbooooo
.obwwwwwwwbbbbbb
.obwwwwwwwbbbbbb
.obbwwwwwbbbbbbb
.obbbbbbbbbbbbbb
obbbbbbbbbbbbbbb
obbbbbbbbbbbbbbb
obbbbbbbbbbbbbbb
osbbbbbbbbbbbbbb
.osbbbbbbbbbbbbb
..oossbbbbbbbbbb
....oooooooooooo
.....obbbccccccc
....obbbcccccccc
...obbbbcccccccc
...obbsbcccccccc
..obbsbboccccccc
..obbsbbobbocccc
.obbbbbbobbbocco
.ooooooooooooooo
"""

PENGUIN = """
................
................
................
................
................
................
................
...........ooooo
.........oobbbbb
........obbbbbbb
.......obbbbbbbb
......obbbbbbbbb
......obbbcccbbb
.....obbcccccccb
.....obccccccccc
.....obccccccccc
.....obccccccccc
.....obccccccccc
.....obccccccccc
.....obbcccccccc
.....obbbccccccc
....obbbbbcccccc
...obbbbbccccccc
..obbobbcccccccc
.obbo.obcccccccc
.obo..obcccccccc
.oo...obcccccccc
......obbccccccc
......obbbcccccc
.......obbbbCCCC
......oyyyyyoooo
......ooooooo...
"""

AXOLOTL = """
................
................
................
................
................
................
................
................
................
.oo.............
oddo.......ooooo
oddddo..ooobbbbb
.ooddddobbbbbbbb
....oodbbbbbbbbb
.oooooobbbbbbbbb
odddddobbbbbbbbb
.oooooobbbbbbbbb
....oodbbbbbbbbb
.ooddddbbbbbbbbb
oddddoobbbbbbbbb
.ooo...obbbbbbbb
........oosbbbbb
..........oooooo
.........obbbccc
........obbbcccc
.......obbbbcccc
.....oobbbbccccc
....obbboobccccc
.....ooo.obccccc
.........obbbccc
........obbbobbb
........oooooooo
"""

AXOLOTL_TAIL = """
......oo.
.....oddo
....obddo
...obbdo.
..obbbdo.
.obbbdo..
obbbbo...
obbbo....
.ooo.....
"""

RED_PANDA = """
................
................
................
................
................
................
...oooo.........
..occccoo.......
.occddccbo......
.ocddddcbo..oooo
.occddcbboooobbb
..occbbbbbbbbbbb
...obbbbbbbbbbbb
...obbbbbbccbbbb
..obbbbbbbccbbbb
..obbbbbbbbbbbbb
..obccbbbbbbbbbb
..occccbbbbbcccc
..occccbbbbccccc
...occccbbcccccc
....oocccccccccc
......ooocccccCC
.........ooooooo
.......obbbbbddd
......obbbbddddd
......obbbbddddd
......obbbbddddd
.....obbbbbbdddd
.....obddddobddd
.....odddddodddd
.....odddddodddd
......oooooooooo
"""

RED_PANDA_TAIL = """
.....ooo...
...oobbbo..
..obbbbbbo.
..ocCcccco.
.obbbbbbbbo
.obbbbbbbbo
.occcccCcco
obbbbbbbbbo
obbbbbbbbo.
occccccco..
obbbbbbo...
.obbbbo....
..oooo.....
"""

# eyes: top-left of the left eye. hat: row the hat sits on. neck: row of the bow tie.
SPECIES = {
    "foxling": dict(art=FOXLING, color="#c07f46", eyes=(9, 13), mouth=("happy", 17),
                    hat=10, neck=21, tail=(FOXLING_TAIL, 25, 15)),
    "cat": dict(art=CAT, color="#f2a057", eyes=(8, 14), mouth=("cat", 17),
                hat=11, neck=22, tail=(CAT_TAIL, 25, 17)),
    "bunny": dict(art=BUNNY, color="#d9d2e3", eyes=(8, 14), mouth=("cat", 17),
                  hat=11, neck=21, tail=(BUNNY_TAIL, 26, 24)),
    "bear": dict(art=BEAR, color="#a9714b", eyes=(8, 13), mouth=("bear", 17),
                 hat=11, neck=22),
    "frog": dict(art=FROG, color="#7cc45a", eyes=(6, 11), mouth=("wide", 19),
                 hat=13, neck=23, flower=(23, 4)),
    "penguin": dict(art=PENGUIN, color="#4d6296", eyes=(10, 14), mouth=("beak", 18),
                    hat=9, neck=22),
    "axolotl": dict(art=AXOLOTL, color="#f7a8bd", eyes=(9, 14), mouth=("grin", 17),
                    hat=12, neck=22, tail=(AXOLOTL_TAIL, 22, 22), extra={"d": "#e4567f"}),
    "red panda": dict(art=RED_PANDA, color="#cd5f35", eyes=(8, 14), mouth=("cat", 18),
                      hat=11, neck=22, tail=(RED_PANDA_TAIL, 24, 18)),
}

# big shiny eyes are most of the cuteness
EYES = {
    "open": [".kk.", "wwkk", "wwkk", "kkkw", ".kk."],
    "closed": ["....", "....", "k..k", ".kk.", "...."],
    "happy": ["....", ".kk.", "k..k", "....", "...."],
    "sad": ["....", ".kk.", "kkkk", "wwkk", ".kk."],
}

BALLOON = [
    "..OOOOO..", ".OrrrrrO.", "OrwwrrrrO", "OrwrrrrrO", "OrrrrrrrO", "OrrrrrrrO",
    ".OrrrrrO.", "..OrrrO..", "...OrO...", "....O....",
]

# for the progress display: a drop for the meter, a blossom for the meadow
DROP = ["..O..", ".OuO.", ".OuO.", "OuuuO", "OwuuO", "OuuuO", ".OOO."]
BLOSSOM = [".#.", "#y#", ".#.", ".g.", ".g."]
BLOSSOM_COLORS = ["#f7a8bd", "#fff1d6", "#ffd35c", "#a583d6", "#e0664f"]

HEART = """
.OO.OO.
OrrOrrO
OrwrrrO
.OrrrO.
..OrO..
...O...
"""

MOUTHS = {
    "happy": ["..kk..", "k.kk.k", ".kppk."],
    "cat": ["..pp..", "k.kk.k", ".k..k."],
    "bear": [".kkkk.", "..kk..", ".k..k."],
    "wide": ["k..........k", ".kkkkkkkkkk."],
    "grin": ["k....k", ".kkkk."],
    "beak": [".oooooo.", "oyyyyyyo", ".oyyyyo.", "..oooo.."],
}

PARTY_HAT = """
....OO....
...OyyO...
....OO....
...OvvO...
...OyyO...
..OvvvvO..
..OyyyyO..
.OvvvvvvO.
.OOOOOOOO.
"""

BOW_TIE = """
OOO....OOO
OrrOOOOrrO
OrrrrrrrrO
OrrOOOOrrO
OOO....OOO
"""

FLOWER = """
..OOO..
.OfffO.
OffyffO
OfyyyfO
OffyffO
.OfffO.
..OOO..
"""

LENS = """
.GGGGG.
G.....G
G.....G
G.....G
G.....G
G.....G
.GGGGG.
"""

WATER_GLASS = """
OOOOOOOO
OggggggO
OwuuuuuO
OwuuuuuO
OuuuuuuO
OuuuuUuO
.OUuuUO.
.OUUUUO.
.OOOOOO.
"""


def _mix(a, b, t):
    pairs = ((int(a[i:i + 2], 16), int(b[i:i + 2], 16)) for i in (1, 3, 5))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in pairs)


def palette(color):
    """All colors of a sprite. Shades follow the main color, so any color works."""
    return {
        "o": _mix(color, "#1e1024", 0.72), "b": color,
        "s": _mix(color, "#3a1648", 0.25), "h": _mix(color, "#fff4d6", 0.35),
        "d": _mix(color, "#2a1220", 0.55),
        "c": "#fbeaca", "C": "#e2c193", "p": "#f2849e", "k": "#241426",
        "w": "#ffffff", "y": "#ffc23d",
        # accessories and water glass
        "O": "#241426", "r": "#e5484d", "v": "#9b6bdf", "f": "#ff9ecb",
        "G": "#2f4a9a", "g": "#dff4fb", "u": "#6cc9f0", "U": "#3e9fd6",
    }


def compose(animal, color="", accessories=(), eyes="open", lift=0, wag=0, glass=True,
            step=0, lean=0, squash=0, hearts=None):
    """Return HEIGHT rows of WIDTH colors ("#rrggbb" or None).

    An empty color means the animal's natural color. `eyes` is a key of EYES.
    Poses: `lift` raises the animal, `wag` raises its tail, `step` lifts the left (-1)
    or right (1) foot, `lean` tilts the top sideways, `squash` makes it crouch.
    A number for `hearts` adds floating hearts; counting it up makes them rise.
    """
    pet = SPECIES.get(animal, SPECIES[DEFAULT])
    colors = {**palette(color or pet["color"]), **pet.get("extra", {})}
    grid = [[None] * WIDTH for _ in range(HEIGHT)]

    def dot(x, y, key):
        if key != "." and 0 <= y < HEIGHT and 0 <= x < WIDTH:
            grid[y][x] = colors[key]

    def put(rows, x, y):
        for dy, row in enumerate(rows):
            for dx, key in enumerate(row):
                dot(x + dx, y + dy, key)

    def on_pet(rows, x, y, feet=False):
        for dy, row in enumerate(rows):
            for dx, key in enumerate(row):
                px, py = x + dx, y + dy
                if feet and step and py >= 28 and (px < 16) == (step < 0):
                    py -= 2
                elif py < 24:
                    py += squash
                px += round(lean * min(1, max(0, 31 - py) / 20))
                dot(LEFT + px, TOP - lift + py, key)

    if "tail" in pet:
        art, x, y = pet["tail"]
        on_pet(art.split(), x, y - wag)
    on_pet([row + row[::-1] for row in pet["art"].split()], 0, 0, feet=True)

    ex, ey = pet["eyes"]
    for x in (ex - 1, 29 - ex):                  # left eye and its mirror image
        on_pet(EYES[eyes], x, ey)
    if eyes == "sad":
        for x in (ex, 31 - ex):                  # tears
            on_pet(["u", "u"], x, ey + 5)
    for x in (ex - 3, 32 - ex):                  # rosy cheeks
        on_pet(["ppp"], x, ey + 5)
    mouth, y = pet["mouth"]
    on_pet(MOUTHS[mouth], 16 - len(MOUTHS[mouth][0]) // 2, y)

    if "bow tie" in accessories:
        on_pet(BOW_TIE.split(), 11, pet["neck"])
    if "party hat" in accessories:
        rows = PARTY_HAT.split()
        on_pet(rows, 11, pet["hat"] - len(rows) + 1)
    if "flower" in accessories:
        on_pet(FLOWER.split(), *pet.get("flower", (20, pet["hat"] - 3)))
    if "glasses" in accessories:
        for x in (ex - 3, 28 - ex):
            on_pet(LENS.split(), x, ey - 1)
        on_pet(["G" * (24 - 2 * ex)], ex + 4, ey + 1)

    if glass:
        rows = WATER_GLASS.split()
        put(rows, 1, TOP + 32 - len(rows))
    if hearts is not None:
        for x, delay in ((0, 0), (WIDTH - 7, 7)):
            put(HEART.split(), x, 16 - (hearts + delay) % 14)
    return grid
