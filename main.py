"""Tray app: run with `python main.py`."""
import os
import sys
from datetime import datetime, timedelta

# Wayland does not let apps place their own windows, so use XWayland on Linux.
if sys.platform.startswith("linux") and os.environ.get("DISPLAY"):
    os.environ.setdefault("QT_QPA_PLATFORM", "xcb")

from PySide6.QtCore import QLockFile, Qt, QTimer
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtWidgets import (QApplication, QCheckBox, QColorDialog, QDialog,
                               QFormLayout, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                               QMenu, QMessageBox, QSpinBox, QSystemTrayIcon, QVBoxLayout)

import personality
import progress
import schedule
import sprites
import theme
from campfire import Campfire
from pet import Avatar, PetWindow, sprite_image, tray_icon
from theme import PixelButton, PixelPanel, Swatch

SWATCHES = ["#c07f46", "#f2a057", "#d9d2e3", "#8b8598",
            "#f7a8bd", "#7cc45a", "#6ea8e8", "#a583d6"]


def _panel(title):
    panel = PixelPanel()
    panel.setStyleSheet(theme.PANEL_STYLE)
    layout = QVBoxLayout(panel)
    layout.setContentsMargins(18, 14, 18, 18)
    layout.setSpacing(10)
    heading = QLabel(title, alignment=Qt.AlignCenter)
    heading.setStyleSheet("font-size: 32px;")
    layout.addWidget(heading)
    return panel, layout


def _stepper(value, maximum, suffix=" min", step=5):
    """A number field between a minus and a plus button."""
    box = QSpinBox(minimum=1, maximum=maximum, value=value, suffix=suffix)
    box.setButtonSymbols(QSpinBox.NoButtons)
    box.setAlignment(Qt.AlignCenter)
    box.setSingleStep(step)
    minus, plus = PixelButton("-"), PixelButton("+")
    minus.clicked.connect(box.stepDown)
    plus.clicked.connect(box.stepUp)
    row = QHBoxLayout()
    for widget in (minus, box, plus):
        row.addWidget(widget)
    return box, row


def _days(count):
    return "1 day" if count == 1 else f"{count} days"


class Settings(QDialog):
    def __init__(self, cfg, streak=0):
        super().__init__()
        self.streak = streak
        self.setWindowTitle("Sip Pet settings")
        self.setObjectName("settings")
        self.setStyleSheet(f"QDialog#settings {{ background: {theme.NIGHT}; }}")
        self.cfg = dict(cfg)
        if self.cfg["animal"] not in sprites.SPECIES:
            self.cfg["animal"] = sprites.DEFAULT

        columns = QHBoxLayout(self)
        columns.setContentsMargins(14, 14, 14, 14)
        columns.setSpacing(14)
        columns.addWidget(self._pet_panel())
        columns.addWidget(self._reminder_panel())
        self.refresh()

    def _pet_panel(self):
        panel, layout = _panel("YOUR PET")
        self.preview = Avatar(2)
        self.preview.timer.start()
        layout.addWidget(self.preview, alignment=Qt.AlignHCenter)
        self.about = QLabel(alignment=Qt.AlignCenter)
        layout.addWidget(self.about)

        grid = QGridLayout()
        grid.setSpacing(6)
        self.animals = {}
        for i, name in enumerate(sprites.SPECIES):
            tile = PixelButton(name, checkable=True)
            thumbnail = sprite_image(name, glass=False)
            tile.picture = QPixmap.fromImage(
                thumbnail.copy(sprites.LEFT - 4, sprites.TOP - 12, 72, 76))
            tile.clicked.connect(lambda _=False, n=name: self.pick_animal(n))
            self.animals[name] = tile
            grid.addWidget(tile, i // 5, i % 5)
        layout.addLayout(grid)

        colors = QHBoxLayout()
        colors.setSpacing(4)
        self.natural = PixelButton("natural", checkable=True)
        self.natural.clicked.connect(lambda: self.set_color(""))
        colors.addWidget(self.natural)
        self.swatches = {}
        for color in SWATCHES:
            self.swatches[color] = Swatch(color)
            self.swatches[color].clicked.connect(lambda _=False, c=color: self.set_color(c))
            colors.addWidget(self.swatches[color])
        more = PixelButton("...")
        more.setToolTip("Any other color")
        more.clicked.connect(self.pick_color)
        colors.addWidget(more)
        layout.addLayout(colors)

        accessories = QGridLayout()
        accessories.setSpacing(6)
        self.boxes = {}
        for i, name in enumerate(sprites.ACCESSORIES):
            self.boxes[name] = PixelButton(name, checkable=True)
            self.boxes[name].setChecked(name in self.cfg["accessories"])
            self.boxes[name].toggled.connect(self.refresh)
            accessories.addWidget(self.boxes[name], i // 4, i % 4)
        layout.addLayout(accessories)
        return panel

    def _reminder_panel(self):
        panel, layout = _panel("REMINDERS")
        cfg = self.cfg
        self.use_interval = QCheckBox("Remind in intervals", checked=cfg["use_interval"])
        self.interval, interval_row = _stepper(cfg["interval_min"], 480)
        self.start = QLineEdit(cfg["active_from"])
        self.end = QLineEdit(cfg["active_to"])
        self.times = QLineEdit(", ".join(cfg["times"]), placeholderText="e.g. 10:00, 15:30")
        self.snooze, snooze_row = _stepper(cfg["snooze_min"], 120)
        self.goal, goal_row = _stepper(cfg["goal"], 20, " sips", 1)
        self.message = QLineEdit(cfg["message"], placeholderText="(pet decides)")
        self.message.setMinimumWidth(240)
        self.message.setCursorPosition(0)      # show the start of long messages

        form = QFormLayout()
        form.setVerticalSpacing(12)
        form.addRow(self.use_interval)
        form.addRow("Every", interval_row)
        form.addRow("From", self.start)
        form.addRow("Until", self.end)
        form.addRow("Fixed times", self.times)
        form.addRow("'Later' waits", snooze_row)
        form.addRow("Own line", self.message)
        form.addRow("Daily goal", goal_row)
        layout.addLayout(form)
        hint = QLabel("Reach your goal for a campfire at the 'Until' time!",
                      wordWrap=True, alignment=Qt.AlignCenter)
        layout.addWidget(hint)
        if self.streak:
            layout.addWidget(QLabel(f"Current streak: {_days(self.streak)}!",
                                    alignment=Qt.AlignCenter))
        layout.addStretch()

        cancel, save = PixelButton("Cancel"), PixelButton("Save", fill=theme.LEAF)
        save.setDefault(True)
        cancel.clicked.connect(self.reject)
        save.clicked.connect(self.accept)
        buttons = QHBoxLayout()
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)
        return panel

    def refresh(self, *_):
        self.cfg["accessories"] = [n for n, b in self.boxes.items() if b.isChecked()]
        for name, tile in self.animals.items():
            tile.setChecked(name == self.cfg["animal"])
        self.natural.setChecked(not self.cfg["color"])
        for color, swatch in self.swatches.items():
            swatch.setChecked(color == self.cfg["color"])
        self.preview.configure(self.cfg)
        self.about.setText(personality.get(self.cfg)["about"])

    def pick_animal(self, name):
        if name != self.cfg["animal"]:
            self.cfg["color"] = ""            # a new animal starts in its natural color
        self.cfg["animal"] = name
        self.refresh()

    def set_color(self, color):
        self.cfg["color"] = color
        self.refresh()

    def pick_color(self):
        current = self.cfg["color"] or sprites.SPECIES[self.cfg["animal"]]["color"]
        color = QColorDialog.getColor(QColor(current), self)
        if color.isValid():
            self.set_color(color.name())

    def accept(self):
        try:
            times = [t.strip() for t in self.times.text().split(",") if t.strip()]
            for t in times + [self.start.text(), self.end.text()]:
                schedule.parse_time(t)
        except ValueError:
            QMessageBox.warning(self, "Sip Pet", "Please write times as HH:MM, e.g. 14:30.")
            return
        self.cfg.update(
            use_interval=self.use_interval.isChecked(), interval_min=self.interval.value(),
            active_from=self.start.text().strip(), active_to=self.end.text().strip(),
            times=times, snooze_min=self.snooze.value(), message=self.message.text().strip(),
            goal=self.goal.value())
        super().accept()


class App:
    def __init__(self):
        self.cfg = schedule.load_config()
        self.pet = PetWindow()
        self.campfire = Campfire()
        self.progress = progress.load(progress.day_of(datetime.now()))
        self.snoozes = 0                     # times in a row you said "Later"
        self.pet.drank.connect(self.drank)
        self.pet.snoozed.connect(self.snooze)
        self.pet.ignored.connect(self.postpone)

        self.menu = QMenu()
        self.presenting = False
        self.quiet_until = None
        self.dialog = None                    # the settings window, while it is open
        self.show_action = self.menu.addAction("Show pet now", self.show_pet)
        self.quiet_action = self.menu.addAction("Quiet for 1 hour")
        self.quiet_action.setCheckable(True)
        self.quiet_action.toggled.connect(self.set_quiet)
        self.present_action = self.menu.addAction("Presentation mode (pause pets)")
        self.present_action.setCheckable(True)
        self.present_action.toggled.connect(self.set_presenting)
        self.menu.addSeparator()
        self.menu.addAction("Settings...", self.settings)
        self.menu.addAction("Quit", QApplication.quit)
        self.tray = QSystemTrayIcon(tray_icon(self.cfg))
        self.tray.setContextMenu(self.menu)
        self.tray.show()

        self.restart()
        self.timer = QTimer(interval=5000)   # comparing clock times survives sleep/resume
        self.timer.timeout.connect(self.check)
        self.timer.start()

    def restart(self):
        self.due = schedule.next_reminder(datetime.now(), self.cfg)
        self.update_tooltip()

    def set_presenting(self, on):
        """While presenting, nothing may appear on screen."""
        self.presenting = on
        self.show_action.setEnabled(not on)
        self.update_icon()
        if on:
            self.pet.dismiss()
            if self.campfire.isVisible():             # show it again afterwards
                self.campfire.close_party()
                self.progress["celebrated"] = False
                progress.save(self.progress)
            self.update_tooltip()
        else:
            self.restart()                            # no pile-up of missed reminders

    def set_quiet(self, on):
        """No visits for an hour, for a call or a stretch of deep work."""
        now = datetime.now()
        if on:
            self.quiet_until = self.due = now + timedelta(hours=1)
            self.pet.dismiss()
        else:
            if self.quiet_until and now < self.quiet_until:       # switched off early
                self.due = schedule.next_reminder(now, self.cfg)
            self.quiet_until = None
        self.update_icon()
        self.update_tooltip()

    def update_icon(self):
        """The pet closes its eyes while it is keeping out of the way."""
        self.tray.setIcon(tray_icon(self.cfg, self.presenting or bool(self.quiet_until)))

    def update_tooltip(self):
        if self.presenting:
            self.tray.setToolTip("Presentation mode: the pets are hiding")
            return
        if self.quiet_until:
            self.tray.setToolTip(f"Shhh... quiet until {self.quiet_until:%H:%M}")
            return
        next_sip = f"Next sip: {self.due:%H:%M}" if self.due else "No reminders set"
        text = f"{self.today()['sips']} of {self.cfg['goal']} sips today. {next_sip}"
        if self.streak() > 1:
            text += f"\n{_days(self.streak())} in a row!"
        self.tray.setToolTip(text)

    def streak(self):
        return progress.streak(self.today(), progress.day_of(datetime.now()))

    def today(self):
        """Today's progress, starting over early each morning."""
        day = progress.day_of(datetime.now())
        if self.progress["day"] != day.isoformat():
            self.progress = progress.fresh(day, self.progress)
        return self.progress

    def drank(self):
        self.snoozes = 0
        state = self.today()
        state["sips"] += 1
        if state["sips"] >= self.cfg["goal"]:
            progress.record_goal(state, progress.day_of(datetime.now()))
        progress.save(state)
        self.restart()

    def snooze(self):
        self.snoozes += 1
        self.postpone()

    def postpone(self):
        """Come back a little later."""
        self.due = datetime.now() + timedelta(minutes=self.cfg["snooze_min"])
        self.update_tooltip()

    def check(self):
        now = datetime.now()
        if self.quiet_until and now >= self.quiet_until:
            self.quiet_action.setChecked(False)          # the hour is over
        if (self.presenting or self.quiet_until or self.pet.isVisible()
                or self.campfire.isVisible()):
            return
        if progress.campfire_due(self.today(), self.cfg, now):
            self.progress["celebrated"] = True
            progress.save(self.progress)
            self.campfire.celebrate(self.cfg, self.progress["sips"], self.streak())
        elif self.due and now >= self.due:
            self.show_pet()

    def show_pet(self):
        if self.presenting:
            return
        self.pet.appear(self.cfg, self.snoozes, self.today()["sips"])

    def settings(self):
        if self.dialog:                          # already open: bring it to the front
            self.dialog.raise_()
            self.dialog.activateWindow()
            return
        self.dialog = Settings(self.cfg, self.streak())
        accepted = self.dialog.exec()
        dialog, self.dialog = self.dialog, None
        if accepted:
            self.cfg = dialog.cfg
            schedule.save_config(self.cfg)
            self.update_icon()
            self.restart()


def single_instance():
    """A lock that only one running Sip Pet can hold, or None if another one has it."""
    schedule.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    lock = QLockFile(str(schedule.CONFIG_DIR / "lock"))
    lock.setStaleLockTime(0)                 # only stale once its owner is gone
    return lock if lock.tryLock(100) else None


def preview_campfire(qt):
    """A sneak peek, without earning it. Quits when you say good night."""
    cfg = schedule.load_config()
    fire = Campfire()
    fire.closed.connect(qt.quit)
    fire.celebrate(cfg, cfg["goal"], 5)
    return qt.exec()


if __name__ == "__main__":
    qt = QApplication(sys.argv)
    qt.setQuitOnLastWindowClosed(False)
    theme.load_font(qt)
    if "--campfire" in sys.argv:
        sys.exit(preview_campfire(qt))
    lock = single_instance()
    if lock is None:
        QMessageBox.information(None, "Sip Pet",
                                "Sip Pet is already running. Look for it in your system tray.")
        sys.exit(0)
    app = App()
    if not schedule.CONFIG_FILE.exists() or not QSystemTrayIcon.isSystemTrayAvailable():
        app.settings()
        app.show_pet()
    sys.exit(qt.exec())
