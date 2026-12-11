"""Retro game look: pixel font, colors, and widgets with stepped corners."""
from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPainter
from PySide6.QtWidgets import QPushButton, QWidget

FONT_FILE = Path(__file__).parent / "fonts" / "VT323-Regular.ttf"
PX = 3                       # size of one "UI pixel"
INK = "#2b1b2e"
PAPER = "#fff1d6"
NIGHT = "#4a3563"
WATER = "#8ed8f0"
LEAF = "#a9de7c"
CORAL = "#e0664f"
# a see-through window floating above the others (without the shadow macOS would add)
OVERLAY = (Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
           | Qt.NoDropShadowWindowHint)

PANEL_STYLE = f"""
QLabel, QCheckBox {{ color: {INK}; background: transparent; }}
QLineEdit, QSpinBox {{
    background: #fffaf0; color: {INK}; border: {PX}px solid {INK}; border-radius: 0;
    padding: 3px 6px; selection-background-color: {WATER}; selection-color: {INK};
}}
QLineEdit:focus, QSpinBox:focus {{ border-color: {CORAL}; }}
QCheckBox {{ spacing: 8px; }}
QCheckBox::indicator {{ width: 14px; height: 14px; border: {PX}px solid {INK}; background: #fffaf0; }}
QCheckBox::indicator:checked {{ background: {LEAF}; }}
"""


def load_font(app):
    families = QFontDatabase.applicationFontFamilies(
        QFontDatabase.addApplicationFont(str(FONT_FILE)))
    font = QFont(families[0] if families else "monospace")
    font.setPixelSize(20)
    font.setStyleStrategy(QFont.NoAntialias)
    app.setFont(font)


def pixel_box(p, rect, fill, border=INK):
    """A box with a thick border and stepped corners."""
    for r, color in ((rect, border), (rect.adjusted(PX, PX, -PX, -PX), fill)):
        color = QColor(color)
        p.fillRect(r.adjusted(2 * PX, 0, -2 * PX, 0), color)
        p.fillRect(r.adjusted(PX, PX, -PX, -PX), color)
        p.fillRect(r.adjusted(0, 2 * PX, 0, -2 * PX), color)


class PixelPanel(QWidget):
    """Paper-colored box. With `tail=True` it becomes a speech bubble."""

    def __init__(self, tail=False):
        super().__init__()
        self.tail = 4 * PX if tail else 0

    def paintEvent(self, _):
        p = QPainter(self)
        box = self.rect().adjusted(0, 0, 0, -self.tail)
        pixel_box(p, box, PAPER)
        if not self.tail:
            return
        middle = box.center().x()
        top = box.bottom() + 1 - PX              # start on the border to open it
        for step in range(4):
            half = (4 - step) * PX
            p.fillRect(middle - half - PX, top + step * PX, 2 * half + 2 * PX, PX, QColor(INK))
            p.fillRect(middle - half, top + step * PX, 2 * half, PX, QColor(PAPER))
        p.fillRect(middle - PX, top + 4 * PX, 2 * PX, PX, QColor(INK))


class PixelButton(QPushButton):
    """Chunky button that sinks when pressed. May show a picture above its text."""

    def __init__(self, text="", fill=PAPER, checked_fill=WATER, checkable=False):
        super().__init__(text)
        self.fill, self.checked_fill = fill, checked_fill
        self.picture = None
        self.setCheckable(checkable)
        self.setAutoDefault(False)               # Enter in a text field must not press it
        self.setFocusPolicy(Qt.TabFocus)
        self.setCursor(Qt.PointingHandCursor)

    def sizeHint(self):
        metrics = self.fontMetrics()
        width = metrics.horizontalAdvance(self.text()) + 7 * PX
        height = metrics.height() + 5 * PX
        if self.picture:
            width = max(width, self.picture.width() + 4 * PX)
            height += self.picture.height()
        return QSize(width, height)

    def minimumSizeHint(self):
        return self.sizeHint()

    def paintEvent(self, _):
        p = QPainter(self)
        sunk = self.isDown() or self.isChecked()
        face = self.rect().adjusted(0, PX if sunk else 0, 0, 0 if sunk else -PX)
        if not sunk:
            pixel_box(p, self.rect().adjusted(0, PX, 0, 0), INK)     # drop shadow
        fill = QColor(self.checked_fill if self.isChecked() else self.fill)
        if self.underMouse():
            fill = fill.darker(108)
        keyboard = self.hasFocus() and self.window().testAttribute(Qt.WA_KeyboardFocusChange)
        pixel_box(p, face, fill, CORAL if keyboard else INK)

        text_area = face
        if self.picture:
            p.drawPixmap(face.center().x() - self.picture.width() // 2 + 1,
                         face.top() + 2 * PX, self.picture)
            text_area = face.adjusted(0, self.picture.height(), 0, 0)
        p.setPen(QColor(INK))
        p.drawText(text_area, Qt.AlignCenter, self.text())


class Swatch(PixelButton):
    """Color choice; the selected one gets a white dot."""

    def __init__(self, color):
        super().__init__("", fill=color, checked_fill=color, checkable=True)
        self.setFixedSize(30, 33)
        self.setToolTip(color)

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.isChecked():
            p = QPainter(self)
            middle = self.rect().center()
            p.fillRect(middle.x() - 5, middle.y() - 3, 12, 12, QColor(INK))
            p.fillRect(middle.x() - 2, middle.y(), 6, 6, QColor("white"))
