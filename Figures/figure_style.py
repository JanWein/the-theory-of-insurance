"""Shared vector drawing primitives for the book and its website."""

from pathlib import Path
from math import atan2, cos, sin

from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, PolyLine, Rect, String
from reportlab.lib.colors import HexColor

HERE = Path(__file__).resolve().parent
WEB = HERE.parent / "docs" / "assets"
INK = HexColor("#142b2b")
TEAL = HexColor("#0c6663")
COPPER = HexColor("#a74b2a")
MUTED = HexColor("#506565")
RULE = HexColor("#b5cbc5")
GRID = HexColor("#dce8e3")
PALE = HexColor("#eaf3ef")
WARM = HexColor("#f6e8df")
PAPER = HexColor("#f8faf7")
WHITE = HexColor("#ffffff")
MINT = HexColor("#87d1c1")


def text(drawing, x, y, value, *, size=10, color=INK, bold=False, align="start"):
    drawing.add(String(x, y, str(value), fontSize=size, fillColor=color,
                       fontName="Helvetica-Bold" if bold else "Helvetica", textAnchor=align))


def line(drawing, x1, y1, x2, y2, *, color=RULE, width=0.8, dash=None):
    drawing.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=width, strokeDashArray=dash))


def rect(drawing, x, y, width, height, *, fill=None, stroke=None, dash=None, radius=0):
    drawing.add(Rect(x, y, width, height, rx=radius, ry=radius,
                     fillColor=fill, strokeColor=stroke, strokeWidth=0.9, strokeDashArray=dash))


def dot(drawing, x, y, *, color=TEAL, radius=3, stroke=None):
    drawing.add(Circle(x, y, radius, fillColor=color, strokeColor=stroke, strokeWidth=1.1))


def arrow(drawing, x1, y1, x2, y2, *, color=TEAL):
    line(drawing, x1, y1, x2, y2, color=color, width=1.1)
    angle = atan2(y2 - y1, x2 - x1)
    head = [(x2, y2)] + [(x2 - 5 * cos(angle + a), y2 - 5 * sin(angle + a)) for a in (-0.55, 0.55)]
    area(drawing, head, color)


def area(drawing, points, color):
    drawing.add(Polygon([v for p in points for v in p], strokeColor=None, fillColor=color))


def hatch(drawing, x, y, width, height):
    """Use a visible texture as well as color for an unpaid amount."""
    rect(drawing, x, y, width, height, fill=WARM, stroke=COPPER)
    for offset in range(-int(height), int(width), 6):
        y1 = max(0, -offset)
        y2 = min(height, width - offset)
        if y1 < y2:
            line(drawing, x + offset + y1, y + y1, x + offset + y2, y + y2,
                 color=COPPER, width=0.6)


def swatches(drawing, entries, *, y=11):
    # Each entry provides enough horizontal room for its own label.
    for x, label, color, mode in entries:
        if mode == "hatch":
            hatch(drawing, x, y - 2, 14, 8)
        elif mode == "box":
            rect(drawing, x, y - 2, 14, 8, fill=color)
        else:
            line(drawing, x, y + 2, x + 17, y + 2, color=color, width=1.7, dash=mode)
        text(drawing, x + 22, y - 1, label, size=9, color=MUTED)


class Plot:
    """Linear coordinates, labelled grids, and series rendered as vector paths."""

    def __init__(self, x_range, y_range, x_ticks, y_ticks, xlabel, ylabel, *,
                 x_labels=None, height=202, bottom=55, top=None):
        self.drawing = Drawing(400, height)
        self.left, self.right = 43, 382
        self.bottom, self.top = bottom, top if top is not None else height - 23
        self.x_min, self.x_max = x_range
        self.y_min, self.y_max = y_range
        d = self.drawing
        for value in y_ticks:
            y = self.y(value)
            line(d, self.left, y, self.right, y, color=GRID)
            text(d, self.left - 7, y - 3, format(value, "g"), size=9, color=MUTED, align="end")
        for i, value in enumerate(x_ticks):
            x = self.x(value)
            line(d, x, self.bottom - 3, x, self.bottom, color=MUTED)
            label = x_labels[i] if x_labels is not None else format(value, "g")
            text(d, x, self.bottom - 15, label, size=9, color=MUTED, align="middle")
        line(d, self.left, self.bottom, self.right, self.bottom, color=MUTED)
        line(d, self.left, self.bottom, self.left, self.top, color=MUTED)
        text(d, self.left, self.top + 10, ylabel, bold=True)
        text(d, (self.left + self.right) / 2, self.bottom - 30, xlabel,
             color=MUTED, align="middle", size=9)

    def x(self, value):
        return self.left + (self.right - self.left) * (value - self.x_min) / (self.x_max - self.x_min)

    def y(self, value):
        return self.bottom + (self.top - self.bottom) * (value - self.y_min) / (self.y_max - self.y_min)

    def series(self, points, color, *, dash=None, width=1.9):
        coords = [(self.x(x), self.y(y)) for x, y in points]
        self.drawing.add(PolyLine(coords, strokeColor=color, strokeWidth=width,
                                  strokeDashArray=dash, strokeLineJoin=1))

    def marker(self, x, y, color=TEAL):
        dot(self.drawing, self.x(x), self.y(y), color=color, stroke=WHITE)


def save(name, drawing, *, web=False):
    renderPDF.drawToFile(drawing, str(HERE / (name + ".pdf")))
    if web:
        WEB.mkdir(parents=True, exist_ok=True)
        renderSVG.drawToFile(drawing, str(WEB / (name + ".svg")))
