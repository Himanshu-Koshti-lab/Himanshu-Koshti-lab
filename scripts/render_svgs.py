#!/usr/bin/env python3
"""Draws the farm panels of the profile README into assets/farm/.

    pip install fonttools uharfbuzz
    python3 scripts/render_svgs.py

The pictures come from warli.py. All lettering becomes outlines, so the panels
look the same on every machine, Hindi included. Screenshots come from
assets/shots/ and are embedded. Nothing depends on an animation to become
visible, because browsers pause SVGs that are off screen.
"""
import base64
import math
import random
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

import warli as w
from warli import at

ROOT = Path(__file__).resolve().parent.parent
OUT, SHOTS = ROOT / "assets/farm", ROOT / "assets/shots"

RICE, GOLD, NIGHT = "#fff6e4", "#ffc549", "#2b1710"
GERU, MUD, LEAF, INDIGO, OCHRE, PLUM = "#9c3a20", "#6d3b24", "#4c5f27", "#2b4a70", "#97590f", "#6d2c48"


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

    def draw(self, s, x, y, size, fill=RICE, anchor="start", extra=""):
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * self.width(s, size)
        k, pen = size / self.upem, SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for name, adv, dx, dy in self.shape(s):
            self.glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x + dx * k, y - dy * k)))
            x += adv * k
        return f'<path d="{pen.getCommands()}" fill="{fill}"{extra}/>'


SIGN, SAY = Face("YatraOne-Regular.ttf"), Face("Mukta-SemiBold.ttf")
sign, say = SIGN.draw, SAY.draw


def fit(face, s, size, width):
    return min(size, size * width / face.width(s, size))


def wrap(s, size, width):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and SAY.width(trial, size) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def painted(s, x, y, size, fill=RICE, anchor="start", wall=GERU):
    """A big painted word: a dark edge lifts it off the wall."""
    d = max(3, size * .035)
    edge = f' stroke="{NIGHT}" stroke-width="{size * .05:.1f}" stroke-linejoin="round" opacity=".55"'
    return sign(s, x + d, y + d, size, NIGHT, anchor, edge) + sign(s, x, y, size, fill, anchor)


# ------------------------------------------------------------------- the wall

def plaster(width, height, color, seed=1):
    """A mud wall: broad strokes of the hand and bits of straw."""
    rnd = random.Random(seed)
    out = f'<rect width="{width}" height="{height}" fill="{color}"/>'
    for shade, op, count, size in (("#000", .07, 26, 210), ("#fff", .05, 26, 190)):
        d = ""
        for _ in range(int(count * width * height / 9e5) + 6):
            x, y, r = rnd.uniform(-60, width), rnd.uniform(-20, height), rnd.uniform(.5, 1) * size
            d += f"M{x:.0f} {y:.0f}q{r / 2:.0f} {rnd.uniform(-60, -20):.0f} {r:.0f} {rnd.uniform(-12, 12):.0f}"
        out += f'<path d="{d}" fill="none" stroke="{shade}" stroke-width="26" stroke-linecap="round" opacity="{op}"/>'
    straw = "".join(f"M{rnd.uniform(0, width):.0f} {rnd.uniform(0, height):.0f}l{rnd.uniform(-12, 12):.0f} {rnd.uniform(-9, 9):.0f}"
                    for _ in range(int(width * height / 5200)))
    return out + f'<path d="{straw}" stroke="{GOLD}" stroke-width="2" stroke-linecap="round" opacity=".28"/>'


def border(width, height, pitch=26, inset=12, sides="tblr"):
    """The painted edge of a wall picture: a line, a row of triangles, dots."""
    d, dots = "", ""
    nx, ny = round((width - 2 * inset) / pitch), round((height - 2 * inset) / pitch)
    px, py, t = (width - 2 * inset) / nx, (height - 2 * inset) / ny, pitch * .62
    for i in range(nx):
        x = inset + i * px
        if "t" in sides:
            d += f"M{x + 3:.1f} {inset}H{x + px - 3:.1f}L{x + px / 2:.1f} {inset + t:.1f}Z"
        if "b" in sides:
            d += f"M{x + 3:.1f} {height - inset}H{x + px - 3:.1f}L{x + px / 2:.1f} {height - inset - t:.1f}Z"
    for i in range(ny):
        y = inset + i * py
        if "l" in sides:
            d += f"M{inset} {y + 3:.1f}V{y + py - 3:.1f}L{inset + t:.1f} {y + py / 2:.1f}Z"
        if "r" in sides:
            d += f"M{width - inset} {y + 3:.1f}V{y + py - 3:.1f}L{width - inset - t:.1f} {y + py / 2:.1f}Z"
    return (f'<rect x="{inset - 5}" y="{inset - 5}" width="{width - 2 * inset + 10}" height="{height - 2 * inset + 10}" fill="none" '
            f'stroke="{RICE}" stroke-width="3"/><path d="{d}" fill="{RICE}"/>')


def ground(x0, x1, y, rows=3, seed=2):
    """Furrows: broken lines that open up towards the viewer."""
    rnd, d = random.Random(seed), ""
    for r in range(rows):
        x, yy = x0, y + 4 + r * r * 5 + r * 9
        while x < x1:
            run = rnd.uniform(26, 90)
            d += f"M{x:.0f} {yy + rnd.uniform(-1.5, 1.5):.1f}H{min(x + run, x1):.0f}"
            x += run + rnd.uniform(10, 24)
    return w.line([(x0, y), (x1, y)], 4) + f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" opacity=".6"/>'


_n = iter(range(10 ** 6))


def shot(name, x, y, width, height):
    data = base64.b64encode((SHOTS / f"{name}.jpg").read_bytes()).decode()
    i = f"s{next(_n)}"
    return (f'<rect x="{x - 14}" y="{y - 14}" width="{width + 28}" height="{height + 28}" fill="none" stroke="{RICE}" stroke-width="3"/>'
            f'<rect x="{x - 7}" y="{y - 7}" width="{width + 14}" height="{height + 14}" fill="{RICE}"/>'
            f'<clipPath id="{i}"><rect x="{x}" y="{y}" width="{width}" height="{height}"/></clipPath>'
            f'<image href="data:image/jpeg;base64,{data}" x="{x}" y="{y}" width="{width}" height="{height}" '
            f'preserveAspectRatio="xMidYMid slice" clip-path="url(#{i})"/>')


CSS = """<style>
.turn{animation:turn 120s linear infinite}
.bob{animation:bob 1.6s ease-in-out infinite}
.sway{animation:sway 5s ease-in-out infinite}
.drift{animation:drift 3s ease-in-out infinite}
.glide{animation:glide 9s ease-in-out infinite}
@keyframes turn{to{transform:rotate(360deg)}}
@keyframes bob{50%{transform:translateY(-2.5px)}}
@keyframes sway{0%,100%{transform:rotate(-1.6deg)}50%{transform:rotate(1.6deg)}}
@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(-5px,-4px)}}
@keyframes glide{0%,100%{transform:translate(0,0)}50%{transform:translate(18px,-8px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def save(name, width, height, title, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{title}" color="{RICE}">'
           f'<title>{title}</title>{CSS}<clipPath id="wall"><rect width="{width}" height="{height}" rx="10"/></clipPath>'
           f'<g clip-path="url(#wall)">{body}</g></svg>')
    (OUT / f"{name}.svg").write_text(svg)
    print(f"{name}.svg {len(svg) // 1024} KB")


# ------------------------------------------------------------------ the panels

def cover():
    W, H = 1680, 940
    b = plaster(W, H, GERU, 4)
    b += at(w.sun(104, 32), 1436, 226, 1.1, color=GOLD)
    b += sign("कोड का किसान", 92, 142, 78, GOLD)
    b += painted("HIMANSHU", 84, 334, 206) + painted("KOSHTI", 84, 516, 206)
    x = 92 + SIGN.width("KOSHTI", 206) + 60
    b += say("Senior Software Engineer", x, 456, 50) + say("@ IntraEdge", x, 514, 50)
    b += sign("7+ years in the field", x, 584, 54, GOLD)
    for x, y, s in ((1130, 112, 1.5), (1196, 146, 1.1), (1066, 150, 1)):
        b += at(w.bird(), x, y, s, cls="glide")
    y = 800
    b += at(w.tree(250, 4), 158, y, .92, cls="sway")
    b += at(w.team(), 520, y, 1.28, cls="bob")
    b += "".join(at(w.person("carry", "", w.pot(0, -108, 10) + w.pot(0, -128, 7)), 760 + i * 82, y, 1.24) for i in range(3))
    b += at(w.tractor(), 1108, y, 1.34) + at(w.hut(130, 64), 1330, y, 1.16) + at(w.tree(240, 9), 1476, y, .8, cls="sway")
    b += at(w.person("point", "bun"), 1584, y, 1.2, flip=True)
    b += ground(30, W - 30, y, 3) + w.row(w.wheat(58, 6), 56, W - 52, H - 22, 26, 1.08)
    b += border(W, H, 30, 13, "tlr")
    save("cover", W, H, "Himanshu Koshti, Senior Software Engineer at IntraEdge, 7+ years in the field", b)


def banner(name, hindi, title, note, color, art):
    W, H = 1680, 210
    b = plaster(W, H, color, len(name)) + sign(hindi, 62, 152, 90, GOLD)
    x = 62 + SIGN.width(hindi, 90) + 40
    b += painted(title, x, 152, 90) + say(note, W - 62, 72, 40, RICE, "end")
    b += art + border(W, H, 28, 12, "tb")
    save(name, W, H, f"{title}: {note}", b)


def caption(b, lines, y, x=48, size=33, lead=42):
    return b + "".join(say(s, x, y + i * lead, size) for i, s in enumerate(lines))


def card(name, title, text, color, art, made, video=False, crop=None, flip=False, soil=392):
    """A project as a wall picture: screenshot, painting, name, two lines, crop."""
    W, H = 824, 640
    b = plaster(W, H, color, sum(map(ord, name)))
    sx, ax = (274, 144) if flip else (50, 680)
    b += shot(name, sx, 52, 500, 269) + (ground(ax - 108, ax + 108, soil, 1 if soil < 392 else 2, 5) if soil else "")
    b += at(art[0], ax + art[2], 392 + art[3], art[1])
    b += say(made + ("  ·  video inside" if video else ""), sx - 12 if not flip else sx + 512, 368, 28, GOLD, "start" if not flip else "end")
    size = fit(SIGN, title, 84, 500 if not flip else 520)
    b += painted(title, 40 if not flip else sx + 512, 446, size, RICE, "start" if not flip else "end")
    lines = wrap(text, 33, 736)
    assert len(lines) <= 2, (name, lines)
    b += "".join(say(s, sx + 512 if flip else 48, 502 + i * 42, 33, RICE, "end" if flip else "start") for i, s in enumerate(lines))
    b += w.row(crop or w.paddy(), 34, W - 30, H - 14, 25, .92, seed=len(name)) + border(W, H, 26, 11, "tlr")
    save(f"card-{name}", W, H, f"{title}: {text}", b)


def splash(name, title, text, color, art, made, video, brag, right=True):
    W, H = 1680, 860
    b = plaster(W, H, color, 9) + shot(name, 640 if right else 60, 62, 980, 430)
    b += art
    b += painted(title, 60, 664, 160) + sign(brag, 84 + SIGN.width(title, 160) + 26, 660, 62, GOLD)
    b += say(made + ("  ·  video inside" if video else ""), W - 66, 574, 40, GOLD, "end")
    lines = wrap(text, 46, 1540)
    assert len(lines) <= 2, (name, lines)
    b = caption(b, lines, 752, 66, 46, 54) + border(W, H, 30, 13)
    save(f"splash-{name}", W, H, f"{title}: {text}", b)


def scene(name, step, hindi, title, who, text, color, art):
    W, H = 824, 640
    b = plaster(W, H, color, len(text)) + art + ground(20, W - 20, 446, 2, 7)
    x = 46
    b += sign(f"{step}. {title}", x, 104, 76) + sign(hindi, x + SIGN.width(f"{step}. {title}", 76) + 26, 104, 60, GOLD)
    b += sign(who, W - 48, 100, 46, GOLD, "end")
    lines = wrap(text, 33, 736)
    assert len(lines) <= 2, (name, lines)
    b = caption(b, lines, 536) + border(W, H, 26, 11)
    save(f"scene-{name}", W, H, f"{step}. {title}, {who}: {text}", b)


def tag(s, x, y, size=30, fill=NIGHT, back=RICE, anchor="middle"):
    tw = SAY.width(s, size) + 26
    x0 = x - tw * {"start": 0, "middle": .5, "end": 1}[anchor]
    return f'<rect x="{x0:.0f}" y="{y - size:.0f}" width="{tw:.0f}" height="{size * 1.42:.0f}" rx="5" fill="{back}"/>' + say(s, x0 + 13, y + 1, size, fill)


def market():
    y = 446
    seeds, rnd = "", random.Random(8)
    for i in range(13):
        t = (i + 1) / 13
        x, yy = 292 + t * 236 + rnd.uniform(-12, 12), 246 + 168 * t * t + (-34 if i % 2 else 26) * (.3 + t * .5) + rnd.uniform(-8, 8)
        seeds += (f'<g transform="translate({x:.0f} {yy:.0f}) rotate({rnd.uniform(-50, 50):.0f})"><rect x="-15" y="-10" width="30" height="20" rx="4" fill="{GOLD}"/>'
                  f'<rect x="-15" y="-5" width="30" height="5" fill="{NIGHT}"/></g>')
    scene("sow", 1, "बुवाई", "Sow", "Hawkeye", "A card is swiped. Hawkeye sows the event into Kafka and watches where it lands.", OCHRE,
          at(w.person("sow", "turban", at(w.basket(), -4, -44, .8)), 170, y, 2.5) + seeds
          + at(w.person("sow", "bun", at(w.basket(), -4, -44, .8)), 610, y, 1.5) + at(w.hawk(), 660, 210, .8, cls="glide")
          + "".join(at(w.paddy(20 + i * 3), 360 + i * 30, y, 1) for i in range(6)))

    weed = "".join(w.path(f"M0 0Q{x * .4} -26 {x} {-46 + abs(x) * .4}l{-4 if x > 0 else 4} -10M{x} {-46 + abs(x) * .4}l{9 if x > 0 else -9} -5", 3.4) for x in (-26, -12, 0, 12, 26))
    scene("weed", 2, "निराई", "Weed", "EDS", "EDS pulls the weeds: wrong numbers, duplicates, expired cards, broken limits.", LEAF,
          w.row(w.wheat(110, 8), 56, 180, y, 34, 1.1) + at(w.person("bend", "turban", tool=w.hoe()), 262, y, 2.3)
          + "".join(at(weed, x, y, 1.25, color=GOLD) for x in (488, 602, 712))
          + tag("expired", 488, 352, 30, NIGHT, GOLD) + tag("duplicate", 602, 296, 30, NIGHT, GOLD) + tag("over limit", 704, 352, 30, NIGHT, GOLD)
          + "".join(w.line([(a, 362), (a, 380)], 2.4) for a in (488, 712)) + w.line([(602, 308), (602, 380)], 2.4))

    post = lambda x: w.line([(x, y), (x, y - 190)], 9) + w.shape([(x - 14, y - 190), (x + 14, y - 190), (x, y - 214)])
    scene("gate", 3, "फाटक", "Gate", "ERS", "ERS keeps the gate. An app leaves with the approved fields and nothing else.", INDIGO,
          at(w.fence(0, 240, 84), 30, y) + at(w.fence(0, 90, 84), 704, y) + post(300) + post(470)
          + at(w.person("staff", "turban", w.line([(32, -122), (32, -30)], 3.4)), 384, y, 2.1)
          + at(w.person("carry", "bun", w.pot(0, -112, 11)), 560, y, 1.9, flip=True) + at(w.person("carry", "bun", w.pot(0, -112, 11)), 672, y, 1.9, flip=True)
          + tag("amount", 540, 178, 30) + tag("merchant", 696, 178, 30)
          + at(w.person("stand", ""), 136, y - 4, 1.8) + tag("card number", 140, 236, 30, NIGHT, GOLD))

    beam, (lx, ly), (rx, ry) = w.scales(10)
    sc, cx = .88, 430
    scene("weigh", 4, "तौल", "Weigh", "Falcon", "Falcon weighs the harvest: spending by category, by card and by merchant.", GERU,
          at(beam, cx, y, sc) + at(w.heap(70, 26), cx + lx * sc, y + ly * sc, .95, color=GOLD) + at(w.heap(118, 66), cx + rx * sc, y + ry * sc, .95, color=GOLD)
          + tag("travel", cx + lx * sc, y + ly * sc + 60, 28) + tag("dining", cx + rx * sc, y + ry * sc + 60, 28)
          + at(w.person("point"), 130, y, 2.0) + at(w.person("stand", "bun"), 724, y, 2.0, flip=True)
          + at(w.basket(), 210, y, 1.6) + at(w.heap(40, 18), 210, y - 32, 1, color=GOLD))


def shed():
    W, H = 1680, 780
    b = plaster(W, H, MUD, 6) + sign("औज़ार", 66, 150, 112, GOLD)
    b += painted("The toolshed", 66 + SIGN.width("औज़ार", 112) + 44, 150, 112)
    sickle = w.path("M0 0L-14 34M0 0C-26 -52 24 -104 74 -66C36 -78 6 -44 14 -6Z", 5)
    spade = w.line([(0, 40), (0, -40)], 6) + w.shape([(-20, -40), (20, -40), (16, -84), (0, -98), (-16, -84)]) + w.line([(-12, 40), (12, 40)], 6)
    lamp = w.path("M-22 30H22L16 -6H-16ZM-12 -6V-46H12V-6M-14 -46H14M-18 -46C-18 -88 18 -88 18 -46", 5) + w.shape([(-5, -12), (5, -12), (0, -34)])
    lock = w.path("M-28 -30H28V30H-28ZM-18 -30C-18 -80 18 -80 18 -30", 6) + w.dot(0, -4, 7) + w.line([(0, 0), (0, 16)], 5)
    jar = w.pot(0, 0, 36) + w.line([(-26, -44), (26, -44)], 7)
    cart = w.ring(0, 14, 28, 6) + "".join(w.line([(0, 14), (26 * math.cos(k * math.pi / 4), 14 + 26 * math.sin(k * math.pi / 4))], 3) for k in range(8)) \
        + w.path("M-58 -22H50L38 -54H-48ZM50 -22L78 -30", 5)
    groups = [("Backend", "Java, Spring Boot, Node.js, Express", spade), ("Data", "PostgreSQL, Kafka, Flyway", jar), ("Frontend", "React, TypeScript, Vite", sickle),
              ("Security", "OAuth 2.1, OpenID Connect", lock), ("Native", "C++, Qt Quick, Android", lamp), ("Delivery", "Docker, Jenkins, Nexus, GitHub Actions", cart)]
    for i, (head, line, tool) in enumerate(groups):
        x, y = 66 + (i % 3) * 524, 218 + (i // 3) * 264
        b += f'<rect x="{x}" y="{y}" width="500" height="238" rx="6" fill="{NIGHT}" opacity=".32"/>' + at(tool, x + 82, y + 124, .98, color=GOLD, turn=180 if tool is spade else 0)
        b += sign(head, x + 172, y + 78, fit(SIGN, head, 52, 310), RICE)
        b += "".join(say(s, x + 172, y + 126 + n * 43, 37) for n, s in enumerate(wrap(line, 37, 312)))
    b += border(W, H, 30, 13)
    save("toolshed", W, H, "The toolshed. " + "; ".join(f"{a}: {t}" for a, t, _ in groups), b)


def home():
    W, H = 1680, 320
    y = 262
    b = plaster(W, H, PLUM, 3) + at(w.sun(74, 28), 1330, y, 1, color=GOLD)
    b += f'<rect y="{y}" width="{W}" height="{H - y}" fill="#572238"/>'
    b += "".join(at(x, X, y, s, cls=c) for x, X, s, c in ((w.team(), 1120, .92, "bob"), (w.hut(130, 64), 1560, .9, None), (w.tree(200, 6), 1462, .62, "sway")))
    b += painted("Back in the field tomorrow", 60, 130, 88) + sign("कल फिर खेत में", 64, 214, 58, GOLD)
    b += ground(20, W - 20, y, 2) + border(W, H, 28, 12, "tb")
    save("home", W, H, "Back in the field tomorrow", b)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cover()

    roots = at(w.tree(250, 12, .5, 5), 300, 440, 1.24, cls="sway") + at(w.tree(120, 5, .62, 4, leaf=False, up=False), 300, 440, 1.0)
    pests = "".join(at(w.bug(), x, y, s, turn=t, color=GOLD) for x, y, s, t in ((176, 214, 1.1, 30), (424, 178, 1, -40), (262, 118, .9, 160), (470, 300, 1.15, 70), (128, 330, 1, -60)))
    splash("depguard", "DepGuard", "Every jar has roots. Paste a pom.xml or a Gradle build to see them all on one map, with the known "
           "vulnerabilities, then press Fix everything.", LEAF, roots + pests + at(w.person("point"), 536, 500, 1.24, flip=True) + at(ground(-250, 270, 0, 1), 320, 500),
           "Java + React", True, "72 pests found, 29 left")

    walkers = at(w.team(), 1420, 176, .74, cls="bob")
    banner("field-main", "खेत", "The main field", "Six crops other apps live on", GERU, walkers)
    rainbow = "".join(w.path(f"M{-r} 0A{r} {r} 0 0 1 {r} 0", 5) for r in (116, 104, 92))
    card("heimdall", "Heimdall", "The scarecrow at the gate: one login for every app, and it asks before it shares.", LEAF,
         (w.scarecrow(), 1.24, 0, 0), "Java + React", True, w.corn(46))
    card("vault-manager", "Vault Manager", "Secrets grow underground. The app can dig them up, an admin can't.", MUD,
         ("".join(at(w.carrot(150), x, 0, 1) for x in (-74, 0, 74)) + at(w.person("staff", "turban", w.line([(32, -112), (32, -34)], 3)), -37, 0, .98), 1.0, 0, -186), "Java + React", True,
         w.paddy(), True, 206)
    card("pgaas", "PGaas", "Every app draws from its own well: a Postgres database, made on request, watched live.", INDIGO,
         (w.well() + at(w.person("pull", "bun"), -84, 0, 1.02), 1.17, 34, 0), "Java + React", True, w.paddy(38))
    card("hawkeye", "Hawkeye", "A hawk over the Kafka fields. It follows each record from producer to consumer.", GERU,
         (at(w.hawk(), 0, -210, 1.08, cls="glide") + w.row(w.wheat(96, 6), -92, 96, 0, 26, 1.0), 1.0, 0, 0), "Java + React", True, w.wheat(44, 4), True)
    card("rpaas", "RPaaS", "No harvest before its time. Every release needs a plan, proof, a way back and two approvals.", OCHRE,
         (at(w.sun(40, 22), 40, -236, .84, color=GOLD) + at(w.person("bend", "bun", tool=w.hoe()), -74, 0, 1.3) + at(w.wheat(120, 8), 40, 0) + at(w.wheat(136, 10), 62, 0)
          + at(w.wheat(116, 8), 84, 0), 1.0, 0, 0), "Node + React", True, w.wheat(46, 5))
    card("bifrost", "Bifrost", "The village square, where they all meet: every app on one page, with its state.", PLUM,
         (w.dance(), .9, -4, -204), "Java + React", True, w.flower(40, 5), True, None)

    banner("field-market", "बीज से मंडी तक", "Seed to market", "One card swipe, one season", INDIGO, at(w.tractor(), 1548, 178, .72))
    market()

    banner("field-garden", "बगीचा", "The kitchen garden", "Grown for fun, on Linux and Android", LEAF, w.row(w.flower(66, 8), 1240, 1600, 178, 46, .94))
    waves = "".join(w.path("M" + " ".join(f"{'' if k == 0 else 'Q' if k % 2 else ''}{x} {y + (0 if k % 2 == 0 else (-14 if k % 4 == 1 else 14))}"
                                          for k, x in enumerate(range(1090, 1631, 27))), 4) for y in (438, 462, 486))
    splash("pixflow", "Pixflow", "Move the pointer and colour runs like water down a furrow: a real fluid simulation, "
           "up to two million pixels on the GPU.", INDIGO, at(w.well(), 1272, 420, 1.7) + at(w.person("pull", "turban"), 1130, 420, 1.76)
           + at(w.person("carry", "bun", w.pot(0, -112, 11)), 1462, 420, 1.76) + at(w.person("carry", "bun", w.pot(0, -112, 11)), 1572, 420, 1.76)
           + f'<g color="{GOLD}">{waves}</g>', "C++ and Qt", False, "Just add water", right=False)
    card("pro10", "Pro10 Camera", "Hold still, peacock. One tap sets the camera, adds the look and takes the photo.", PLUM,
         (w.peacock(), .86, 42, 0), "Android", False, w.flower(42, 5))
    fields = "".join(f'<g transform="translate({x} {y})">{w.path(f"M0 0H{a}V{h}H0Z", 4)}{body}</g>' for x, y, a, h, body in (
        (-104, -300, 118, 92, "".join(w.line([(x, 10), (x, 82)], 2.6) for x in range(14, 112, 13))),
        (22, -300, 84, 92, "".join(w.dot(x, y, 4) for x in range(14, 80, 18) for y in range(16, 84, 20))),
        (-104, -200, 84, 90, "".join(at(w.paddy(20), x, y, .8) for x in (18, 42, 66) for y in (32, 58, 84))),
        (-12, -200, 118, 90, "".join(w.path(f"M8 {y}q13 -12 26 0t26 0t26 0t24 0", 2.6) for y in range(18, 84, 14))),
        (-104, -102, 210, 92, at(w.hut(70, 32), 48, 84, 1) + "".join(at(w.corn(46), x, 84) for x in (108, 134, 160, 186)))))
    card("doomlauncher", "DoomLauncher", "Your phone as a patchwork of fields: big, bright tiles in the style of Windows 8.", OCHRE,
         (fields, 1.0, 0, 0), "Android", False, w.paddy(), True)
    card("gittree", "Gittree", "Every repository is a tree. Climb any branch and see who planted what, and why.", LEAF,
         (at(w.tree(262, 21, .5), 0, 0, .8, cls="sway") + at(w.bird(), -62, -296, 1.3) + at(w.bird(), 30, -318, 1.1), 1.0, 0, 0), "C++ and Qt", False, w.paddy(30))
    card("docktree", "Docktree", "Who ate all the memory? Your Docker containers as plots, sized by appetite.", GERU,
         (at(w.tree(270, 3, .5), 10, 0, .72, cls="sway") + at(w.goat(), -52, 0, 1.5) + at(w.goat(), 76, 0, 1.05, flip=True), 1.0, 0, 0),
         "C++ and Qt", False, w.corn(44), True)
    card("resource-monitor", "Resource Monitor", "The weather report for your machine: CPU, memory, GPUs, disks and network.", INDIGO,
         (at(w.sun(34, 20), 50, -262, .84, color=GOLD) + at(w.cloud(), -22, -190, 1.4) + w.rain(-86, 50, -170, -96) + at(w.person("point", "turban"), -36, 0, .92)
          + at(w.wheat(66, 4), 50, 0) + at(w.wheat(74, 6), 78, 0), 1.0, 0, 0), "QML + Python", False, w.paddy(36))
    card("vision", "Vision", "A lookout over your Docker containers: logs, stats, images and volumes.", MUD,
         (w.machan(), 1.0, -10, 0), "Node + React", True, w.wheat(44, 4), True)

    shed()
    home()


if __name__ == "__main__":
    main()
