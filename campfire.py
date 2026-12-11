"""The reward for reaching the daily goal: everyone together around a campfire.

The longer your streak, the more fireflies join. In winter it snows. After a while the
pets nod off; click one to wake it up.
"""
from datetime import date
from math import sin

from PySide6.QtCore import QElapsedTimer, QRect, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

import antics
import gaits
import personality
import props
import sprites
from pet import Avatar, draw_art
from theme import INK, LEAF, OVERLAY, PANEL_STYLE, PixelButton, PixelPanel, pixel_box

WIDTH, HEIGHT = 920, 620
HORIZON = 280
SCALE = 2
FIRE_SCALE = 3
BEDTIME = 45_000                    # ms until the first pet nods off; the others follow
# where each animal sits: (middle, floor). The first one is your own pet.
SEATS = [(285, 598), (255, 355), (390, 335), (530, 335), (665, 355),
         (150, 440), (770, 440), (120, 545), (800, 545), (635, 598)]
SKY = ["#231c42", "#292149", "#2f2551", "#392b5a", "#463263"]     # from the top down
STARS = [(40, 150), (95, 205), (150, 130), (235, 175), (320, 135), (405, 180),
         (480, 145), (545, 120), (600, 165), (30, 245), (690, 135), (715, 205),
         (885, 240), (460, 215), (190, 235)]
TREES = [(40, 70), (88, 48), (170, 60), (330, 40), (590, 46), (730, 66), (845, 52),
         (885, 78)]                                         # (middle, height)
FIREFLIES = [((i * 211 + 70) % (WIDTH - 100) + 40, 235 + (i * 137) % 300) for i in range(30)]


class Fire(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.frame = 0
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setGeometry(WIDTH // 2 - 24 * FIRE_SCALE, 335, 48 * FIRE_SCALE, 57 * FIRE_SCALE)

    def paintEvent(self, _):
        draw_art(QPainter(self), props.fire(self.frame), 0, 0, FIRE_SCALE)


class Campfire(QWidget):
    closed = Signal()

    def __init__(self):
        super().__init__(None, OVERLAY)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_MacAlwaysShowToolWindow)
        self.setFixedSize(WIDTH, HEIGHT)

        self.pets = []                        # (avatar, seat, gait, delay in ms)
        self.awake_until = {}                 # pets you clicked stay up a bit longer
        self.fire = None
        self.streak, self.snowing, self.now = 0, False, 0
        self.bubble = PixelPanel()
        self.bubble.setParent(self)
        self.bubble.setStyleSheet(PANEL_STYLE)
        self.bubble.setGeometry(70, 16, WIDTH - 140, 110)
        box = QVBoxLayout(self.bubble)
        box.setContentsMargins(15, 10, 15, 12)
        self.label = QLabel(wordWrap=True, alignment=Qt.AlignCenter)
        self.label.setStyleSheet("font-size: 24px;")
        box.addWidget(self.label)
        close = PixelButton("Good night", fill=LEAF)
        close.clicked.connect(self.close_party)
        box.addWidget(close, alignment=Qt.AlignHCenter)

        self.clock = QElapsedTimer()
        self.timer = QTimer(self, interval=40)
        self.timer.timeout.connect(self._tick)

    def celebrate(self, cfg, sips, streak=0):
        for avatar, *_ in self.pets:
            avatar.deleteLater()
        if self.fire:
            self.fire.deleteLater()
        own = cfg["animal"] if cfg["animal"] in sprites.SPECIES else sprites.DEFAULT
        names = [own] + [n for n in sprites.SPECIES if n != own]
        self.pets, self.awake_until, self.fire = [], {}, None
        self.streak, self.snowing = streak, date.today().month in (12, 1, 2)
        # back row first, then the fire, then everyone in front of it
        for i in sorted(range(len(SEATS)), key=lambda i: SEATS[i][1]):
            if self.fire is None and SEATS[i][1] > 480:
                self.fire = Fire(self)
                self.fire.show()
            avatar = Avatar(SCALE, glass=False, parent=self)
            look = cfg if i == 0 else {**cfg, "animal": names[i], "color": "", "accessories": []}
            avatar.configure(look)
            avatar.frame = 7 * i
            avatar.timer.start()
            avatar.show()
            gait = personality.PETS[names[i]]["gait"]
            self.pets.append((avatar, SEATS[i], gait, i * 350))     # one after another
        text = f"{sips} of {cfg['goal']} sips! " + personality.get(cfg)["campfire"]
        if streak > 1:
            text += f" That's {streak} days in a row!"
        self.label.setText(text)
        self.bubble.raise_()
        area = QGuiApplication.primaryScreen().availableGeometry()
        self.move(area.center().x() - WIDTH // 2, area.bottom() - HEIGHT)
        self.clock.start()
        self._tick()
        self.show()
        self.timer.start()

    def _tick(self):
        self.now = self.clock.elapsed()
        for number, (avatar, (x, floor), gait, delay) in enumerate(self.pets):
            t = max(0, self.now - delay) / gaits.duration(gait)
            progress, height, pose = gaits.move(gait, t)
            start = -avatar.width() if x < WIDTH // 2 else WIDTH
            left = start + (x - avatar.width() // 2 - start) * progress
            avatar.move(round(left), round(floor - avatar.height() - height * 0.5))
            avatar.setVisible(self.now >= delay)
            avatar.pose = pose if t < 1 else None
            awake = self.now < max(BEDTIME + number * 5000, self.awake_until.get(avatar, 0))
            if t < 1:
                avatar.mood = "normal"
            elif not awake:
                avatar.mood = "asleep"
            else:                               # once seated, they take turns being happy
                avatar.mood = "happy" if (self.now // 2000 + number) % 4 == 0 else "normal"
            avatar.update()
        if self.fire:
            self.fire.frame = self.now // 130
            self.fire.update()
        self.update()

    def mousePressEvent(self, event):
        clicked = self.childAt(event.position().toPoint())
        if any(clicked is avatar for avatar, *_ in self.pets):
            self.awake_until[clicked] = self.now + 8000
            clicked.play(antics.petted())

    def close_party(self):
        self.timer.stop()
        for avatar, *_ in self.pets:
            avatar.timer.stop()
        self.hide()
        self.closed.emit()

    # ---- the scenery -------------------------------------------------------------------

    def paintEvent(self, _):
        p = QPainter(self)
        pixel_box(p, QRect(0, 0, WIDTH, HEIGHT), SKY[0], INK)
        band = HORIZON // len(SKY)
        for i, color in enumerate(SKY[1:], 1):
            p.fillRect(6, i * band, WIDTH - 12, band, QColor(color))
        self._paint_sky(p)
        for middle, height in TREES:
            for row in range(height // 8):
                wide = 6 + 5 * row - 8 * (row % 3 == 0 and row > 0)
                p.fillRect(middle - wide // 2 * 2, HORIZON - height + 8 * row, wide * 2, 8,
                           QColor("#1d2c3a"))
        ground, tuft = ("#6f7fa8", "#9aabce") if self.snowing else ("#3f5c45", "#567a52")
        p.fillRect(6, HORIZON, WIDTH - 12, HEIGHT - HORIZON - 6, QColor(ground))
        for i in range(60):
            x, y = 14 + (i * 149) % (WIDTH - 34), HORIZON + 12 + (i * 89) % (HEIGHT - HORIZON - 30)
            p.fillRect(x, y, 3, 6, QColor(tuft))
            p.fillRect(x + 6, y + 3, 3, 3, QColor(tuft))
        flicker = self.now // 400 % 2
        draw_art(p, props.glow(2 * flicker), WIDTH // 2 - 138, 468 - 51, 3)
        self._paint_fireflies(p)
        if self.snowing:
            self._paint_snow(p)

    def _paint_sky(self, p):
        twinkle = self.now // 400
        for i, (x, y) in enumerate(STARS):
            if (i + twinkle) % 5:
                p.fillRect(x, y, 3, 3, QColor("#fff1d6"))
            else:                               # a twinkle: a little plus
                p.fillRect(x - 3, y, 9, 3, QColor("#fff1d6"))
                p.fillRect(x, y - 3, 3, 9, QColor("#fff1d6"))
        draw_art(p, props.moon(), WIDTH - 140, 142, 3)
        passed = self.now % 7000 - 3000         # a shooting star every few seconds
        if 0 <= passed < 700:
            x = 120 + (self.now // 7000 * 233) % 520 + passed * 0.35
            y = 140 + passed * 0.12
            for tail in range(7):
                p.fillRect(round(x - tail * 9), round(y - tail * 3), 6 - tail // 2, 3,
                           QColor(255, 241, 214, 255 - tail * 36))

    def _paint_fireflies(self, p):
        for i, (x, y) in enumerate(FIREFLIES[:5 + 3 * self.streak]):
            x += round(24 * sin(self.now / 900 + i))
            y += round(14 * sin(self.now / 640 + 2 * i))
            shine = 0.5 + 0.5 * sin(self.now / 300 + 3 * i)
            p.fillRect(x - 3, y - 3, 9, 9, QColor(214, 255, 120, int(60 * shine)))
            p.fillRect(x, y, 3, 3, QColor(240, 255, 170, int(90 + 165 * shine)))

    def _paint_snow(self, p):
        for i in range(70):
            size = 3 if i % 4 else 6
            fall = 0.02 + (i % 5) * 0.006
            x = 10 + (i * 131) % (WIDTH - 30) + round(8 * sin(self.now / 800 + i))
            y = 130 + int(i * 97 + self.now * fall) % (HEIGHT - 142)
            p.fillRect(x, y, size, size, QColor(255, 255, 255, 210))
