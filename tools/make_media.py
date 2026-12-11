"""Renders the README's pictures from the real app, off screen, into docs/.

    .venv/bin/pip install pillow
    .venv/bin/python tools/make_media.py
"""
import os
import random
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["HOME"] = tempfile.mkdtemp()          # never touch real settings

from PIL import Image, ImageDraw, ImageFont
from PySide6.QtCore import QPoint
from PySide6.QtGui import QGuiApplication, QImage, QRegion
from PySide6.QtWidgets import QApplication, QWidget

import campfire
import gaits
import main
import pet
import schedule
import sprites
import theme

DOCS = ROOT / "docs"
INK, PAPER = "#2b1b2e", "#fff1d6"
STEP = 80                                        # ms per GIF frame
pet._open_sides = lambda: [1]                    # always come from the right


def grab(widget, background=False):
    """A widget as a PIL image."""
    image = QImage(widget.size(), QImage.Format_ARGB32_Premultiplied)
    image.fill(0)
    flags = QWidget.RenderFlag.DrawChildren
    if background:
        flags |= QWidget.RenderFlag.DrawWindowBackground
    widget.render(image, QPoint(0, 0), QRegion(), flags)
    image = image.convertToFormat(QImage.Format_RGBA8888)
    return Image.frombuffer("RGBA", (image.width(), image.height()), bytes(image.constBits()),
                            "raw", "RGBA", image.bytesPerLine(), 1)


def font(size):
    return ImageFont.truetype(str(theme.FONT_FILE), size)


# ---- a pretend desktop for the pets to walk on -----------------------------------------


def desktop():
    area = QGuiApplication.primaryScreen().availableGeometry()
    width, height = area.width(), area.height() + 40
    image = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(image)
    for y in range(0, height, 4):
        t = y / height
        draw.rectangle([0, y, width, y + 3],
                       fill=(int(140 + 40 * t), int(178 - 12 * t), int(196 + 6 * t), 255))
    # somebody is working on something
    for left, top, right, bottom in ((40, 50, 470, 420), (300, 120, 760, 470)):
        draw.rounded_rectangle([left, top, right, bottom], 10, fill="#eef1f4",
                               outline="#7d8b98", width=2)
        draw.rounded_rectangle([left, top, right, top + 28], 10, fill="#cdd6de")
        for i, color in enumerate(("#ee7d6f", "#f2c14e", "#7cc45a")):
            draw.ellipse([left + 12 + 18 * i, top + 9, left + 22 + 18 * i, top + 19], fill=color)
        for line in range((bottom - top - 70) // 22):
            long = 90 + (line * 97 + left) % (right - left - 150)
            draw.rectangle([left + 24, top + 50 + 22 * line, left + 24 + long,
                            top + 57 + 22 * line], fill="#c3ccd5")
    floor = area.bottom() + 1
    draw.rectangle([0, floor, width, height], fill="#3b3550")
    for i in range(6):
        draw.rounded_rectangle([14 + 34 * i, floor + 8, 38 + 34 * i, floor + 32], 5,
                               fill=("#ee7d6f", "#f2c14e", "#7cc45a", "#6ea8e8",
                                     "#a583d6", "#d9d2e3")[i])
    return image


def screen(window, wallpaper):
    """The pretend desktop with the pet window on it."""
    frame = wallpaper.copy()
    if window.isVisible():
        layer = grab(window)
        opacity = window.windowOpacity()
        if opacity < 1:
            layer.putalpha(layer.getchannel("A").point(lambda a: int(a * opacity)))
        full = Image.new("RGBA", frame.size)
        full.paste(layer, (window.x(), window.y()))
        frame.alpha_composite(full)
    return frame


def corner(frame, width, height):
    """The bottom right part of the screen, where the pets are."""
    return frame.crop((frame.width - width, frame.height - 28 - height,
                       frame.width, frame.height - 28))


# ---- driving the pet window by hand, so that every picture is repeatable ----------------


def visit(animal="foxling", sips=0, snoozes=0, **settings):
    cfg = {**schedule.DEFAULTS, "animal": animal, **settings}
    window = pet.PetWindow()
    window.appear(cfg, snoozes, sips)
    window.walk.stop()
    for avatar in window._pets():
        avatar.timer.stop()
        avatar.boredom = 10_000                  # no random antics in pictures
    return window


def arrive(window):
    window.entrance = "walk"
    window._walk_step(1.0)
    window._walk_done()
    quiet(window)
    say_all(window)


def quiet(window):
    """Stop the window's own timers; we move time along ourselves."""
    for timer in (window.typing, window.goodbye, window.doze, window.give_up, window.carry,
                  window.painting, window.butterfly.timer):
        timer.stop()


def say_all(window):
    window.typed = len(window.text)
    window._show_typed()


def tick(window, times=1):
    for _ in range(times):
        for avatar in window._pets():
            avatar._tick()


def still(name, window, width=520, height=500):
    frame = screen(window, desktop())
    left = max(0, min(window.x() + window.width() // 2 - width // 2, frame.width - width))
    bottom = frame.height - 16                   # a strip of the task bar stays in view
    frame.crop((left, bottom - height, left + width, bottom)).save(
        DOCS / f"{name}.png", optimize=True)
    window.dismiss()
    print(name)


def save_gif(name, frames, step=STEP):
    # one palette for all frames, so that colors don't flicker
    sample = Image.new("RGB", (frames[0].width, frames[0].height * 6))
    for i in range(6):
        sample.paste(frames[i * (len(frames) - 1) // 5], (0, i * frames[0].height))
    palette = sample.quantize(colors=255)
    reduced = [f.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE)
               for f in frames]
    reduced[0].save(DOCS / f"{name}.gif", save_all=True, append_images=reduced[1:],
                    duration=step, loop=0, optimize=True)
    print(name, len(frames), "frames")


# ---- the scenarios ----------------------------------------------------------------------


def scenarios():
    random.seed(4)
    w = visit()
    arrive(w)
    still("first-visit", w)

    random.seed(2)
    w = visit(sips=3)
    arrive(w)
    w._answer("happy")
    quiet(w)
    say_all(w)
    tick(w, 11)
    still("cheers", w)

    random.seed(8)
    w = visit(snoozes=1, sips=1)
    arrive(w)
    still("later", w)

    random.seed(1)
    w = visit("cat", sips=1)
    arrive(w)
    w._fall_asleep()
    quiet(w)
    say_all(w)
    tick(w, 7)
    still("nap", w)

    random.seed(5)
    w = visit("bunny")
    arrive(w)
    w.stroke(w.avatar)
    quiet(w)
    say_all(w)
    tick(w, 8)
    still("petting", w)

    random.seed(3)
    w = visit("red panda")
    arrive(w)
    w.pick_up()
    quiet(w)
    w.move(w.x() - 40, w.y() - 130)
    tick(w, 3)
    w._dangle()
    still("carried", w)

    random.seed(11)
    w = visit(sips=6)
    arrive(w)
    for _ in range(14):
        w.butterfly._tick()
    still("friends", w)

    random.seed(6)
    w = visit(sips=7)
    arrive(w)
    w._answer("happy")
    quiet(w)
    say_all(w)
    tick(w, 32)
    w.rainbow = 12
    for _ in range(30):
        w.butterfly._tick()
    quiet(w)
    still("goal", w)


def story():
    """The animation at the top of the README: come in, ask, cheers, leave."""
    random.seed(9)
    wallpaper = desktop()
    frames = []
    w = visit(sips=5)
    w.entrance, w.gait = "walk", "bound"
    clock = [0]

    def shoot():
        frames.append(corner(screen(w, wallpaper), 620, 500))
        before, clock[0] = clock[0] // 100, clock[0] + STEP
        tick(w, clock[0] // 100 - before)

    walk = gaits.enter_duration("walk", w.gait)
    for ms in range(0, walk, STEP):
        w._walk_step(ms / walk)
        shoot()
    w._walk_step(1.0)
    w._walk_done()
    quiet(w)
    for i in range(36):
        w.typed = min(len(w.text), i * 3)
        w._show_typed()
        w.butterfly._tick()
        shoot()
    w._answer("happy")
    quiet(w)
    for i in range(52):
        w.typed = min(len(w.text), i * 3)
        w._show_typed()
        w.rainbow = max(w.rainbow, 0)
        w.butterfly._tick()
        shoot()
    w._leave("balloon")
    walk = gaits.leave_duration("balloon", w.gait)
    for ms in range(0, walk, STEP):
        w.walk.stop()
        w._walk_step(ms / walk)
        shoot()
    w.dismiss()
    frames += [corner(wallpaper, 620, 500)] * 10
    save_gif("hello", frames)


def transitions(name, cast, leaving):
    """A grid of different ways to come in (or to go), all playing at once."""
    wallpaper = desktop()
    windows, durations = [], []
    for how, animal in cast:
        random.seed(len(how))
        w = visit(animal)
        if leaving:
            arrive(w)
            w.bubble.hide()
            w._leave(how)
            w.walk.stop()
            w._stand_still()
            durations.append(gaits.leave_duration(how, w.gait))
        else:
            w.entrance = how
            durations.append(gaits.enter_duration(how, w.gait))
        windows.append(w)

    lead = 700 if leaving else 0
    total = lead + max(durations) + 900
    cell_w, cell_h, gap = 280, 230, 6
    frames, ticks = [], 0
    for ms in range(0, total, STEP):
        sheet = Image.new("RGBA", (3 * cell_w + 4 * gap, 2 * cell_h + 3 * gap), INK)
        for i, ((how, animal), w, duration) in enumerate(zip(cast, windows, durations)):
            t = (ms - lead) / duration
            if 0 <= t < 1:
                w._walk_step(t)
            elif t >= 1:
                if leaving:
                    w.hide()
                elif w.state == "entering":
                    w._walk_step(1.0)
                    w._stand_still()
                    w.state = "asking"
            if ms // 100 > ticks:
                tick(w)
            shown = screen(w, wallpaper)
            if not leaving and ms == 0:
                w.show()
            cell = corner(shown, 420, 345).resize((cell_w, cell_h), Image.NEAREST)
            draw = ImageDraw.Draw(cell)
            label = how
            box = draw.textbbox((10, 6), label, font=font(24))
            draw.rectangle([box[0] - 6, box[1] - 4, box[2] + 6, box[3] + 4], fill=PAPER,
                           outline=INK, width=2)
            draw.text((10, 6), label, font=font(24), fill=INK)
            sheet.paste(cell, (gap + i % 3 * (cell_w + gap), gap + i // 3 * (cell_h + gap)))
        ticks = ms // 100
        frames.append(sheet)
    for w in windows:
        w.dismiss()
    save_gif(name, frames)


class Clock:
    """Stands in for the campfire's stopwatch."""

    def __init__(self):
        self.ms = 0

    def elapsed(self):
        return self.ms

    def start(self):
        pass


def campfires():
    random.seed(7)
    cfg = {**schedule.DEFAULTS, "accessories": ["scarf"]}
    fire = campfire.Campfire()
    fire.celebrate(cfg, 8, 5)
    fire.timer.stop()
    fire.clock = Clock()
    for avatar, *_ in fire.pets:
        avatar.timer.stop()
        avatar.boredom = 10_000
    fire.snowing = False

    def at(ms):
        fire.clock.ms = ms
        for avatar, *_ in fire.pets:
            avatar.frame = ms // 100
        fire._tick()
        return grab(fire)

    save_gif("campfire", [at(ms).resize((690, 465), Image.LANCZOS)
                          for ms in range(0, 8000, 120)], 120)
    fire.snowing = True
    at(94_500).save(DOCS / "campfire-winter.png", optimize=True)
    print("campfire-winter")
    fire.close_party()


def gallery():
    names = list(sprites.SPECIES)
    dressed = [("foxling", "", ["crown"]), ("cat", "#8b8598", ["glasses", "bow tie"]),
               ("frog", "", ["party hat"]), ("penguin", "", ["scarf"]),
               ("bunny", "#f7a8bd", ["flower", "headphones"])]
    looks = [(n, "", [], n) for n in names]
    looks += [(a, c, acc, " + ".join(acc)) for a, c, acc in dressed]
    sheet = Image.new("RGBA", (5 * 180 + 20, 3 * 196 + 20), PAPER)
    draw = ImageDraw.Draw(sheet)
    for i, (animal, color, accessories, label) in enumerate(looks):
        art = grab_sprite(animal, color, accessories)
        x, y = 12 + i % 5 * 180, 8 + i // 5 * 196
        sheet.alpha_composite(art, (x, y))
        draw.text((x + 88, y + 180), label, font=font(24), fill=INK, anchor="mm")
    sheet.save(DOCS / "pets.png", optimize=True)
    print("pets")


def grab_sprite(animal, color, accessories):
    image = pet.sprite_image(animal, color, accessories, glass=False)
    image = image.convertToFormat(QImage.Format_RGBA8888)
    art = Image.frombuffer("RGBA", (image.width(), image.height()), bytes(image.constBits()),
                           "raw", "RGBA", image.bytesPerLine(), 1)
    return art.resize((art.width * 2, art.height * 2), Image.NEAREST)


def settings():
    random.seed(1)
    dialog = main.Settings({**schedule.DEFAULTS, "accessories": ["scarf"]}, 4)
    dialog.preview.timer.stop()
    dialog.show()
    QApplication.processEvents()
    grab(dialog, background=True).save(DOCS / "settings.png", optimize=True)
    dialog.close()
    print("settings")


if __name__ == "__main__":
    app = QApplication([])
    theme.load_font(app)
    DOCS.mkdir(exist_ok=True)
    scenarios()
    story()
    transitions("entrances", [("balloon", "bunny"), ("umbrella", "frog"),
                              ("bubble", "axolotl"), ("box", "cat"),
                              ("splash", "duckling"), ("poof", "red panda")], leaving=False)
    transitions("exits", [("rocket", "penguin"), ("balloon", "bear"), ("bubble", "otter"),
                          ("splash", "frog"), ("dig", "foxling"), ("poof", "cat")],
                leaving=True)
    campfires()
    gallery()
    settings()
