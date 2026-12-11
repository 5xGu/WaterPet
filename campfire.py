"""The reward for reaching the daily goal: everyone together around a campfire."""
from PySide6.QtCore import QElapsedTimer, QRect, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

import gaits
import personality
import sprites
from pet import Avatar
from theme import INK, LEAF, PANEL_STYLE, PixelButton, PixelPanel, pixel_box

WIDTH, HEIGHT = 920, 620
SCALE = 2
# where each animal sits: (middle, floor). The first one is your own pet.
SEATS = [(285, 598), (255, 355), (390, 335), (530, 335), (665, 355),
         (150, 440), (770, 440), (120, 545), (800, 545), (635, 598)]
STARS = [(40, 150), (95, 205), (150, 130), (235, 175), (320, 135), (405, 180),
         (480, 145), (545, 120), (600, 165), (30, 260), (690, 135), (760, 195),
         (835, 140), (885, 240), (460, 215)]
FIRE_PIXEL = 9
FLAME_COLORS = {"r": "#e0503a", "o": "#f59a36", "y": "#ffe36e", "L": "#8a5a3b", "l": "#5c3a28"}
LOGS = ["Ll.........lL", ".LLLl...lLLL.", "...lLLLLLl...", ".LLLl...lLLL.", "Ll.........lL"]
FLAMES = [
    """......r......
       .....rr......
       .....ror.r...
       ..r.rooor....
       ..rrooyorr...
       .rooyyyoor...
       .royyyyyor...
       ..royyyor....""",
    """.......r.....
       ......rr.....
       ...r.roor....
       ...rrooor.r..
       ..rooyoorr...
       ..royyyoor...
       .rooyyyyor...
       ..royyyor....""",
    """.....r.......
       .....rr..r...
       ..r.roor.....
       ..rroooor....
       ...rooyoor...
       .rooyyyyor...
       .royyyyyor...
       ..royyyor....""",
]


class Fire(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.frame = 0
        self.setGeometry(WIDTH // 2 - 13 * FIRE_PIXEL // 2, 365, 13 * FIRE_PIXEL, 13 * FIRE_PIXEL)

    def paintEvent(self, _):
        p = QPainter(self)
        flame = FLAMES[self.frame // 2 % len(FLAMES)].split()
        for y, row in enumerate(flame + LOGS):
            for x, key in enumerate(row):
                if key in FLAME_COLORS:
                    p.fillRect(x * FIRE_PIXEL, y * FIRE_PIXEL, FIRE_PIXEL, FIRE_PIXEL,
                               QColor(FLAME_COLORS[key]))


class Campfire(QWidget):
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setFixedSize(WIDTH, HEIGHT)

        self.pets = []                        # (avatar, seat, gait, delay in ms)
        self.fire = None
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

    def celebrate(self, cfg, sips):
        for avatar, *_ in self.pets:
            avatar.deleteLater()
        if self.fire:
            self.fire.deleteLater()
        own = cfg["animal"] if cfg["animal"] in sprites.SPECIES else sprites.DEFAULT
        names = [own] + [n for n in sprites.SPECIES if n != own]
        self.pets = []
        # back row first, then the fire, then everyone in front of it
        order = sorted(range(len(SEATS)), key=lambda i: SEATS[i][1])
        self.fire = None
        for i in order:
            if self.fire is None and SEATS[i][1] > 480:
                self.fire = Fire(self)
                self.fire.show()
            avatar = Avatar(SCALE, glass=False, parent=self)
            look = cfg if i == 0 else {**cfg, "animal": names[i], "color": "", "accessories": []}
            avatar.configure(look)
            avatar.show()
            gait = personality.PETS[names[i]]["gait"]
            self.pets.append((avatar, SEATS[i], gait, i * 350))     # one after another
        self.label.setText(f"{sips} of {cfg['goal']} sips! "
                           + personality.get(cfg)["campfire"])
        self.bubble.raise_()
        area = QGuiApplication.primaryScreen().availableGeometry()
        self.move(area.center().x() - WIDTH // 2, area.bottom() - HEIGHT)
        self.clock.start()
        self._tick()
        self.show()
        self.timer.start()

    def _tick(self):
        now = self.clock.elapsed()
        frame = now // 100
        for number, (avatar, (x, floor), gait, delay) in enumerate(self.pets):
            t = max(0, now - delay) / gaits.duration(gait)
            progress, height, pose = gaits.move(gait, t)
            start = -avatar.width() if x < WIDTH // 2 else WIDTH
            left = start + (x - avatar.width() // 2 - start) * progress
            avatar.move(round(left), round(floor - avatar.height() - height * 0.5))
            avatar.setVisible(now >= delay)
            avatar.pose = pose if t < 1 else None
            # once seated, they take turns being happy
            avatar.mood = "happy" if t >= 1 and (frame // 20 + number) % 4 == 0 else "normal"
            avatar.frame = frame + number * 7
            avatar.update()
        if self.fire:
            self.fire.frame = frame
            self.fire.update()
        self.update()

    def close_party(self):
        self.timer.stop()
        self.hide()

    def paintEvent(self, _):
        p = QPainter(self)
        pixel_box(p, QRect(0, 0, WIDTH, HEIGHT), "#2e2550", INK)
        twinkle = self.clock.elapsed() // 400 if self.clock.isValid() else 0
        for i, (x, y) in enumerate(STARS):
            size = 3 if (i + twinkle) % 5 else 6
            p.fillRect(x, y, size, size, QColor("#fff1d6"))
        p.fillRect(6, 280, WIDTH - 12, HEIGHT - 286, QColor("#3f5c45"))         # meadow
        glow = 6 * (twinkle % 2)
        p.fillRect(WIDTH // 2 - 110 - glow, 450, 220 + 2 * glow, 40, QColor(255, 170, 70, 60))
