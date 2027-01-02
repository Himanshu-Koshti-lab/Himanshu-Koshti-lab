#!/usr/bin/env python3
"""Draws the link buttons, the header and the pipeline diagram of the profile README into assets/profile/.

    pip install fonttools
    python3 scripts/render_panels.py

Text becomes outlines, so the panels look the same on every machine. Each panel has its own light
background, because GitHub shows it on a white or a dark page.
"""
from datetime import date
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/profile"

WIDTH = 828
PAGE, EDGE, WHITE = "#f7fafc", "#d3dfe8", "#ffffff"
INK, SOFT, BLUE, DEEP = "#14263a", "#4a5f73", "#0077b6", "#023e8a"


class Face:
    def __init__(self, weight):
        self.font = TTFont(ROOT / f"scripts/fonts/IBMPlexSans-{weight}.ttf")
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upem = self.font["head"].unitsPerEm

    def width(self, s, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in s) * size / self.upem

    def text(self, s, x, y, size, fill=INK, anchor="start"):
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * self.width(s, size)
        k = size / self.upem
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        for c in s:
            glyph = self.glyphs[self.cmap[ord(c)]]
            glyph.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += glyph.width * k
        return f'<path d="{pen.getCommands()}" fill="{fill}"/>'


REGULAR, MEDIUM, BOLD = Face("Regular"), Face("Medium"), Face("SemiBold")


def panel(name, height, title, body):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="{title}">'
        f'<title>{title}</title>'
        f'<rect x=".75" y=".75" width="{WIDTH - 1.5}" height="{height - 1.5}" rx="10" fill="{PAGE}" '
        f'stroke="{EDGE}" stroke-width="1.5"/>{body}</svg>\n')


# ------------------------------------------------------------------- header

JOBS = [  # company, first month, month after the last one (None: today), colour
    ("TCS", (2020, 1), (2022, 6), "#90cfe6"),
    ("Capgemini", (2022, 6), (2024, 8), "#48aed4"),
    ("TEKsystems", (2024, 8), (2026, 5), "#0077b6"),
    ("IntraEdge", (2026, 6), None, "#023e8a"),
]


def header():
    left, right, y = 40, WIDTH - 40, 196
    today = date.today()
    start, end = 2020 * 12 + 1, today.year * 12 + today.month + 1
    at = lambda ym: left + (ym[0] * 12 + ym[1] - start) / (end - start) * (right - left)
    out = [BOLD.text("Himanshu Koshti", left - 2, 78, 46),
           MEDIUM.text("Senior Software Engineer", left, 114, 23, BLUE),
           REGULAR.text("Backend services in Java, Spring Boot, Kafka and PostgreSQL", left, 146, 19, SOFT)]
    for company, first, last, colour in JOBS:
        x, x2 = at(first), at(last) if last else right
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{x2 - x - (3 if last else 0):.1f}" height="10" rx="2" '
                   f'fill="{colour}"/>')
        # The current job is short and at the edge: its label ends where the bar ends.
        x, anchor = (x, "start") if last else (right, "end")
        out.append(BOLD.text(company, x, y + 33, 18, INK, anchor))
        out.append(REGULAR.text(str(first[0]), x, y + 53, 16, SOFT, anchor))
    panel("header.svg", 272, "Himanshu Koshti, Senior Software Engineer", "".join(out))


# ----------------------------------------------------------------- pipeline

def box(x, y, w, h, title, note, line=BLUE, fill=WHITE, size=17):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{line}" stroke-width="2"/>'
            + BOLD.text(title, x + w / 2, y + h / 2 - 4, size, INK, "middle")
            + REGULAR.text(note, x + w / 2, y + h / 2 + 18, 14.5, SOFT, "middle"))


def line(d, colour, dashed=False):
    dash = ' stroke-dasharray="6 5"' if dashed else ""
    head = {BLUE: "blue", SOFT: "soft", DEEP: "deep"}[colour]
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="2"{dash} marker-end="url(#{head})"/>'


def pipeline():
    heads = "".join(f'<marker id="{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="11" markerHeight="11" '
                    f'orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
                    for i, c in (("blue", BLUE), ("soft", SOFT), ("deep", DEEP)))
    out = [f"<defs>{heads}</defs>",
           # Who may use which event
           box(462, 26, 206, 72, "Event Register Service", "approves event access", DEEP, "#e9f3fa"),
           line("M462 62H393a8 8 0 0 0 -8 8V165", DEEP, True),
           line("M668 62H724a8 8 0 0 1 8 8V165", DEEP, True),
           MEDIUM.text("may publish?", 373, 130, 15, DEEP, "end"),
           MEDIUM.text("may read?", 720, 130, 15, DEEP, "end"),
           # The way of a swipe
           box(24, 168, 144, 80, "Hawkeye", "sends test swipes"),
           box(296, 168, 178, 80, "Event Data Service", "validates each swipe"),
           box(660, 168, 144, 80, "Falcon", "reports spending"),
           line("M169 208H292", BLUE), line("M475 208H656", BLUE),
           MEDIUM.text("card-swipes", 230, 197, 15, BLUE, "middle"),
           MEDIUM.text("card-swipes-approved", 565, 197, 15, BLUE, "middle"),
           # Where it ends up
           box(24, 322, 144, 72, "Dead-letter topic", "after 4 failed tries", "#9fb2c2", size=15),
           box(346, 322, 128, 72, "PostgreSQL", "swipes, outbox", "#9fb2c2", size=16),
           box(660, 322, 144, 72, "PostgreSQL", "each swipe once", "#9fb2c2", size=16),
           line("M320 249V350a8 8 0 0 1 -8 8H172", SOFT), line("M410 249V318", SOFT), line("M732 249V318", SOFT)]
    panel("pipeline.svg", 420, "How a card swipe moves through the pipeline", "".join(out))


# ------------------------------------------------------------------ buttons

def button(name, label, colour, icon):
    """Two of these fit side by side on a desktop page; on a phone they stack.

    The clear edge of 4 keeps them apart, because GitHub drops margins from a README.
    """
    w, h, gap = 404, 96, 18
    size = 34
    x = (w - 44 - gap - BOLD.width(label, size)) / 2
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {w + 8} {h + 8}" role="img" aria-label="{label}">'
        f'<title>{label}</title><rect width="{w}" height="{h}" rx="14" fill="{colour}"/>'
        f'<g transform="translate({x:.1f} {(h - 44) / 2:g})">{icon}</g>'
        f'{BOLD.text(label, x + 44 + gap, h / 2 + 12, size, WHITE)}</svg>\n')


def buttons():
    window = (f'<rect x="2" y="5" width="40" height="34" rx="6" fill="none" stroke="{WHITE}" stroke-width="3.5"/>'
              f'<path d="M2 16H42" stroke="{WHITE}" stroke-width="3.5"/>'
              f'<path d="M17 22.5l-5.5 5.5 5.5 5.5M27 22.5l5.5 5.5-5.5 5.5" fill="none" '
              f'stroke="{WHITE}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    button("button-portfolio.svg", "Portfolio", DEEP, window)
    button("button-linkedin.svg", "LinkedIn", BLUE,
           f'<rect width="44" height="44" rx="7" fill="{WHITE}"/>' + BOLD.text("in", 22, 34, 34, BLUE, "middle"))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    buttons()
    header()
    pipeline()
