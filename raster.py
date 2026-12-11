"""Turns simple shapes into pixel art with outlines and soft shading. No GUI code.

A shape knows which points are inside it. `paint` samples it once per pixel and returns
{(x, y): "#rrggbb"}, with a darker outline of the same hue and a shadow along the lower
right edge. `text` does the same for small hand-drawn details.
"""
from math import cos, floor, hypot, radians, sin


class Shape:
    def __init__(self, inside, box):
        self.inside, self.box = inside, box          # box = (left, top, right, bottom)

    def pixels(self):
        left, top, right, bottom = self.box
        return {(x, y)
                for y in range(floor(top) - 1, floor(bottom) + 2)
                for x in range(floor(left) - 1, floor(right) + 2)
                if self.inside(x + 0.5, y + 0.5)}

    def __or__(self, other):
        a, b = self.box, other.box
        return Shape(lambda x, y: self.inside(x, y) or other.inside(x, y),
                     (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])))

    def __and__(self, other):
        return Shape(lambda x, y: self.inside(x, y) and other.inside(x, y), self.box)

    def __sub__(self, other):
        return Shape(lambda x, y: self.inside(x, y) and not other.inside(x, y), self.box)

    def mirrored(self, axis=32):
        left, top, right, bottom = self.box
        return Shape(lambda x, y: self.inside(2 * axis - x, y),
                     (2 * axis - right, top, 2 * axis - left, bottom))


def ellipse(cx, cy, rx, ry=None, angle=0):
    ry = rx if ry is None else ry
    c, s = cos(radians(angle)), sin(radians(angle))
    reach = max(rx, ry)

    def inside(x, y):
        dx, dy = x - cx, y - cy
        return ((dx * c + dy * s) / rx) ** 2 + ((dy * c - dx * s) / ry) ** 2 <= 1

    return Shape(inside, (cx - reach, cy - reach, cx + reach, cy + reach))


def rect(left, top, right, bottom):
    return Shape(lambda x, y: left <= x < right and top <= y < bottom,
                 (left, top, right, bottom))


def _near_segment(x, y, a, b):
    """(distance from the point to the segment a-b, how far along it, 0..1)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / length)) if length else 0.0
    return hypot(x - a[0] - t * dx, y - a[1] - t * dy), t


def polygon(points, soft=0):
    """A polygon; `soft` rounds its corners by growing it that many pixels."""
    edges = list(zip(points, points[1:] + points[:1]))

    def inside(x, y):
        crossings = sum(
            1 for (ax, ay), (bx, by) in edges
            if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax))
        return crossings % 2 == 1 or bool(soft) and any(
            _near_segment(x, y, a, b)[0] <= soft for a, b in edges)

    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return Shape(inside, (min(xs) - soft, min(ys) - soft, max(xs) + soft, max(ys) + soft))


def stroke(points, widths):
    """A thick line through the points. `widths` is a radius, or one for each point."""
    if not isinstance(widths, (list, tuple)):
        widths = [widths] * len(points)
    segments = list(zip(points, points[1:], widths, widths[1:]))

    def inside(x, y):
        for a, b, wa, wb in segments:
            distance, t = _near_segment(x, y, a, b)
            if distance <= wa + (wb - wa) * t:
                return True
        return False

    reach = max(widths)
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return Shape(inside, (min(xs) - reach, min(ys) - reach, max(xs) + reach, max(ys) + reach))


def mix(a, b, t):
    pairs = ((int(a[i:i + 2], 16), int(b[i:i + 2], 16)) for i in (1, 3, 5))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in pairs)


def shadow(color):
    return mix(color, "#6a2a62", 0.18)


def outline(color):
    return mix(color, "#26102c", 0.66)


def paint(shape, color, marks=(), line=True, shade=True):
    """Pixels of a shape. `marks` are (shape, color) patches painted onto it."""
    mask = shape.pixels()
    patches = [(mark.pixels(), tint) for mark, tint in marks]
    result = {}
    for x, y in mask:
        tint = color
        for patch, patch_color in patches:
            if (x, y) in patch:
                tint = patch_color
        if line and not {(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)} <= mask:
            result[x, y] = outline(tint)
        elif shade and ((x + 2, y + 3) not in mask or (x, y + 3) not in mask):
            result[x, y] = shadow(tint)
        else:
            result[x, y] = tint
    return result


def text(rows, x, y, colors):
    """Pixels of a drawing given as text, one character per pixel."""
    return {(x + dx, y + dy): colors[key]
            for dy, row in enumerate(rows)
            for dx, key in enumerate(row) if key in colors}


def grid(width, height, *layers):
    """Rows of colors (None = transparent) from layers of pixels, later ones on top."""
    rows = [[None] * width for _ in range(height)]
    for layer in layers:
        for (x, y), color in layer.items():
            if 0 <= x < width and 0 <= y < height:
                rows[y][x] = color
    return rows
