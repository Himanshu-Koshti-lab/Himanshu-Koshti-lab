#!/usr/bin/env python3
"""Draws the comic-book panels of the profile README into assets/svg/.

    pip install fonttools
    python3 scripts/render_svgs.py

All lettering becomes outlines, so the panels look the same on every machine.
Screenshots come from assets/shots/ and are embedded. Nothing depends on an
animation to become visible, because browsers pause SVGs that are off screen.
"""
import base64
import math
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/svg"
SHOTS = ROOT / "assets/shots"

INK, PAPER = "#15120f", "#ffffff"
YELLOW, RED, CYAN = "#ffd60a", "#e8262a", "#18a8ea"
BLUE, GREEN, PINK, ORANGE = "#2a4bd0", "#12a66a", "#ff5c9e", "#ff8a1f"
TINT = {YELLOW: "#ffe766", RED: "#ff5a4d", CYAN: "#63cbfa", BLUE: "#5275f2",
        GREEN: "#45cf95", PINK: "#ff92bf", ORANGE: "#ffae5c"}
SHADE = {YELLOW: "#ffb300", RED: "#b30f1d", CYAN: "#0b7fc2", BLUE: "#1a2f97",
         GREEN: "#0b7d4f", PINK: "#d9327a", ORANGE: "#e0640a"}


# ---------------------------------------------------------------- lettering

class Face:
    def __init__(self, name):
        self.font = TTFont(ROOT / "scripts/fonts" / name)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upem = self.font["head"].unitsPerEm

    def width(self, s, size, track=0):
        k = size / self.upem
        return sum(self.glyphs[self.cmap[ord(c)]].width * k + track for c in s) - track

    def path(self, s, x, y, size, anchor="start", track=0):
        w = self.width(s, size, track)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        k = size / self.upem
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in s:
            g = self.glyphs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += g.width * k + track
        return pen.getCommands()


LOUD, TALK = Face("Bangers-Regular.ttf"), Face("ComicNeue-Bold.ttf")
_ids = iter(range(10 ** 6))


def loud(s, x, y, size, fill=INK, anchor="start", track=1):
    return f'<path d="{LOUD.path(s, x, y, size, anchor, track)}" fill="{fill}"/>'


def talk(s, x, y, size, fill=INK, anchor="start"):
    return f'<path d="{TALK.path(s, x, y, size, anchor)}" fill="{fill}"/>'


def block(s, x, y, size, fill=PAPER, anchor="start", depth=None, track=2, edge=INK):
    """Comic title: thick outline and a solid shadow that falls down and right."""
    depth = depth or size * .09
    i, line = f"t{next(_ids)}", size * .1
    steps = max(3, int(depth / 3))
    shadow = "".join(f'<use href="#{i}" x="{depth * n / steps:.1f}" y="{depth * n / steps:.1f}"/>'
                     for n in range(1, steps + 1))
    return (f'<defs><path id="{i}" d="{LOUD.path(s, x, y, size, anchor, track)}"/></defs>'
            f'<g fill="{edge}" stroke="{edge}" stroke-width="{line:.1f}" stroke-linejoin="round">'
            f'{shadow}<use href="#{i}"/></g><use href="#{i}" fill="{fill}"/>')


def wrap(s, size, width):
    lines, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and TALK.width(trial, size) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


# --------------------------------------------------------------- ink and dots

def rot(body, deg, cx, cy):
    return f'<g transform="rotate({deg} {cx} {cy})">{body}</g>'


def poly(pts, fill, line=8, extra=""):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return (f'<polygon points="{p}" fill="{fill}" stroke="{INK}" stroke-width="{line}" '
            f'stroke-linejoin="round"{extra}/>')


def box(x, y, w, h, fill=PAPER, line=6, shadow=8, skew=0):
    pts = [(x + skew, y), (x + w + skew, y), (x + w - skew, y + h), (x - skew, y + h)]
    drop = poly([(a + shadow, b + shadow) for a, b in pts], INK, line) if shadow else ""
    return drop + poly(pts, fill, line)


def dots(x, y, w, h, color, pitch=22, top=0.0, bottom=1.0, opacity=1):
    """Halftone. Each row is one line of round dashes; its width sets the dot size."""
    rows, out = int(h / (pitch / 2)) + 1, []
    for r in range(rows + 1):
        size = (top + (bottom - top) * r / rows) * pitch * .78
        if size > 1:
            yy, xx = y + r * pitch / 2, x + (pitch / 2 if r % 2 else 0)
            out.append(f'<path d="M{xx:.0f} {yy:.0f}H{x + w:.0f}" stroke-width="{size:.1f}"/>')
    return (f'<g stroke="{color}" stroke-linecap="round" stroke-dasharray="0 {pitch}" '
            f'opacity="{opacity}">{"".join(out)}</g>')


def rays(cx, cy, r, color, n=18, spin=False):
    d = ""
    for i in range(n):
        a, b = 2 * math.pi * (i + .3) / n, 2 * math.pi * (i + .8) / n
        d += (f"M{cx} {cy}L{cx + r * math.cos(a):.0f} {cy + r * math.sin(a):.0f}"
              f"L{cx + r * math.cos(b):.0f} {cy + r * math.sin(b):.0f}Z")
    style = f' class="spin" style="transform-origin:{cx}px {cy}px"' if spin else ""
    return f'<path d="{d}" fill="{color}"{style}/>'


def star(cx, cy, rx, ry, fill, n=14, inner=.74, seed=1, line=7, shadow=8):
    rnd, pts = random.Random(seed), []
    for i in range(n * 2):
        a = math.pi * i / n - math.pi / 2
        k = (inner if i % 2 else 1) * rnd.uniform(.93, 1.07)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    drop = poly([(x + shadow, y + shadow) for x, y in pts], INK, line) if shadow else ""
    return drop + poly(pts, fill, line)


def shout(lines, cx, cy, size, fill=YELLOW, color=INK, tilt=-6, seed=1, pad=1.0, wobble=True):
    """A burst sized to the words in it."""
    w = max(LOUD.width(s, size, 1) for s in lines)
    h = size * .98 * len(lines)
    rx, ry = (w * .74 + size * .55) * pad, (h * .8 + size * .55) * pad
    body = star(cx, cy, rx, ry, fill, seed=seed)
    y = cy - h / 2 + size * .82
    for s in lines:
        body += loud(s, cx, y, size, color, "middle")
        y += size * .98
    if wobble:
        body = f'<g class="pop" style="transform-origin:{cx}px {cy}px">{body}</g>'
    return rot(body, tilt, cx, cy)


def bubble(lines, cx, cy, size, tail, fill=PAPER):
    """A speech bubble; tail is the point it is spoken from."""
    w = max(LOUD.width(s, size, 1) for s in lines)
    rx, ry = w * .66 + size * .35, size * .62 * len(lines) + size * .45
    a = math.atan2(tail[1] - cy, tail[0] - cx)
    p, q = [(cx + rx * .93 * math.cos(a + o), cy + ry * .93 * math.sin(a + o)) for o in (-.24, .24)]
    out = (f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round" fill="{fill}">'
           f'<ellipse cx="{cx}" cy="{cy}" rx="{rx:.0f}" ry="{ry:.0f}"/>'
           f'<path d="M{p[0]:.0f} {p[1]:.0f}L{tail[0]} {tail[1]}L{q[0]:.0f} {q[1]:.0f}"/></g>'
           f'<ellipse cx="{cx}" cy="{cy}" rx="{rx - 3.5:.0f}" ry="{ry - 3.5:.0f}" fill="{fill}"/>')
    y = cy - size * .98 * len(lines) / 2 + size * .82
    for s in lines:
        out += loud(s, cx, y, size, INK, "middle")
        y += size * .98
    return out


def shot(name, x, y, w, h, tilt=0, line=8, shadow=14):
    data = base64.b64encode((SHOTS / f"{name}.jpg").read_bytes()).decode()
    i = f"c{next(_ids)}"
    body = (f'<rect x="{x + shadow}" y="{y + shadow}" width="{w}" height="{h}" fill="{INK}" '
            f'stroke="{INK}" stroke-width="{line}"/>'
            f'<clipPath id="{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
            f'<image href="data:image/jpeg;base64,{data}" x="{x}" y="{y}" width="{w}" height="{h}" '
            f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{i})"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{INK}" '
            f'stroke-width="{line}" stroke-linejoin="round"/>')
    return rot(body, tilt, x + w / 2, y + h / 2)


CSS = """<style>
.spin{animation:spin 160s linear infinite}
.pop{animation:pop 3.2s ease-in-out infinite}
.fly{animation:fly 4.5s ease-in-out infinite}
.steam{animation:steam 3s ease-in-out infinite}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pop{0%,82%,100%{transform:scale(1)}88%{transform:scale(1.07) rotate(2deg)}94%{transform:scale(.98)}}
@keyframes fly{0%,100%{transform:translateY(0)}50%{transform:translateY(-12px)}}
@keyframes steam{0%,100%{transform:translateX(-4px)}50%{transform:translateX(5px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def save(name, w, h, title, body, frame=10):
    """Every panel paints its own background, so it reads on any page colour."""
    m = frame / 2
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
           f'aria-label="{title}"><title>{title}</title>{CSS}'
           f'<clipPath id="page"><rect x="{m}" y="{m}" width="{w - frame}" height="{h - frame}"/></clipPath>'
           f'<g clip-path="url(#page)">{body}</g>'
           f'<rect x="{m}" y="{m}" width="{w - frame}" height="{h - frame}" fill="none" '
           f'stroke="{INK}" stroke-width="{frame}"/></svg>')
    (OUT / f"{name}.svg").write_text(svg)
    print(f"{name}.svg {len(svg) // 1024} KB")


# ------------------------------------------------------------------- the hero

def mug(x, y, scale=1.0, fly=True):
    """The hero of the comic: Java, with a cape."""
    s = f'stroke="{INK}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"'
    tube = lambda d, c, w: (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 18}" stroke-linecap="round"/>'
                            f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')
    cape = (f'<path d="M-104 -92C-190 -30 -236 96 -300 214C-250 196 -226 214 -204 244C-176 208 -140 214 -112 250'
            f'C-84 214 -40 212 -8 246C24 210 66 214 92 248C116 212 152 214 178 240C190 120 160 -20 104 -92Z" fill="{RED}" {s}/>'
            f'<path d="M-150 20C-186 90 -200 150 -206 214M-96 40C-116 110 -118 170 -112 220M122 40C140 110 142 160 140 208" '
            f'fill="none" stroke="{SHADE[RED]}" stroke-width="10" stroke-linecap="round"/>')
    legs = (tube("M-52 146V214", BLUE, 34) + tube("M52 146V214", BLUE, 34)
            + f'<path d="M-30 206V262H-118C-118 232 -96 224 -74 220V206Z" fill="{RED}" {s}/>'
            + f'<path d="M30 206V262H118C118 232 96 224 74 220V206Z" fill="{RED}" {s}/>')
    handle = tube("M112 -58C214 -84 226 66 104 62", CYAN, 32)
    arm = (tube("M-112 -6C-176 -22 -196 -84 -190 -150", CYAN, 32)
           + f'<path d="M-232 -176C-236 -222 -206 -240 -184 -234C-160 -244 -138 -222 -146 -178C-148 -150 -226 -150 -232 -176Z" fill="{RED}" {s}/>'
           + f'<path d="M-208 -200V-226M-186 -202V-230M-165 -200V-224" fill="none" {s}/>')
    body = (f'<path d="M-128 -122L-112 112C-110 146 -88 156 -60 156H60C88 156 110 146 112 112L128 -122Z" fill="{CYAN}" {s}/>'
            f'<path d="M84 -104L72 112C70 134 58 144 44 146H60C84 146 100 138 102 112L117 -104Z" fill="{SHADE[CYAN]}"/>'
            f'<path d="M-104 -70L-94 74" stroke="{TINT[CYAN]}" stroke-width="13" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="-122" rx="128" ry="32" fill="{PAPER}" {s}/>'
            f'<ellipse cx="0" cy="-119" rx="104" ry="20" fill="#6b3a1c" stroke="{INK}" stroke-width="6"/>'
            f'<ellipse cx="-34" cy="-122" rx="34" ry="6" fill="#a9683a"/>')
    face = (f'<path d="M-122 -66C-70 -86 -30 -62 0 -58C30 -62 70 -86 122 -66L118 -18C76 2 34 -2 0 -26C-34 -2 -76 2 -118 -18Z" fill="{INK}"/>'
            f'<path d="M-92 -52L-28 -36C-34 -20 -76 -14 -92 -52ZM92 -52L28 -36C34 -20 76 -14 92 -52Z" fill="{PAPER}"/>'
            f'<path d="M-34 20C-8 38 26 34 46 10" fill="none" {s}/><path d="M40 4L54 12" fill="none" {s}/>')
    badge = (poly([(0, 50), (62, 72), (44, 122), (0, 146), (-44, 122), (-62, 72)], YELLOW, 7)
             + loud("{ }", 0, 118, 58, RED, "middle", 0))
    curl = "M{0} -152C{1} -186 {2} -206 {0} -242"
    steam = "".join(f'<path d="{curl.format(a, a - 34, a + 34)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
                    for a in (-46, 6, 58) for c, w in ((INK, 30), (PAPER, 14)))
    inner = (f'{cape}{legs}{handle}{body}{face}{badge}{arm}<g class="steam">{steam}</g>')
    return f'<g transform="translate({x} {y}) scale({scale})"><g{" class=%sfly%s" % (chr(34), chr(34)) if fly else ""}>{inner}</g></g>'


def cover():
    w, h = 1680, 900
    b = f'<rect width="{w}" height="{h}" fill="{YELLOW}"/>'
    b += rays(1290, 470, 1700, TINT[YELLOW], 20, spin=True)
    b += dots(0, 470, w, 430, ORANGE, 26, 0, 1.05)
    b += star(1345, 490, 372, 392, PAPER, 18, .8, seed=7, line=9, shadow=0)
    b += mug(1388, 545, 1.16)
    b += rot(block("HIMANSHU", 64, 368, 282, RED, depth=24, track=4)
             + block("KOSHTI", 64, 646, 296, PAPER, depth=24, track=4), -4, 500, 460)
    top = "JAVA  *  SPRING BOOT  *  SCALABLE BACKENDS"
    b += f'<rect width="{w}" height="76" fill="{INK}"/>' + loud(top, w / 2, 56, 50, YELLOW, "middle", 15)
    title = "SENIOR SOFTWARE ENGINEER @ INTRAEDGE"
    b += box(60, 702, LOUD.width(title, 60, 2) + 64, 82, PAPER, 7, 10, 6) + loud(title, 92, 764, 60, INK, track=2)
    line = "Building scalable backends, one issue at a time."
    b += box(60, 804, TALK.width(line, 40) + 56, 64, YELLOW, 7, 8) + talk(line, 88, 849, 40)
    b += shout(["7+", "YEARS!"], 1004, 552, 74, CYAN, PAPER, -9, seed=5)
    save("cover", w, h, "Himanshu Koshti, Senior Software Engineer at IntraEdge", b, 12)


def banner(name, title, line, color):
    w, h = 1680, 190
    b = f'<rect width="{w}" height="{h}" fill="{color}"/>' + dots(0, 0, w, h, SHADE[color], 24, 0, .95)
    b += rot(block(title, 56, 140, 128, PAPER, depth=12, track=5), -1.2, 400, 100)
    size, tw = 42, TALK.width(line, 42)
    b += box(w - tw - 116, 62, tw + 56, 72, YELLOW if color != YELLOW else PAPER, 6, 8, 5)
    b += talk(line, w - tw - 88, 112, size)
    save(name, w, h, f"{title}: {line}", b)


def tag(s, x, y, fill=INK, color=YELLOW):
    w = LOUD.width(s, 31, 2) + 32
    return f'<rect x="{x - w:.0f}" y="{y}" width="{w:.0f}" height="44" fill="{fill}"/>' + loud(s, x - w + 16, y + 34, 31, color, track=2), w


def caption(lines, tags, y=500, h=112):
    b = box(30, y, 756, h, PAPER, 6, 8)
    ty = y + 49
    for s in lines:
        b += talk(s, 54, ty, 33)
        ty += 40
    x = 772
    for s, fill, color in tags:
        t, w = tag(s, x, y - 30, fill, color)
        b, x = b + t, x - w - 10
    return b


def card(name, title, text, color, sfx, stack, video=False, tilt=-2, bg="rays", side="right", size=104):
    """One project as a comic panel: screenshot, name, sound effect, caption."""
    w, h = 824, 640
    b = f'<rect width="{w}" height="{h}" fill="{color}"/>'
    b += rays(412, 230, 900, TINT[color], 16) if bg == "rays" else dots(0, 0, w, h, SHADE[color], 24, .15, 1)
    b += shot(name, 62, 36, 692, 372, tilt)
    lines = wrap(text, 33, 706)
    assert len(lines) <= 2, (name, lines)
    tags = [(stack, INK, YELLOW)] + ([("VIDEO INSIDE", RED, PAPER)] if video else [])
    b += caption(lines, tags)
    b += rot(block(title, 36, 458, size, PAPER if color != YELLOW else RED, depth=11, track=3), -3, 200, 430)
    b += sfx
    save(f"card-{name}", w, h, f"{title}: {text}", b)


def splash(name, title, text, color, sfx, stack, video, tilt, geometry):
    w, h = 1680, 860
    b = f'<rect width="{w}" height="{h}" fill="{color}"/>' + rays(1050, 330, 1700, TINT[color], 22, spin=True)
    b += dots(0, 430, w, 430, SHADE[color], 26, 0, 1)
    b += shot(name, *geometry, tilt, 11, 20)
    lines = wrap(text, 46, 1500)
    assert len(lines) <= 2, (name, lines)
    ch = 44 + 60 * len(lines)
    y = h - ch - 46
    b += box(52, y, 1564, ch, PAPER, 8, 12)
    for i, s in enumerate(lines):
        b += talk(s, 88, y + 66 + 58 * i, 46)
    b += rot(block(title, 56, y - 34, 224, YELLOW if color != YELLOW else RED, depth=20, track=4), -5, 200, y - 60)
    x = 1606
    for s, fill, c in [(stack, INK, YELLOW)] + ([("VIDEO INSIDE", RED, PAPER)] if video else []):
        tw = LOUD.width(s, 44, 2) + 40
        b += f'<rect x="{x - tw:.0f}" y="{y - 42}" width="{tw:.0f}" height="60" fill="{fill}"/>' + loud(s, x - tw + 20, y + 4, 44, c, track=2)
        x -= tw + 14
    save(f"splash-{name}", w, h, f"{title}: {text}", b + sfx, 12)


# -------------------------------------------------------- the card swipe chase

def bank_card(x, y, s, tilt, number="4242", color=CYAN):
    b = (f'<rect x="8" y="10" width="330" height="208" rx="22" fill="{INK}"/>'
         f'<rect width="330" height="208" rx="22" fill="{color}" stroke="{INK}" stroke-width="8"/>'
         f'<rect x="4" y="34" width="322" height="30" fill="{INK}"/>'
         f'<rect x="28" y="88" width="56" height="42" rx="7" fill="{YELLOW}" stroke="{INK}" stroke-width="5"/>'
         f'<path d="M28 109H84M56 88V130" stroke="{INK}" stroke-width="4"/>')
    for g in range(3):
        for d in range(4):
            b += f'<circle cx="{38 + g * 68 + d * 14}" cy="168" r="5.5" fill="{PAPER}"/>'
    b += loud(number, 236, 180, 38, PAPER, track=2)
    return f'<g transform="translate({x} {y}) rotate({tilt}) scale({s})">{b}</g>'


def tick(x, y, s=1, color=GREEN):
    d = f"M{x} {y}l{14 * s} {16 * s}l{28 * s} {-36 * s}"
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{20 * s}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{9 * s}" stroke-linecap="round" stroke-linejoin="round"/>')


def scene(name, title, text, color, art, bg="rays"):
    w, h = 824, 640
    b = f'<rect width="{w}" height="{h}" fill="{color}"/>'
    b += rays(420, 260, 900, TINT[color], 16) if bg == "rays" else dots(0, 0, w, h, SHADE[color], 24, .1, 1)
    lines = wrap(text, 33, 706)
    assert len(lines) <= 2, (name, lines)
    b += art + caption(lines, [(title, INK, YELLOW)])
    save(f"scene-{name}", w, h, f"{title}: {text}", b)


def chase():
    speed = "".join(f'<path d="M{x} {y}h{l}" stroke="{INK}" stroke-width="{t}" stroke-linecap="round"/>'
                    for x, y, l, t in ((22, 150, 120, 9), (40, 196, 70, 6), (18, 244, 104, 9), (36, 292, 64, 6)))
    terminal = (f'<g transform="translate(486 60) rotate(5)"><rect x="12" y="14" width="250" height="370" rx="26" fill="{INK}"/>'
                f'<rect width="250" height="370" rx="26" fill="{PAPER}" stroke="{INK}" stroke-width="9"/>'
                f'<rect x="28" y="30" width="194" height="104" rx="8" fill="{GREEN}" stroke="{INK}" stroke-width="7"/>'
                + loud("PAID?", 125, 104, 62, PAPER, "middle")
                + "".join(f'<rect x="{34 + c * 64}" y="{162 + r * 50}" width="52" height="36" rx="7" fill="{[YELLOW, YELLOW, RED][c] if r == 3 else "#d8d4cc"}" stroke="{INK}" stroke-width="5"/>'
                          for r in range(4) for c in range(3)) + "</g>")
    scene("swipe", "HAWKEYE", "A card is swiped. Hawkeye fires the event into Kafka and watches it fly.", YELLOW,
          terminal + speed + bank_card(150, 156, 1.14, -8) + shout(["BEEP!"], 206, 124, 78, RED, PAPER, -10, seed=3))

    sheet = (f'<g transform="translate(72 34) rotate(-3)"><rect x="12" y="14" width="390" height="420" fill="{INK}"/>'
             f'<rect width="390" height="420" fill="{PAPER}" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="4" y="4" width="382" height="72" fill="{INK}"/>' + loud("CHECKLIST", 195, 60, 56, YELLOW, "middle", 3)
             + "".join(loud(s, 34, 144 + i * 74, 50, INK, track=2) + tick(300, 128 + i * 74, 1.15)
                       for i, s in enumerate(("LUHN", "DUPLICATE", "EXPIRY", "LIMIT"))) + "</g>")
    scene("eds", "EDS", "EDS checks the number, duplicates, expiry and limits. Bad swipes stop here.", CYAN,
          sheet + bank_card(492, 168, .86, 9, color=ORANGE) + shout(["APPROVED!"], 632, 410, 62, GREEN, PAPER, -8, seed=9)
          + bubble(["HOLD IT!"], 640, 88, 62, (505, 190)), "dots")

    def label(s, x, y, c, tilt):
        tw = LOUD.width(s, 44, 2) + 44
        return rot(box(x, y, tw, 64, c, 6, 7) + loud(s, x + 22, y + 49, 44, INK if c != RED else PAPER, track=2), tilt, x, y)
    wall = (f'<rect x="372" y="-10" width="74" height="520" fill="#d8d4cc" stroke="{INK}" stroke-width="8"/>'
            + "".join(f'<path d="M372 {y}H446" stroke="{INK}" stroke-width="6"/>' for y in range(30, 500, 52))
            + f'<rect x="364" y="58" width="90" height="196" fill="{GREEN}" stroke="{INK}" stroke-width="8"/>' + loud("OK", 409, 180, 64, PAPER, "middle", 2))
    stop = poly([(410 + 88 * math.cos(math.pi / 8 + i * math.pi / 4), 372 + 88 * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)], RED, 9)
    stop += loud("STOP", 410, 394, 66, PAPER, "middle", 2)
    go = "".join(f'<path d="M{x} {y}h{l}" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>' for x, y, l in ((300, 96, 48), (286, 206, 60)))
    scene("ers", "ERS", "An app asks for an event. ERS hands over the approved fields and nothing else.", PINK,
          wall + go + label("AMOUNT", 510, 60, YELLOW, -3) + label("MERCHANT", 480, 166, YELLOW, 3)
          + tick(716, 90, 1.1) + tick(736, 212, 1.1)
          + label("CARD NUMBER", 44, 352, PAPER, -5) + stop + bubble(["NOT YOU!"], 664, 380, 56, (500, 372)))

    vals = [(19.8, CYAN), (16, YELLOW), (15, GREEN), (14, PINK), (13, ORANGE), (12, BLUE), (10.2, PAPER)]
    donut, a = f'<circle cx="262" cy="262" r="206" fill="{INK}"/>', -math.pi / 2
    for v, c in vals:
        z = a + 2 * math.pi * v / 100
        pull = 22 if c == CYAN else 0
        ox, oy = pull * math.cos((a + z) / 2), pull * math.sin((a + z) / 2)
        p = lambda r, t: f"{250 + ox + r * math.cos(t):.1f} {246 + oy + r * math.sin(t):.1f}"
        donut += (f'<path d="M{p(206, a)}A206 206 0 0 1 {p(206, z)}L{p(104, z)}A104 104 0 0 0 {p(104, a)}Z" '
                  f'fill="{c}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
        a = z
    donut += f'<circle cx="250" cy="246" r="100" fill="{PAPER}" stroke="{INK}" stroke-width="8"/>' + loud("SPENT", 250, 270, 66, INK, "middle", 2)
    scene("falcon", "FALCON", "Falcon masks the card, adds up the spending and shows where the money went.", RED,
          f'<g transform="translate(0 8)">{donut}</g>' + bank_card(486, 246, .88, 6, color=BLUE) + bubble(["DINING WINS", "AGAIN!"], 606, 118, 60, (398, 118)), "dots")


# -------------------------------------------------------------- powers and end

def powers():
    w, h = 1680, 760
    b = f'<rect width="{w}" height="{h}" fill="{CYAN}"/>' + rays(270, 420, 1800, TINT[CYAN], 22)
    b += dots(0, 400, w, 360, SHADE[CYAN], 26, 0, .95)
    b += star(262, 430, 250, 262, YELLOW, 16, .8, seed=4, line=8, shadow=10) + mug(272, 452, .74, fly=False)
    b += rot(block("POWERS", 44, 156, 150, YELLOW, depth=14, track=5), -4, 200, 120)
    groups = [("BACKEND", "Java, Spring Boot, Node.js, Express", RED), ("DATA", "PostgreSQL, Kafka, Flyway", GREEN),
              ("FRONTEND", "React, TypeScript, Vite", BLUE), ("SECURITY", "OAuth 2.1, OpenID Connect", PINK),
              ("DESKTOP + MOBILE", "C++, Qt Quick, Android", ORANGE), ("DELIVERY", "Docker, Jenkins, Nexus, GitHub Actions", INK)]
    for i, (head, line, color) in enumerate(groups):
        x, y = 556 + (i % 2) * 552, 50 + (i // 2) * 228
        b += box(x, y, 512, 192, PAPER, 8, 12) + f'<rect x="{x}" y="{y}" width="512" height="74" fill="{color}" stroke="{INK}" stroke-width="8"/>'
        b += loud(head, x + 26, y + 57, 56, INK if color in (PINK, ORANGE) else PAPER, track=3)
        for n, s in enumerate(wrap(line, 40, 466)):
            b += talk(s, x + 26, y + 118 + n * 46, 40)
    save("powers", w, h, "Powers: " + "; ".join(f"{a.title()}: {t}" for a, t, _ in groups), b, 12)


def end():
    w, h = 1680, 170
    b = f'<rect width="{w}" height="{h}" fill="{YELLOW}"/>' + dots(0, 0, w, h, SHADE[YELLOW], 24, 0, .95)
    b += rot(block("TO BE CONTINUED...", w - 60, 126, 116, RED, "end", 11, 5), -1.2, 1200, 90)
    line = "Meanwhile, in the next commit"
    b += box(56, 50, TALK.width(line, 42) + 56, 72, PAPER, 6, 8, 5) + talk(line, 84, 100, 42)
    save("end", w, h, "Meanwhile, in the next commit: to be continued", b)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cover()

    splash("depguard", "DEPGUARD", "Paste a pom.xml or a Gradle build. See every jar it drags in, on one map, "
           "with the known vulnerabilities. Then press Fix everything.", RED,
           shout(["72 KNOWN", "VULNERABILITIES?", "NOW 29!"], 276, 226, 62, YELLOW, INK, -8, seed=6),
           "JAVA + REACT", True, 1.6, (500, 52, 1130, 520))

    banner("chapter-squad", "THE BACKEND SQUAD", "Six tools other apps lean on", BLUE)
    card("heimdall", "HEIMDALL", "One login for every app. An OpenID Connect provider with consent for each scope.", GREEN,
         bubble(["WHO GOES", "THERE?"], 664, 96, 52, (520, 190)), "JAVA + REACT", True, -2, "dots")
    card("vault-manager", "VAULT MANAGER", "Secrets go in encrypted and only the app gets them back. Admins can't peek.", YELLOW,
         shout(["SHHH!"], 668, 262, 76, PINK, PAPER, 8, seed=2), "JAVA + REACT", True, 2, "dots", size=96)
    card("pgaas", "PGAAS", "Register an app and it gets its own Postgres database, watched live.", CYAN,
         shout(["ONE DB,", "PLEASE!"], 664, 338, 58, YELLOW, INK, -7, seed=8), "JAVA + REACT", True, 2)
    card("hawkeye", "HAWKEYE", "A Kafka console where you can see each record fly from producer to consumer.", RED,
         shout(["WHOOSH!"], 632, 352, 70, YELLOW, INK, -8, seed=3), "JAVA + REACT", True, -2)
    card("rpaas", "RPAAS", "A page for every release: its plan, its proof, its rollback, its two approvals.", ORANGE,
         shout(["SHIP IT!"], 640, 206, 74, GREEN, PAPER, -8, seed=11), "NODE + REACT", True, -2, "dots")
    card("bifrost", "BIFROST", "The bridge to all of them: one page with every app, its version and its state.", BLUE,
         bubble(["THIS WAY!"], 636, 372, 58, (490, 290)), "JAVA + REACT", True, 2)

    banner("chapter-chase", "THE CARD SWIPE CHASE", "One swipe, four panels", RED)
    chase()

    banner("chapter-hours", "AFTER HOURS", "Built for fun, on Linux and Android", PINK)
    splash("pixflow", "PIXFLOW", "Move the pointer and it sheds pixels that swirl like ink in water. "
           "A real fluid simulation, up to two million pixels on the GPU.", YELLOW,
           shout(["SPLASH!"], 330, 180, 120, CYAN, PAPER, -10, seed=12), "C++ & QT", False, -1.4, (430, 50, 1190, 560))
    card("pro10", "PRO10 CAMERA", "One tap sets the camera, adds the look and takes the photo. Five filters.", PINK,
         shout(["CLICK!"], 672, 236, 76, YELLOW, INK, 8, seed=2), "ANDROID", False, 2, size=98)
    card("doomlauncher", "DOOMLAUNCHER", "A home screen of big, loud tiles for Android, in the style of Windows 8.", CYAN,
         shout(["TAP!"], 690, 262, 84, RED, PAPER, -10, seed=5), "ANDROID", False, -2, "dots", size=98)
    card("gittree", "GITTREE", "Any repository's commits as a tree. Click one to see who, when and why.", GREEN,
         bubble(["WHO DID THIS?"], 594, 366, 52, (420, 260)), "C++ & QT", False, -2)
    card("docktree", "DOCKTREE", "What your Docker containers use, as a treemap: the bigger, the hungrier.", ORANGE,
         bubble(["WHO ATE", "MY RAM?"], 650, 348, 54, (470, 230)), "C++ & QT", False, 2, "dots")
    card("resource-monitor", "RESOURCE MONITOR", "A task manager in the Omarchy bar: processes, CPU, memory, GPUs, disks.", BLUE,
         shout(["END TASK!"], 640, 82, 60, RED, PAPER, 6, seed=9), "QML + PYTHON", False, 2, size=90)
    card("vision", "VISION", "A Docker desktop: logs, stats, images and volumes, in a browser or a window.", RED,
         bubble(["I SEE IT ALL!"], 612, 366, 58, (440, 270)), "NODE + REACT", True, -2, "dots")

    powers()
    end()


if __name__ == "__main__":
    main()
