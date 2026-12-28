#!/usr/bin/env python3
"""Draws the shop panels of the profile README into assets/bazaar/.

    pip install fonttools uharfbuzz
    python3 scripts/render_svgs.py

All lettering becomes outlines, so the panels look the same on every machine.
Screenshots come from assets/shots/ and are embedded. Nothing depends on an
animation to become visible, because browsers pause SVGs that are off screen.
"""
import base64
import math
import random
from functools import lru_cache
from html import escape
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT, SHOTS = ROOT / "assets/bazaar", ROOT / "assets/shots"

NAVY, SLATE, INK, GREY, LINE, PAGE = "#141b2d", "#26324a", "#12161f", "#565d6b", "#d3d8de", "#eceff1"
AMBER, SUN, BUTTON, TEAL, GREEN, RED = "#ff9f1c", "#ffc83d", "#ffd21f", "#00707f", "#08774f", "#c62a1b"
CARD, CARD_SIDE, CARD_TOP, TAPE = "#d8a468", "#b98348", "#ecc592", "#f6e2bb"


class Face:
    def __init__(self, name):
        file = str(ROOT / "scripts/fonts" / name)
        self.tt = TTFont(file)
        self.glyphs, self.order = self.tt.getGlyphSet(), self.tt.getGlyphOrder()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(file)))
        self.upem = self.tt["head"].unitsPerEm

    @lru_cache(None)
    def shape(self, s):
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        return [(self.order[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

    def width(self, s, size):
        return sum(g[1] for g in self.shape(s)) * size / self.upem

    def __call__(self, s, x, y, size, fill=INK, anchor="start"):
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * self.width(s, size)
        k, pen = size / self.upem, SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for name, adv, dx, dy in self.shape(s):
            self.glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x + dx * k, y - dy * k)))
            x += adv * k
        return f'<path d="{pen.getCommands()}" fill="{fill}"/>'


regular, medium, bold = (Face(f"Hind-{n}.ttf") for n in ("Regular", "Medium", "Bold"))


def wrap(face, s, size, width):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and face.width(trial, size) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def para(face, s, x, y, size, width, lead, fill=INK, most=9):
    lines = wrap(face, s, size, width)
    assert len(lines) <= most, lines
    return "".join(face(t, x, y + i * lead, size, fill) for i, t in enumerate(lines)), y + lead * len(lines)


def runs(parts, x, y):
    """Pieces of text in a row: (face, text, size, colour)."""
    out = ""
    for face, s, size, fill in parts:
        out += face(s, x, y, size, fill)
        x += face.width(s, size)
    return out, x


# ------------------------------------------------------------ shapes and icons

def rect(x, y, w, h, fill="#fff", r=0, stroke=None, line=2, extra=""):
    s = f' stroke="{stroke}" stroke-width="{line}"' if stroke else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"{s}{extra}/>'


def stroke(d, color=INK, w=4, fill="none"):
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def at(body, x, y, s=1.0, turn=0, cls=None):
    r = f" rotate({turn})" if turn else ""
    inner = f'<g class="{cls}">{body}</g>' if cls else body
    return f'<g transform="translate({x:.1f} {y:.1f}){r} scale({s})">{inner}</g>'


def dot(x, y, r, fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def check(x, y, s=1.0, color="#fff", w=5):
    return stroke(f"M{x - 9 * s:.1f} {y + s:.1f}L{x - 2 * s:.1f} {y + 8 * s:.1f}L{x + 10 * s:.1f} {y - 8 * s:.1f}", color, w)


def cross(x, y, s=1.0, color="#fff", w=5):
    return stroke(f"M{x - 8 * s} {y - 8 * s}L{x + 8 * s} {y + 8 * s}M{x + 8 * s} {y - 8 * s}L{x - 8 * s} {y + 8 * s}", color, w)


def play(x, y, s=1.0, color=INK):
    return f'<path d="M{x - 7 * s} {y - 10 * s}L{x + 11 * s} {y}L{x - 7 * s} {y + 10 * s}Z" fill="{color}" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>'


def cart(color="#fff"):
    return stroke("M0 0H12L24 44H66L76 12H16", color, 6) + dot(32, 58, 6, color) + dot(60, 58, 6, color)


def pill(label, x, y, w, h=68, fill=BUTTON, color=INK, size=33, icon=None, edge=None):
    tw = medium.width(label, size)
    ix = x + w / 2 - tw / 2
    out = rect(x, y, w, h, fill, h / 2, edge, 2.5)
    if icon:
        ix += 18
        out += icon(ix - 24, y + h / 2, 1.0, color)
    return out + medium(label, ix, y + h / 2 + size * .33, size, color)


def flag(label, x, y, fill, size=29):
    w = bold.width(label, size) + 34
    return f'<path d="M{x} {y}H{x + w + 16:.1f}L{x + w:.1f} {y + 23}L{x + w + 16:.1f} {y + 46}H{x}Z" fill="{fill}"/>' + bold(label, x + 17, y + 33, size, "#fff")


def barcode(x, y, w, h, seed, color=INK):
    rnd, d, cx = random.Random(seed), "", x
    while cx < x + w - 5:
        bar = rnd.choice((2, 2, 3, 5))
        d += f"M{cx:.0f} {y}h{bar}v{h}h-{bar}Z"
        cx += bar + rnd.choice((2, 3, 4))
    return f'<path d="{d}" fill="{color}"/>'


def parcel(w, h, d=46, label=None, size=40, tape=True, seed=1, sub=None):
    """A cardboard box; (0, 0) is the bottom left corner of its front."""
    out = f'<path d="M0 {-h}L{d} {-h - d * .62:.0f}H{w + d}L{w} {-h}Z" fill="{CARD_TOP}"/><path d="M{w} {-h}L{w + d} {-h - d * .62:.0f}V{-d * .62:.0f}L{w} 0Z" fill="{CARD_SIDE}"/>'
    out += rect(0, -h, w, h, CARD)
    if tape:
        t = w * .16
        m = w / 2 - t / 2
        out += rect(m, -h, t, h * .3, TAPE) + f'<path d="M{m:.0f} {-h}l{d} {-d * .62:.0f}h{t:.0f}l{-d} {d * .62:.0f}Z" fill="#fff1d2"/>'
        out += "".join(f'<path d="M{m + 4:.0f} {-h + k:.0f}l{t - 8:.0f} -8" stroke="{AMBER}" stroke-width="3"/>' for k in range(14, int(h * .3) - 2, 12))
    if label:
        lw = min(w - 28, max(bold.width(label, size), medium.width(sub, 24) if sub else 0) + 36)
        lh = size * 1.5 + 30 + (28 if sub else 0)
        lx, ly = (w - lw) / 2, -h * .5 - lh * .32
        out += rect(lx, ly, lw, lh, "#fffdf8", 5) + bold(label, w / 2, ly + size * 1.04, size, INK, "middle")
        if sub:
            out += medium(sub, w / 2, ly + size * 1.04 + 30, 24, GREY, "middle")
        out += barcode(lx + 16, ly + lh - 26, lw - 32, 16, seed)
    return out


_n = iter(range(10 ** 6))


def picture(name, x, y, w, h, r=0, back="#f5f7f8", edge=None, keep="xMidYMid"):
    data = base64.b64encode((SHOTS / f"{name}.jpg").read_bytes()).decode()
    i = f"p{next(_n)}"
    return (rect(x, y, w, h, back, r) + f'<clipPath id="{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
            f'<image href="data:image/jpeg;base64,{data}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="{keep} slice" clip-path="url(#{i})"/>'
            + (rect(x, y, w, h, "none", r, edge, 2) if edge else ""))


def price(x, y, size=66, color=INK):
    """Everything in this shop costs the same."""
    a, b = size * .5, size
    out, x = runs([(medium, "₹", a, color)], x, y - size * .27)
    out2, x = runs([(bold, "0", b, color)], x + 1, y)
    out3, x = runs([(medium, "00", a, color)], x + 2, y - size * .27)
    return out + out2 + out3, x


CSS = """<style>
.blink{animation:blink 1.1s steps(1) infinite}
.drive{animation:drive 4s ease-in-out infinite}
.sway{animation:sway 5s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 0}
@keyframes blink{50%{opacity:0}}
@keyframes drive{0%,100%{transform:translateX(0)}50%{transform:translateX(22px)}}
@keyframes sway{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def save(name, w, h, title, body, r=16):
    t = escape(title, True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{t}"><title>{t}</title>{CSS}'
           f'<clipPath id="page"><rect width="{w}" height="{h}" rx="{r}"/></clipPath><g clip-path="url(#page)">{body}</g>'
           f'<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="{r - 1}" fill="none" stroke="{LINE}" stroke-width="3"/></svg>')
    (OUT / f"{name}.svg").write_text(svg)
    print(f"{name}.svg {len(svg) // 1024} KB")


# --------------------------------------------------------------- the shop front

def wordmark(x, y, size=50):
    out, x2 = runs([(bold, "Koshti", size, "#fff"), (bold, "Bazaar", size, AMBER)], x, y)
    w = x2 - x
    return out + stroke(f"M{x + 3} {y + 15}l{w * .1:.0f} 9l{w * .1:.0f} -9l{w * .1:.0f} 9l{w * .1:.0f} -9l{w * .1:.0f} 9l{w * .1:.0f} -9", AMBER, 4), x2


def toran(w, y):
    """A festival string of marigolds and mango leaves over the door."""
    out, step = "", 84
    for i in range(int(w / step) + 1):
        x = i * step
        out += stroke(f"M{x} {y}Q{x + step / 2} {y + 34} {x + step} {y}", "#8a4b08", 3)
        out += "".join(dot(round(x + step * t, 1), round(y + 68 * t * (1 - t), 1), 10, "#f26a1b" if k % 2 else "#fff3c4") for k, t in enumerate((.18, .34, .5, .66, .82)))
        leaf = "M0 0C16 14 14 42 0 60C-14 42 -16 14 0 0Z"
        out += at(f'<path d="{leaf}" fill="#2f7d3b"/>' + stroke("M0 6V52", "#1c5a28", 2), x, y + 2, 1, cls="sway")
    return out


def front():
    W, H = 1680, 900
    b = rect(0, 0, W, H, SUN)
    # the bar with the search box
    b += rect(0, 0, W, 116, NAVY)
    logo, x = wordmark(36, 68)
    b += logo + regular("Deliver to", x + 42, 50, 25, "#c3cad6") + bold("localhost", x + 42, 82, 31, "#fff")
    sx, sw = x + 202, 790
    b += rect(sx, 26, sw, 66, "#fff", 8) + f'<path d="M{sx + 8} 26H{sx + 82}V92H{sx + 8}Q{sx} 92 {sx} 84V34Q{sx} 26 {sx + 8} 26Z" fill="#e3e6ea"/>' + medium("All", sx + 24, 69, 28, GREY)
    q = "java spring boot developer"
    b += regular(q, sx + 104, 70, 34, INK) + rect(sx + 110 + regular.width(q, 34), 40, 3, 38, INK, extra=' class="blink"')
    b += f'<path d="M{sx + sw - 86} 26H{sx + sw - 8}Q{sx + sw} 26 {sx + sw} 34V84Q{sx + sw} 92 {sx + sw - 8} 92H{sx + sw - 86}Z" fill="{AMBER}"/>'
    b += f'<circle cx="{sx + sw - 48}" cy="55" r="14" fill="none" stroke="{INK}" stroke-width="5"/>' + stroke(f"M{sx + sw - 38} 66l13 13", INK, 6)
    b += at(cart(), W - 222, 32, .92) + dot(W - 150, 36, 21, AMBER) + bold("17", W - 150, 45, 27, INK, "middle") + bold("Cart", W - 128, 86, 32, "#fff")
    # departments
    b += rect(0, 116, W, 62, SLATE)
    b += stroke("M38 137H62M38 147H62M38 157H62", "#fff", 4)
    x = 76
    for s in ("All", "Deal of the day", "Backend", "Kafka", "Desktop", "Android", "Track your order"):
        b += medium(s, x, 157, 30, "#fff")
        x += medium.width(s, 30) + 44
    b += bold("Everything ₹0, all year", W - 40, 157, 30, SUN, "end")
    # the festival
    b += f'<path d="M0 640Q420 560 840 640T1680 620V900H0Z" fill="#ffb629"/>' + toran(W, 178)
    b += bold("The Great Backend Festival", 72, 352, 54, "#a3380c")
    b += bold("Himanshu", 66, 506, 168, INK) + bold("Koshti", 66, 656, 168, INK)
    b += bold("Senior Software Engineer @ IntraEdge", 72, 728, 47, INK)
    x = 72
    for s in ("Java & Spring Boot", "7+ years", "Scalable backends"):
        w = medium.width(s, 36) + 48
        b += rect(x, 768, w, 66, NAVY, 33) + medium(s, x + 24, 813, 36, "#fff")
        x += w + 18
    # the delivery
    b += f'<ellipse cx="1330" cy="846" rx="330" ry="22" fill="#a86a08" opacity=".35"/>'
    b += at(parcel(300, 210, 52, "Spring Boot", 42, seed=3), 1030, 844) + at(parcel(236, 178, 46, "Kafka", 46, seed=8), 1376, 844)
    b += at(parcel(250, 170, 48, "Java", 54, seed=5), 1110, 634 - 0) + at(parcel(186, 140, 40, "Postgres", 34, seed=11), 1400, 666)
    b += at(parcel(150, 104, 34, "React", 32, seed=2), 1182, 464, turn=-4)
    b += at(dot(0, 0, 84, RED) + bold("₹0", 0, 14, 82, "#fff", "middle") + medium("each", 0, 48, 32, "#fff", "middle"), 1514, 400, turn=9)
    save("front", W, H, "Koshti Bazaar. Himanshu Koshti, Senior Software Engineer at IntraEdge. Java and Spring Boot, 7+ years, scalable backends", b)


def shelf(name, title, note):
    W, H = 1680, 116
    b = rect(0, 0, W, H, "#fff") + rect(0, 0, 14, H, AMBER)
    b += bold(title, 48, 77, 58) + regular(note, 48 + bold.width(title, 58) + 34, 75, 38, TEAL)
    b += stroke(f"M{W - 66} 38l20 20l-20 20", TEAL, 6)
    save(name, W, H, f"{title}. {note}", b)


def product(name, title, text, claim, made, video=False):
    """A listing: picture, claim, name, price, delivery, buttons."""
    W, H = 824, 860
    b = rect(0, 0, W, H, "#fff") + picture(name, 24, 24, 776, 418, 8, edge="#e4e8ec") + flag(claim, 24, 46, "#b8480b")
    b += bold(title, 32, 512, 54, INK)
    body, _ = para(regular, text, 32, 560, 34, 760, 42, TEAL, 2)
    b += body
    p, x = price(32, 692)
    b += p + medium(made, W - 32, 690, 32, GREY, "end")
    d, _ = runs([(bold, "FREE delivery", 32, INK), (regular, " by git clone, in seconds", 32, INK)], 32, 742)
    b += d
    if video:
        b += pill("Open project", 28, 768, 440) + pill("Has a video", 484, 768, 312, fill="#fff", edge="#8a919e", icon=play)
    else:
        b += pill("Open project", 28, 768, 768)
    save(f"item-{name}", W, H, f"{title}: {text}", b)


def deal():
    W, H = 1680, 900
    b = rect(0, 0, W, H, "#fff") + rect(0, 0, W, 84, RED) + bold("Deal of the day", 40, 59, 50, "#fff")
    b += medium("Ends when Java does", W - 40, 57, 36, "#fff", "end")
    for i, n in enumerate(("depguard", "depguard-list", "depguard-fix", "depguard-search")):
        y = 124 + i * 122
        b += picture(n, 40, y, 144, 104, 8, edge=AMBER if i == 0 else LINE) + (rect(40, y, 144, 104, "none", 8, AMBER, 6) if i == 0 else "")
    b += picture("depguard", 208, 124, 850, 470, 10, edge=LINE, keep="xMinYMid")
    x = 1098
    b += bold("DepGuard", x, 184, 88) + regular("Pest control for your dependencies", x, 236, 36, TEAL)
    b += rect(x, 260, 542, 2, LINE)
    d, dx = runs([(regular, "-60%", 78, RED), (bold, "  29", 88, INK)], x, 350)
    b += d + medium("vulnerabilities", dx + 14, 350, 36, INK)
    was = "Was: 72"
    b += regular(was, x, 396, 34, GREY) + stroke(f"M{x + regular.width('Was: ', 34):.0f} 385h{regular.width('72', 34):.0f}", GREY, 3)
    b += regular("in the demo project", x + regular.width(was, 34) + 18, 396, 30, GREY)
    for i, s in enumerate(("Paste a pom.xml or a Gradle build", "Every jar it brings in, on one map", "Known vulnerabilities for each jar", "One button: Fix everything")):
        b += dot(x + 12, 446 + i * 48, 6, INK) + regular(s, x + 34, 458 + i * 48, 35)
    b += rect(40, 640, W - 80, 2, LINE)
    p, _ = price(40, 742, 92)
    b += p + medium("Java + React", 226, 706, 34, GREY)
    d, _ = runs([(bold, "FREE delivery", 34, INK), (regular, " by git clone, in seconds", 34, INK)], 226, 748)
    b += d + medium("In stock. It is software.", 40, 826, 38, GREEN)
    b += pill("Open project", 900, 690, 740, 78, size=38) + pill("Has a video", 900, 784, 740, 78, "#ffab3d", size=38, icon=play)
    save("deal-depguard", W, H, "Deal of the day. DepGuard: paste a pom.xml or a Gradle build and see every jar it brings in, with the known vulnerabilities, "
         "then press Fix everything. 72 vulnerabilities down to 29 in the demo project", b)


def spotlight():
    W, H = 1680, 860
    b = rect(0, 0, W, H, "#0d0f14") + picture("pixflow", 0, 0, 1130, 860, 0, "#0d0f14")
    b += f'<linearGradient id="fade"><stop offset="0" stop-color="#0d0f14" stop-opacity="0"/><stop offset="1" stop-color="#0d0f14"/></linearGradient><rect x="830" width="302" height="{H}" fill="url(#fade)"/>'
    x = 1090
    b += flag("#1 of 1 in Liquids", 0, 40, "#b8480b", 36)
    b += bold("Pixflow", x, 206, 128, "#fff")
    t, y = para(regular, "Ink in water, without the cleaning up. Move the pointer and pixels swirl after it.", x, 272, 40, 550, 50, "#8fe0ea", 3)
    b += t
    for i, s in enumerate(("A real fluid simulation", "Up to two million pixels", "Runs on the graphics card", "Gravity switch included")):
        b += check(x + 14, y + 26 + i * 52, .9, SUN, 5) + regular(s, x + 44, y + 40 + i * 52, 37, "#fff")
    p, px = price(x, 742, 84, "#fff")
    b += p + medium("C++ and Qt", W - 44, 738, 34, "#aab2c0", "end")
    b += pill("Open project", x, 768, 546, 66, size=36)
    save("spotlight-pixflow", W, H, "Pixflow: ink in water, without the cleaning up. A real fluid simulation, up to two million pixels on the graphics card", b)


# --------------------------------------------------------------- order tracking

STEPS = (("Ordered", "Hawkeye"), ("Checked", "EDS"), ("Cleared", "ERS"), ("Delivered", "Falcon"))


def van():
    return (rect(0, -78, 104, 62, AMBER, 6) + f'<path d="M108 -60H138L156 -38V-16H108Z" fill="{NAVY}"/><path d="M116 -53H134L146 -38H116Z" fill="#bfe6ef"/>'
            + bold("KB", 52, -34, 38, INK, "middle") + "".join(dot(x, -12, 14, INK) + dot(x, -12, 6, "#c9ced6") for x in (28, 128)))


def tracking():
    W, H = 1680, 330
    b = rect(0, 0, W, H, "#fff") + rect(0, 0, 14, H, GREEN) + bold("Track your order", 48, 80, 58)
    b += regular("1 card swipe, 4 stops", 48 + bold.width("Track your order", 58) + 34, 78, 38, TEAL)
    xs, y = (170, 610, 1050, 1490), 196
    b += rect(xs[0], y - 7, xs[3] - xs[0], 14, GREEN, 7)
    for x, (s, who) in zip(xs, STEPS):
        b += dot(x, y, 28, GREEN) + check(x, y, 1.15, "#fff", 6) + bold(s, x, y + 74, 42, INK, "middle") + regular(who, x, y + 112, 34, TEAL, "middle")
    b += at(van(), 1210, y - 6, 1.05, cls="drive")
    save("tracking", W, H, "Track your order: one card swipe, ordered in Hawkeye, checked by EDS, cleared by ERS, delivered by Falcon", b)


def stop(name, step, text, art, back):
    W, H = 824, 720
    state, who = STEPS[step]
    b = rect(0, 0, W, H, "#fff")
    for i in range(4):
        b += rect(32 + i * 193, 32, 181, 12, GREEN if i <= step else "#dfe4e8", 6)
    b += bold(state, 32, 112, 60, GREEN) + regular(f"by {who}", 32 + bold.width(state, 60) + 18, 110, 38, TEAL)
    b += rect(24, 142, 776, 432, back, 10) + f'<clipPath id="art"><rect x="24" y="142" width="776" height="432" rx="10"/></clipPath><g clip-path="url(#art)">{art}</g>'
    t, _ = para(regular, text, 32, 630, 35, 760, 45, INK, 2)
    save(f"stop-{name}", W, H, f"{state} by {who}: {text}", b + t)


def belt(y, label=""):
    rollers = "".join(dot(x, y + 32, 17, "#8b94a3") + dot(x, y + 32, 6, "#dfe4e8") for x in range(48, 800, 58))
    return rect(24, y, 776, 64, "#3a455a") + rollers + rect(24, y - 14, 776, 18, "#5b667b", 4) + (bold(label, 412, y + 116, 46, "#5b667b", "middle") if label else "")


def bank_card(color=TEAL):
    return (rect(0, 0, 210, 132, color, 14) + rect(0, 22, 210, 22, INK) + rect(18, 58, 34, 26, SUN, 5)
            + "".join(dot(24 + g * 42 + k * 9, 106, 3.6, "#fff") for g in range(3) for k in range(4)) + medium("4242", 150, 114, 24, "#fff"))


def stops():
    art = belt(436, "Kafka")
    for i, (x, s) in enumerate(((62, "₹420"), (318, "₹99"), (574, "₹1,250"))):
        art += at(parcel(172, 128, 32, s, 38, seed=20 + i), x, 422)
    art += at(bank_card(), 470, 160, .82, 10) + at(bank_card("#7a3fb0"), 150, 178, .74, -8)
    art += "".join(stroke(f"M{x} {y}v26m-9 -10l9 10l9 -10", GREY, 5) for x, y in ((226, 288), (556, 284)))
    stop("ordered", 0, "Someone swipes a card. Hawkeye puts the event on the Kafka belt and lets you watch it move.", art, "#e6f1f3")

    art = belt(436) + rect(300, 188, 224, 246, NAVY, 14) + rect(336, 262, 152, 172, "#e9f3ea") + bold("SCAN", 412, 238, 42, SUN, "middle")
    art += stroke("M340 330H484", RED, 5) + at(parcel(116, 88, 22, "OK?", 32, seed=4), 354, 422)
    art += at(parcel(132, 100, 26, "OK", 38, seed=6), 586, 422) + dot(740, 330, 30, GREEN) + check(740, 330, 1.3, "#fff", 7)
    for i, s in enumerate(("duplicate", "expired", "over limit")):
        w = bold.width(s, 34) + 74
        art += rect(50, 186 + i * 72, w, 54, "#fff", 8, RED, 4) + cross(76, 213 + i * 72, .9, RED, 6) + bold(s, 98, 224 + i * 72, 34, RED)
    stop("checked", 1, "EDS checks the number, duplicates, expiry and limits. Damaged swipes never leave the shop.", art, "#e9f3ea")

    art = rect(92, 168, 640, 380, "#fff", 8, LINE, 3) + rect(92, 168, 640, 66, SLATE, 8) + bold("Customs declaration", 118, 214, 40, "#fff")
    for i, (s, ok) in enumerate((("amount", True), ("merchant", True), ("card number", False))):
        y = 300 + i * 80
        art += medium(s, 122, y, 42, INK if ok else GREY) + dot(420, y - 14, 24, GREEN if ok else RED) + (check if ok else cross)(420, y - 14, 1.0, "#fff", 6)
        art += medium("goes through" if ok else "stays here", 460, y, 36, GREEN if ok else RED) + (rect(118, y + 26, 588, 2, LINE) if i < 2 else "")
    art += at(rect(-118, -42, 236, 84, "none", 10, "#1f5fbf", 7) + bold("CLEARED", 0, 19, 54, "#1f5fbf", "middle"), 604, 510, .7, turn=-6)
    stop("cleared", 2, "An app declares the fields it wants. ERS lets the approved ones through and nothing else.", art, "#e8edf6")

    art = rect(24, 540, 776, 40, "#c9b28c") + rect(76, 176, 236, 366, "#8a3b1e", 8) + rect(98, 198, 192, 344, "#b4532c", 4)
    art += "".join(rect(x, y, 78, 118, "#9c4524", 4) for x in (112, 198) for y in (216, 356)) + dot(276, 352, 9, SUN)
    art += at(parcel(164, 116, 34, "₹420", 36, seed=31), 232, 556)
    edge = "".join(f"L{768 - 25.5 * k:.1f} {534 if k % 2 else 516}" for k in range(1, 13))
    art += f'<path d="M462 162H768V516{edge}Z" fill="#fff" stroke="{LINE}" stroke-width="3"/>'
    art += bold("Spent on", 490, 216, 42, INK)
    for i, (s, v, c) in enumerate((("Dining", 19.8, "#2a7de1"), ("Electronics", 10.2, "#f4752f"), ("Apparel", 10.1, "#0fb58d"), ("Grocery", 10.1, "#0a8a1f"))):
        y = 262 + i * 64
        art += medium(s, 490, y, 31, GREY) + bold(f"{v}%", 742, y, 31, INK, "end") + rect(490, y + 10, 252, 14, "#e8ecef", 7) + rect(490, y + 10, 252 * v / 20, 14, c, 7)
    stop("delivered", 3, "Falcon hides the card number and writes the bill: spending by category, card and merchant.", art, "#f7ecdc")


# ------------------------------------------------------------- details and exit

def details():
    W, H = 1680, 760
    b = rect(0, 0, W, H, "#fff") + bold("Technical details", 44, 84, 58)
    rows = (("Backend", "Java, Spring Boot, Node.js, Express"), ("Data", "PostgreSQL, Kafka, Flyway"), ("Frontend", "React, TypeScript, Vite"),
            ("Security", "OAuth 2.1, OpenID Connect"), ("Native", "C++, Qt Quick, Android"), ("Delivery", "Docker, Jenkins, Nexus, GitHub Actions"))
    for i, (k, v) in enumerate(rows):
        y = 124 + i * 98
        b += rect(44, y, 300, 98, "#eef1f3") + rect(44, y + 97, 960, 2, LINE) + bold(k, 66, y + 62, 37) + regular(v, 370, y + 62, 37)
    b += rect(44, 122, 960, 2, LINE) + rect(1052, 40, 2, H - 80, LINE)
    b += bold("Often used together", 1096, 84, 50)
    for i, (s, seed) in enumerate((("Java", 5), ("Spring Boot", 3), ("PostgreSQL", 9))):
        y = 262 + i * 164
        b += at(parcel(330, 124, 34, s, 37, tape=False, seed=seed), 1112, y)
        if i < 2:
            b += stroke(f"M1524 {y + 20}h40m-20 -20v40", GREY, 7)
    d, x = runs([(regular, "Total for all three: ", 36, INK)], 1096, 658)
    p, _ = price(x, 662, 56, RED)
    b += d + p + pill("Add all 3 to a pom.xml", 1096, 682, 540, 58, size=32)
    save("details", W, H, "Technical details. " + "; ".join(f"{k}: {v}" for k, v in rows), b)


def leave():
    W, H = 1680, 330
    b = rect(0, 0, W, H, NAVY) + rect(0, 0, W, 72, "#3a4760") + medium("Back to top", W / 2, 49, 34, "#fff", "middle")
    logo, _ = wordmark(60, 160, 64)
    b += logo + regular("Thank you for looking around.", 60, 238, 38, "#dfe4ec")
    cols = (("Delivery", "git clone", 640), ("Returns", "git revert", 890), ("Gift wrap", "git stash", 1140), ("Complaints", "open an issue", 1390))
    for head, line, x in cols:
        b += bold(head, x, 146, 36, "#fff") + regular(line, x, 194, 35, "#aeb8c8")
    b += regular("A pretend shop, made for fun. Not part of Amazon, and nothing here is for sale.", 60, 296, 31, "#aeb8c8")
    save("leave", W, H, "Delivery: git clone. Returns: git revert. Gift wrap: git stash. Complaints: open an issue. A pretend shop, made for fun; not part of Amazon", b)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    front()
    deal()
    shelf("shelf-backend", "Fresh in Backend", "Things other apps can't live without")
    product("heimdall", "Heimdall", "One login for every app, OpenID Connect, asks consent for each scope, horn not included", "#1 of 1 in Logins", "Java + React", True)
    product("vault-manager", "Vault Manager", "Airtight jar for secrets, encrypted, write-only, with a lid no admin can open", "#1 of 1 in Secrets", "Java + React", True)
    product("pgaas", "PGaas", "Postgres database made to order for each app, with a window to watch it work", "#1 of 1 in Databases", "Java + React", True)
    product("hawkeye", "Hawkeye", "Binoculars for Kafka, follows each record from producer to consumer, live", "#1 of 1 in Kafka", "Java + React", True)
    product("rpaas", "RPaaS", "Release planner with a rollback pocket, a proof sleeve and two approval slots", "#1 of 1 in Releases", "Node + React", True)
    product("bifrost", "Bifrost", "Universal remote for all of the above, shows the version and state of every app", "#1 of 1 in Portals", "Java + React", True)
    tracking()
    stops()
    shelf("shelf-hobby", "Toys and Hobbies", "Made for fun, for Linux and Android")
    spotlight()
    product("pro10", "Pro10 Camera", "Five one-tap filters for your Android phone, works offline, photos stay with you", "#1 of 1 in Cameras", "Android")
    product("doomlauncher", "DoomLauncher", "Home screen of big, bright tiles for Android, Windows 8 flavour, drag to rearrange", "#1 of 1 in Tiles", "Android")
    product("gittree", "Gittree", "Family tree for your commits, click one to see who did it, when and why", "#1 of 1 in Trees", "C++ and Qt")
    product("docktree", "Docktree", "Kitchen scale for Docker containers, shows at a glance who ate the memory", "#1 of 1 in Scales", "C++ and Qt")
    product("resource-monitor", "Resource Monitor", "Fitness tracker for your machine: CPU, memory, GPUs, disks and network", "#1 of 1 in Fitness", "QML + Python")
    product("vision", "Vision", "Shop window for Docker: logs, stats, images and volumes, in a browser or on its own", "#1 of 1 in Windows", "Node + React", True)
    details()
    leave()


if __name__ == "__main__":
    main()
