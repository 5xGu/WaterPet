"""The animal on screen: sprite rendering and the pop-up window it walks in with."""
import random
from datetime import datetime
from functools import lru_cache
from html import escape
from math import sin

from PySide6.QtCore import QRect, Qt, QTimer, QVariantAnimation, Signal
from PySide6.QtGui import QColor, QGuiApplication, QIcon, QImage, QPainter, QPixmap, QTransform
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

import antics
import gaits
import personality
import progress
import props
import sprites
from theme import LEAF, OVERLAY, PANEL_STYLE, PixelButton, PixelPanel

QWIDGETSIZE_MAX = 16777215                  # Qt's "no limit"
SCALE = 3                                   # screen pixels per sprite pixel
FRIEND_SCALE = 2
# from the main pet's middle to a friend's: right, and left (further, clear of the glass)
FRIEND_OFFSETS = (104, -140)
IDLE_HOP = [0, 0, 0, 0, 0, 0, 0, 1, 2, 1]   # height of the animal in each frame
HAPPY_HOP = [0, 2, 4, 2]
REST_MARGIN = 120                           # distance from the right screen edge
NAP_AFTER = 90_000                          # ms without an answer before they doze off
GIVE_UP_AFTER = 240_000                     # ms of napping before they tiptoe away


@lru_cache(maxsize=None)
def _rgba(color):
    """"#rrggbb" or "#aarrggbb" as four bytes."""
    value = bytes.fromhex(color[1:])
    return value + b"\xff" if len(value) == 3 else value[1:] + value[:1]


def to_image(rows):
    """Rows of colors as an image, one image pixel per art pixel."""
    width, height = len(rows[0]), len(rows)
    data = bytearray(width * height * 4)
    for y, row in enumerate(rows):
        for x, color in enumerate(row):
            if color:
                i = (y * width + x) * 4
                data[i:i + 4] = _rgba(color)
    return QImage(bytes(data), width, height, width * 4, QImage.Format_RGBA8888).copy()


@lru_cache(maxsize=600)                      # animations repeat the same few poses
def _cached_sprite(animal, color, accessories, pose):
    return to_image(sprites.compose(animal, color, accessories, **dict(pose)))


def sprite_image(animal, color="", accessories=(), **pose):
    """The sprite at its real size."""
    return _cached_sprite(animal, color, tuple(accessories), tuple(sorted(pose.items())))


@lru_cache(maxsize=200)                      # scenery is repainted many times a second
def _cached_art(rows):
    return to_image(rows)


def draw_art(p, rows, x, y, scale):
    """Draw pixel art with its top left corner at (x, y)."""
    p.drawImage(QRect(x, y, len(rows[0]) * scale, len(rows) * scale),
                _cached_art(tuple(map(tuple, rows))))


def tray_icon(cfg, paused=False):
    image = sprite_image(cfg["animal"], cfg["color"], glass=False,
                         eyes="closed" if paused else "open")
    face = QPixmap.fromImage(image.copy(sprites.LEFT, sprites.TOP, 64, 64))
    if paused:                                   # a big pause sign in the corner
        p = QPainter(face)
        p.fillRect(28, 28, 36, 36, QColor("#2b1b2e"))
        for x in (36, 49):
            p.fillRect(x, 35, 8, 22, QColor("#fff1d6"))
        p.end()
    return QIcon(face)


class Avatar(QWidget):
    def __init__(self, scale=SCALE, glass=True, parent=None):
        super().__init__(parent)
        self.scale, self.glass = scale, glass
        self.setFixedSize(sprites.WIDTH * scale, sprites.HEIGHT * scale)
        self.cfg, self.frame = {}, 0
        self.pose = None                    # set while walking, None while standing
        self.mood = "normal"                # or "happy", "sad", "asleep"
        self.queue = []                     # poses of whatever it is doing right now
        self.boredom = random.randint(30, 80)    # ticks until it does something
        self.sink = 0.0                     # how far it has disappeared into the ground
        self.bare = False                   # leaves its glass behind while travelling
        self.timer = QTimer(self, interval=100)
        self.timer.timeout.connect(self._tick)

    def configure(self, cfg):
        self.cfg = cfg
        self.update()

    def play(self, poses):
        self.queue = list(poses)
        self.update()

    def _tick(self):
        self.frame += 1
        if self.queue:
            self.queue.pop(0)
        elif self.pose is None and self.mood == "normal":
            self.boredom -= 1
            if self.boredom <= 0:
                self.queue = antics.idle()
                self.boredom = random.randint(35, 90)
        self.update()

    def _current_pose(self):
        if self.pose is None:
            if self.queue:
                return dict(self.queue[0])
            if self.mood == "asleep":
                return antics.asleep(self.frame)
            happy = self.mood == "happy"
            hops = HAPPY_HOP if happy else IDLE_HOP
            pose = {"lift": hops[self.frame % len(hops)],
                    "wag": self.frame // (1 if happy else 5) % 2,
                    "eyes": "closed" if self.frame % 35 >= 33 else "open"}
        else:
            pose = dict(self.pose)
        if self.mood in ("happy", "sad"):
            pose["eyes"] = self.mood
        if self.mood == "happy":
            pose["hearts"] = self.frame
        return pose

    def paintEvent(self, _):
        if not self.cfg:
            return
        p = QPainter(self)
        p.translate(0, round(self.sink * self.height()))
        pose = self._current_pose()
        rolling = "turn" in pose
        turn = pose.pop("turn", 0)
        image = sprite_image(self.cfg["animal"], self.cfg["color"], self.cfg["accessories"],
                             glass=self.glass and not rolling and not self.bare, **pose)
        if rolling:                              # rotate just the animal, in quarter turns
            side = 76                            # wide enough to include the tail
            body = image.copy(sprites.LEFT + 32 - side // 2, sprites.HEIGHT - side, side, side)
            size = side * self.scale
            p.drawImage(QRect((self.width() - size) // 2, self.height() - size, size, size),
                        body.transformed(QTransform().rotate(-90 * turn)))
        else:
            p.drawImage(self.rect(), image)      # no smoothing, so pixels stay sharp


class PropView(QWidget):
    """Things in front of a pet: a box, a soap bubble, a cloud of smoke."""

    def __init__(self, scale, parent):
        super().__init__(parent)
        self.scale = scale
        self.items = []                          # (picture, x, y) in art pixels
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setFixedSize(sprites.WIDTH * scale, sprites.HEIGHT * scale)

    def paintEvent(self, _):
        p = QPainter(self)
        for picture, x, y in self.items:
            draw_art(p, picture, x * self.scale, y * self.scale, self.scale)


class Butterfly(QWidget):
    """Visits once you are halfway to your goal."""

    def __init__(self, parent):
        super().__init__(parent)
        self.frame = 0
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setFixedSize(45, 36)
        self.timer = QTimer(self, interval=60)
        self.timer.timeout.connect(self._tick)
        self.hide()

    def start(self, area):
        """Flutter around inside `area` (a rectangle of the parent)."""
        self.area = area
        self._tick()
        self.show()
        self.raise_()
        self.timer.start()

    def stop(self):
        self.timer.stop()
        self.hide()

    def _tick(self):
        self.frame += 1
        t = self.frame * 0.06
        x = self.area.center().x() + (self.area.width() - self.width()) / 2 * sin(t * 0.9)
        y = self.area.center().y() + (self.area.height() - self.height()) / 2 * sin(t * 2.3)
        self.move(round(x - self.width() / 2), round(y - self.height() / 2))
        self.update()

    def paintEvent(self, _):
        draw_art(QPainter(self), props.butterfly(self.frame // 3 % 2 == 0), 0, 0, 3)


class DropMeter(QWidget):
    """One drop per sip of the daily goal; the ones you drank are full."""

    def __init__(self):
        super().__init__()
        self.sips, self.goal = 0, 1
        self.setFixedHeight(24)

    def show_progress(self, sips, goal):
        self.sips, self.goal = sips, goal
        self.setToolTip(f"{sips} of {goal} sips today")
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        step = min(20, self.width() // self.goal)
        size = 2 if step >= 16 else 1
        left = (self.width() - step * self.goal) // 2
        for i in range(self.goal):
            draw_art(p, props.drop(i < self.sips), left + i * step + (step - 9 * size) // 2,
                     (self.height() - 12 * size) // 2, size)


class Meadow(QWidget):
    """Grass under the pets. Each sip of the day grows one more flower."""

    def __init__(self):
        super().__init__()
        self.sips, self.goal = 0, 1
        self.setFixedHeight(26)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)     # clicks reach the pets

    def show_progress(self, sips, goal):
        self.sips, self.goal = sips, goal
        self.update()

    def paintEvent(self, _):
        if not self.sips:
            return
        p = QPainter(self)
        p.fillRect(8, self.height() - 5, self.width() - 16, 5, QColor("#5da048"))
        p.fillRect(14, self.height() - 7, self.width() - 28, 2, QColor("#7cc45a"))
        slot = (self.width() - 36) / self.goal
        for i in range(min(self.sips, self.goal)):
            spot = i * 5 % self.goal if self.goal % 5 else i      # scatter them
            color = props.BLOSSOM_COLORS[i % len(props.BLOSSOM_COLORS)]
            draw_art(p, props.blossom(color), 10 + int(spot * slot), 0, 2)


def _mirror(pose):
    """The same pose, facing the other way."""
    flipped = dict(pose)
    for key in ("lean", "step"):
        if key in flipped:
            flipped[key] = -flipped[key]
    if "turn" in flipped:
        flipped["turn"] = -flipped["turn"] % 4
    return flipped


def _pick(options, last):
    """A random entrance or exit, never the same twice in a row."""
    return random.choice([name for name in options if name != last])


def _open_sides():
    main = QGuiApplication.primaryScreen()
    return gaits.open_sides(main.geometry().getRect(),
                            [s.geometry().getRect()
                             for s in QGuiApplication.screens() if s != main])


class PetWindow(QWidget):
    """Comes in, says something, waits for an answer, reacts and leaves.

    While it waits you can pet it (click) or carry it somewhere else (drag). If nobody
    answers it dozes off, and in the end tiptoes away.
    """

    drank = Signal()
    snoozed = Signal()
    ignored = Signal()

    def __init__(self):
        super().__init__(None, OVERLAY)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)    # don't steal typing focus
        self.setAttribute(Qt.WA_MacAlwaysShowToolWindow)  # macOS would hide it otherwise

        self.bubble = PixelPanel(tail=True)
        self.bubble.setStyleSheet(PANEL_STYLE)
        policy = self.bubble.sizePolicy()
        policy.setRetainSizeWhenHidden(True)     # the pet stays put while it is hidden
        self.bubble.setSizePolicy(policy)
        box = QVBoxLayout(self.bubble)
        box.setContentsMargins(15, 14, 15, 26)
        box.setSpacing(10)
        self.label = QLabel(wordWrap=True, alignment=Qt.AlignCenter, textFormat=Qt.RichText)
        self.label.setStyleSheet("font-size: 24px;")
        self.label.setFixedWidth(210)
        box.addWidget(self.label)
        self.meter = DropMeter()
        box.addWidget(self.meter)

        self.buttons = QWidget()
        row = QHBoxLayout(self.buttons)
        row.setContentsMargins(0, 0, 0, 0)
        for text, fill, answer in (("I drank!", LEAF, "happy"), ("Later", None, "later")):
            button = PixelButton(text, fill=fill) if fill else PixelButton(text)
            button.clicked.connect(lambda _=False, a=answer: self._answer(a))
            row.addWidget(button)
        box.addWidget(self.buttons)

        self.bubble.setFixedWidth(240)
        self.stage = QWidget()                   # keeps room free for the pets
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.addWidget(self.bubble, alignment=Qt.AlignHCenter)
        layout.addWidget(self.stage, alignment=Qt.AlignHCenter)
        layout.addSpacing(5)                     # room for the grass
        # The pets are placed by hand, so that they can jump above their spot.
        self.friends, self.fronts = [], {}
        for _ in range(progress.MAX_FRIENDS):
            self.friends.append(self._add_pet(FRIEND_SCALE, glass=False))
        self.avatar = self._add_pet(SCALE)       # created last, so it is in front
        self.spots = {}                          # where each pet stands on the stage
        self.behind = []                         # props painted behind the pets
        self.meadow = Meadow()                   # placed by hand, over the pets' feet
        self.meadow.setParent(self)
        self.butterfly = Butterfly(self)
        self.rainbow = 0                     # how much of it has appeared, 0..12
        self.painting = QTimer(self, interval=70)
        self.painting.timeout.connect(self._grow_rainbow)

        self.walk = QVariantAnimation(self)
        self.walk.setStartValue(0.0)
        self.walk.setEndValue(1.0)
        self.walk.valueChanged.connect(self._walk_step)
        self.walk.finished.connect(self._walk_done)
        self.typing = QTimer(self, interval=30)
        self.typing.timeout.connect(self._type)
        self.goodbye = QTimer(self, singleShot=True)
        self.goodbye.timeout.connect(self._leave)
        self.doze = QTimer(self, singleShot=True, interval=NAP_AFTER)
        self.doze.timeout.connect(self._fall_asleep)
        self.give_up = QTimer(self, singleShot=True, interval=GIVE_UP_AFTER)
        self.give_up.timeout.connect(self._tiptoe_away)
        self.carry = QTimer(self, interval=100)          # kicking legs while carried
        self.carry.timeout.connect(self._dangle)

        # hidden, entering, asking, held, falling, reacting, leaving
        self.state = "hidden"
        self.napping = False
        self.grabbed = None          # (pet, where the mouse went down, where we were)
        self.drop_y = 0
        self.cfg, self.text, self.typed = {}, "", 0
        self.gait, self.rest_x, self.floor = "hop", 0, 0
        self.entrance, self.exit = "", ""
        self.sips = 0
        self.last_reminder = ""
        self.side = 1                # 1 = right side of the screen, -1 = left

    def _add_pet(self, scale, glass=True):
        avatar = Avatar(scale, glass, parent=self)
        self.fronts[avatar] = PropView(scale, self)
        return avatar

    def _pets(self):
        """Your pet and the friends who came along today."""
        return [self.avatar] + [f for f in self.friends if not f.isHidden()]

    def _invite(self, names):
        for i, friend in enumerate(self.friends):
            friend.setVisible(i < len(names))
            if i < len(names):
                friend.configure({**self.cfg, "animal": names[i], "color": "", "accessories": []})
                friend.frame = 13 * (i + 1)          # so they don't blink in unison
        friend_width = self.friends[0].width()
        width = self.avatar.width()
        if names:
            width = max(width, 2 * max(map(abs, FRIEND_OFFSETS)) + friend_width)
        height = self.avatar.height()
        self.stage.setFixedSize(width, height)
        self.spots = {self.avatar: ((width - self.avatar.width()) // 2, 0)}
        for friend, offset in zip(self.friends, FRIEND_OFFSETS):
            self.spots[friend] = (width // 2 + offset - friend_width // 2,
                                  height - friend.height())
        self.setFixedWidth(width + 20)

    def _place_pets(self, jump=0, scenery=()):
        """Put every pet on its spot, `jump` pixels up, together with its props."""
        self.behind = []
        corner = self.stage.pos()
        for a, front in self.fronts.items():
            front.setVisible(not a.isHidden())
            if a not in self.spots:
                continue
            x, y = corner.x() + self.spots[a][0], corner.y() + self.spots[a][1]
            a.move(x, round(y - jump))
            front.move(x, y)
            front.items = []
            for name, amount in scenery if not a.isHidden() else ():
                picture, dx, dy, in_front, follows = props.place(name, amount)
                rise = round(jump) if follows else 0
                if in_front:
                    front.move(x, y - rise)
                    front.items.append((picture, dx, dy))
                else:
                    self.behind.append((picture, x + dx * a.scale, y - rise + dy * a.scale,
                                        a.scale))
            front.update()
        self.update()

    def appear(self, cfg, snoozes=0, sips=0):
        if self.isVisible():
            return
        self.cfg = cfg
        self.gait = personality.get(cfg)["gait"]
        self.avatar.configure(cfg)
        self.sips = sips
        self._invite(progress.friends(cfg, sips))
        for a in self._pets():
            a.mood = "sad" if snoozes else "normal"
            a.queue = []
        self.meter.show_progress(sips, cfg["goal"])
        self.meadow.show_progress(sips, cfg["goal"])
        self.buttons.show()
        text = personality.line(cfg, "insist" if snoozes else "remind",
                                self.last_reminder, datetime.now().hour)
        self.last_reminder = text
        self._write(text)
        self.bubble.hide()                       # it speaks once it has arrived
        area = QGuiApplication.primaryScreen().availableGeometry()
        self.floor = area.bottom()
        self.side = random.choice(_open_sides())
        if self.side > 0:
            self.rest_x = area.right() - self.width() - REST_MARGIN
        else:
            self.rest_x = area.left() + REST_MARGIN
        self.state = "entering"
        self.entrance = _pick(gaits.ENTRANCES, self.entrance)
        self._animate(gaits.enter_duration(self.entrance, self.gait))
        self.show()
        for a in self._pets():
            a.timer.start()

    def _write(self, text):
        """Prepare a new line of speech and resize the window to fit it."""
        self.text, self.typed = text, 0
        self._show_typed()
        # Qt underestimates wrapped text, so give the label exactly the height it needs
        self.label.ensurePolished()
        self.label.setMinimumHeight(0)
        self.label.setMaximumHeight(QWIDGETSIZE_MAX)
        self.label.setFixedHeight(self.label.heightForWidth(self.label.width()))
        for layout in (self.bubble.layout(), self.layout()):
            layout.invalidate()
            layout.activate()
        self.setFixedHeight(self.layout().sizeHint().height())
        self.layout().setGeometry(self.rect())     # lay out now, not later
        self._place_pets()
        grass_bottom = self.stage.geometry().bottom() + 6
        self.meadow.setGeometry(10, grass_bottom - self.meadow.height(),
                                self.width() - 20, self.meadow.height())
        self.meadow.raise_()
        if self.state != "hidden":
            self.move(self.x(), self.floor - self.height())

    def _show_typed(self):
        # the rest of the line is there but invisible, so words don't jump while typing
        done, rest = escape(self.text[:self.typed]), escape(self.text[self.typed:])
        self.label.setText(f'{done}<span style="color: transparent">{rest}</span>')

    def _type(self):
        self.typed += 1
        self._show_typed()
        if self.typed >= len(self.text):
            self.typing.stop()

    def _animate(self, duration):
        self.walk.stop()
        self.meadow.hide()                       # the grass doesn't travel with them
        self.walk.setDuration(duration)
        self._walk_step(0.0)
        self.walk.start()

    def _walk_step(self, t):
        if self.state == "falling":
            self._fall_step(t)
            return
        if self.state == "leaving":
            frame = gaits.leave(self.exit, self.gait, t)
        else:
            frame = gaits.enter(self.entrance, self.gait, t)
        area = QGuiApplication.primaryScreen().availableGeometry()
        ground = self.floor - self.height()          # window position when standing
        off_right, off_left = area.right() + 1, area.left() - self.width()
        near, far = (off_right, off_left) if self.side > 0 else (off_left, off_right)
        if frame.edge is not None:
            x = near - self.side * frame.edge * self.width()
        elif frame.across:
            x = self.rest_x + frame.across * (far - self.rest_x)
        else:
            x = self.rest_x + frame.away * (near - self.rest_x)
        pose = frame.pose if self.side > 0 else _mirror(frame.pose)
        y = ground - frame.sky * (ground - area.top()) - frame.height
        self.move(round(x), round(y))
        # fade in and out high in the sky, instead of just popping up there
        self.setWindowOpacity(1 - min(1.0, max(0.0, (frame.sky - 0.7) / 0.3)))
        for a in self._pets():
            a.pose = dict(pose)
            a.sink = frame.sink
            a.bare = bool(frame.props)
            a.update()
        self._place_pets(frame.jump, frame.props)

    # ---- rewards ----------------------------------------------------------------------

    def _show_rewards(self):
        """Half the goal brings a butterfly, the whole goal a rainbow."""
        if self.sips * 2 >= self.cfg["goal"]:
            stage = self.stage.geometry()
            self.butterfly.start(stage.adjusted(0, -10, 0, -stage.height() // 2))
        if self.sips >= self.cfg["goal"] and not self.painting.isActive() and self.rainbow < 12:
            self.painting.start()

    def _hide_rewards(self):
        self.butterfly.stop()
        self.painting.stop()
        self.rainbow = 0
        self.update()

    def _grow_rainbow(self):
        self.rainbow += 1
        if self.rainbow >= 12:
            self.painting.stop()
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        if self.rainbow:
            stage = self.stage.geometry()
            arch = props.rainbow(stage.width() // 3, stage.height() // 3, self.rainbow)
            draw_art(p, arch, stage.x(), stage.y() + stage.height() % 3, 3)
        for picture, x, y, scale in self.behind:
            draw_art(p, picture, x, y, scale)

    def _stand_still(self):
        for a in [self.avatar, *self.friends]:
            a.pose, a.sink, a.bare = None, 0.0, False
        self.setWindowOpacity(1)
        self._place_pets()

    def _walk_done(self):
        if self.state == "entering":
            self._arrive()
        elif self.state == "falling":
            self._arrive()
            self._say("landed")
        elif self.state == "leaving":
            self.dismiss()

    def _arrive(self):
        """Settle down and wait for an answer."""
        self._stand_still()
        self.meadow.show()
        self.state = "asking"
        self.bubble.show()
        self.typing.start()
        self.doze.start()
        self._show_rewards()

    def _say(self, kind, cfg=None):
        self._write(personality.line(cfg or self.cfg, kind))
        self.typing.start()

    # ---- being ignored ----------------------------------------------------------------

    def _fall_asleep(self):
        if self.state != "asking":
            return
        self.napping = True
        for a in self._pets():
            a.mood, a.queue = "asleep", []
        self._say("sleepy")
        self.give_up.start()

    def _wake(self):
        self.napping = False
        self.give_up.stop()
        self.doze.start()
        for a in self._pets():
            a.mood = "normal"
            a.play(antics.startled())
        self._say("woke")

    def _tiptoe_away(self):
        if self.state != "asking":
            return
        self.ignored.emit()
        self.gait = "sneak"
        self._leave("walk")

    # ---- being petted and carried ------------------------------------------------------

    def stroke(self, avatar):
        """A click on one of the pets."""
        if self.state == "asking" and self.napping:
            self._wake()
        elif self.state in ("asking", "reacting"):
            avatar.play(antics.petted())
            if self.state == "asking":
                self._say("petted", {**self.cfg, "animal": avatar.cfg["animal"], "message": ""})
                self.doze.start()

    def pick_up(self):
        self.state = "held"
        self.napping = False
        for timer in (self.doze, self.give_up, self.typing):
            timer.stop()
        for a in self._pets():
            a.mood, a.queue, a.bare = "normal", [], True
        self.bubble.hide()
        self.meadow.hide()
        self._hide_rewards()
        self.carry.start()
        self._dangle()

    def _dangle(self):
        for a in self._pets():
            a.pose = antics.dangling(a.frame)
            a.update()

    def let_go(self):
        """Fall back to the floor, wherever that is now."""
        self.carry.stop()
        self.state = "falling"
        self.drop_y, self.rest_x = self.y(), self.x()
        area = QGuiApplication.primaryScreen().availableGeometry()
        nearest = 1 if self.geometry().center().x() > area.center().x() else -1
        sides = _open_sides()
        self.side = nearest if nearest in sides else sides[0]
        self._animate(800)

    def _fall_step(self, t):
        ground = self.floor - self.height()
        fall = min(1.0, t / 0.6)
        self.move(self.x(), round(self.drop_y + (ground - self.drop_y) * fall ** 2))
        if fall < 1:
            pose = {"eyes": "wow"}
        else:
            pose = {"squash": 3 if t < 0.8 else 1, "eyes": "closed"}
        for a in self._pets():
            a.pose = pose
            a.update()

    def mousePressEvent(self, event):
        pet = self.childAt(event.position().toPoint())
        if event.button() == Qt.LeftButton and pet in self.fronts:
            self.grabbed = (pet, event.globalPosition().toPoint(), self.pos())

    def mouseMoveEvent(self, event):
        if not self.grabbed:
            return
        _, start, origin = self.grabbed
        moved = event.globalPosition().toPoint() - start
        if self.state == "asking" and moved.manhattanLength() > 8:
            self.pick_up()
        if self.state == "held":
            area = QGuiApplication.primaryScreen().availableGeometry()
            x = max(area.left(), min(origin.x() + moved.x(), area.right() - self.width()))
            y = max(area.top(), min(origin.y() + moved.y(), self.floor - self.height()))
            self.move(x, y)

    def mouseReleaseEvent(self, event):
        if not self.grabbed:
            return
        pet, self.grabbed = self.grabbed[0], None
        if self.state == "held":
            self.let_go()
        else:
            self.stroke(pet)

    def dismiss(self):
        """Disappear at once."""
        self.walk.stop()
        for timer in (self.typing, self.goodbye, self.doze, self.give_up, self.carry):
            timer.stop()
        self.state = "hidden"
        self.napping, self.grabbed = False, None
        self._hide_rewards()
        for a in [self.avatar, *self.friends]:
            a.timer.stop()
        self._stand_still()
        self.hide()

    def _answer(self, answer):
        if self.state != "asking":
            return
        self.state = "reacting"
        self.napping = False
        self.doze.stop()
        self.give_up.stop()
        happy = answer == "happy"
        (self.drank if happy else self.snoozed).emit()
        for i, a in enumerate(self._pets()):
            a.mood = "happy" if happy else "sad"
            a.play([{}] * (3 * i) + antics.drink() if happy else [])    # cheers!
            a.bare = happy                          # no full glass left over afterwards
        self.buttons.hide()
        text = personality.line(self.cfg, answer)
        if happy:
            text += self._count_sip()
        self._write(text)
        if happy:
            self._show_rewards()
        self.typing.start()
        self.goodbye.start(4200 if happy else 2500)

    def _count_sip(self):
        """Show the new sip and return news about what it unlocked."""
        goal = self.cfg["goal"]
        before, self.sips = self.sips, self.sips + 1
        self.meter.show_progress(self.sips, goal)
        self.meadow.show_progress(self.sips, goal)
        if before < goal <= self.sips:
            return " Goal reached! Campfire tonight!"
        if progress.friend_count(self.sips, goal) > progress.friend_count(before, goal):
            return " A friend is joining next time!"
        return ""

    def _leave(self, how=None):
        self.typing.stop()
        self.doze.stop()
        self.give_up.stop()
        self.napping = False
        self.state = "leaving"
        self.bubble.hide()
        self._hide_rewards()
        self.rest_x = self.x()
        for a in self._pets():
            a.queue = []
            if a.mood == "asleep":
                a.mood = "normal"
        exits = list(gaits.EXITS)
        if -self.side not in _open_sides():
            exits.remove("cross")            # don't skip over onto the next monitor
        self.exit = how or _pick(exits, self.exit)
        self._animate(gaits.leave_duration(self.exit, self.gait))
