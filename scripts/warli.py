"""A small paint box for pictures in the style of Warli, the wall painting of
western India: white rice paste on a mud wall, people made of two triangles.

Everything here is drawn around (0, 0), which is the ground under it, in the
colour that is current, and faces right.
"""
import math
import random

_rnd = random.Random(11)


def path(d, w=3.0, fill=False):
    f = "currentColor" if fill else "none"
    return (f'<path d="{d}" fill="{f}" stroke="currentColor" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def hand(points, close=False, shake=.7):
    """Points joined the way a hand does it, never quite straight."""
    out, n = [], len(points)
    for i in range(n if close else n - 1):
        (x1, y1), (x2, y2) = points[i], points[(i + 1) % n]
        steps = max(1, int(math.hypot(x2 - x1, y2 - y1) / 16))
        for k in range(steps):
            j = 0 if k == 0 else shake
            out.append((x1 + (x2 - x1) * k / steps + _rnd.uniform(-j, j), y1 + (y2 - y1) * k / steps + _rnd.uniform(-j, j)))
    if not close:
        out.append(points[-1])
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in out) + ("Z" if close else "")


def line(points, w=3.0):
    return path(hand(points), w)


def shape(points, w=2.0):
    return path(hand(points, True), w, True)


def dot(x, y, r):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="currentColor"/>'


def ring(x, y, r, w=3.0):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="currentColor" stroke-width="{w}"/>'


def at(body, x, y, s=1.0, flip=False, turn=0, color=None, cls=None):
    c = f' color="{color}"' if color else ""
    inner = f'<g class="{cls}">{body}</g>' if cls else body
    r = f" rotate({turn})" if turn else ""
    return f'<g transform="translate({x:.1f} {y:.1f}){r} scale({-s if flip else s} {s})"{c}>{inner}</g>'


# ---------------------------------------------------------------- people

POSES = {  # lean, left arm, right arm, left leg, right leg: elbow and hand, knee and foot
    "stand": (0, ((-23, -66), (-15, -53)), ((23, -66), (15, -53)), ((-7, -16), (-8, 0)), ((7, -16), (8, 0))),
    "walk": (3, ((-24, -68), (-26, -52)), ((22, -66), (30, -54)), ((-9, -18), (-19, 0)), ((11, -18), (12, 0))),
    "push": (9, ((10, -64), (32, -54)), ((24, -70), (36, -56)), ((-8, -17), (-20, 0)), ((12, -18), (11, 0))),
    "sow": (4, ((-20, -66), (-2, -60)), ((27, -84), (42, -92)), ((-9, -18), (-19, 0)), ((11, -18), (13, 0))),
    "bend": (34, ((14, -76), (36, -66)), ((30, -82), (46, -74)), ((-6, -16), (-13, 0)), ((10, -17), (11, 0))),
    "carry": (0, ((-23, -92), (-8, -104)), ((23, -92), (8, -104)), ((-8, -17), (-13, 0)), ((9, -17), (10, 0))),
    "point": (-4, ((-24, -68), (-20, -52)), ((26, -88), (42, -104)), ((-7, -16), (-10, 0)), ((7, -16), (9, 0))),
    "staff": (0, ((-23, -66), (-15, -53)), ((22, -72), (32, -78)), ((-7, -16), (-8, 0)), ((7, -16), (8, 0))),
    "pull": (-12, ((8, -84), (28, -84)), ((26, -78), (36, -78)), ((-10, -18), (-6, 0)), ((10, -20), (20, 0))),
    "dance": (0, ((-26, -72), (-40, -66)), ((26, -72), (40, -66)), ((-9, -16), (-14, 0)), ((9, -18), (6, 0))),
    "sit": (0, ((-22, -66), (-14, -54)), ((22, -68), (34, -62)), ((14, -32), (18, -14)), ((20, -34), (26, -16))),
}


def person(pose="stand", head="turban", extra="", tool=""):
    lean, la, ra, ll, rl = POSES[pose]
    hat = {"turban": path("M-9 -94C-9 -106 9 -107 10 -95C4 -99 -4 -98 -9 -94ZM-8 -97C-14 -95 -15 -88 -17 -84", 2.6, True),
           "bun": dot(-8, -97, 4.4), "": ""}[head]
    top = (shape([(-15, -80), (15, -80), (0, -50)]) + line([(0, -80), (0, -85)], 3.4) + dot(1, -91, 7) + hat
           + line([(-15, -79), *la]) + line([(15, -79), *ra]))
    legs = "".join(line([(x, -33), knee, foot, (foot[0] + 6, foot[1])]) for x, (knee, foot) in ((-6, ll), (6, rl)))
    return f'<g transform="rotate({lean} 0 -50)">{top}{extra}</g>' + shape([(0, -52), (12, -31), (-12, -31)]) + legs + tool


def pot(x, y, r):
    return (dot(x, y, r) + line([(x - r * .55, y - r * 1.12), (x + r * .55, y - r * 1.12)], 3.4))


def hoe():
    return line([(28, -60), (78, -4)], 3) + line([(78, -4), (65, 3)], 5.5)


# ---------------------------------------------------------------- animals

def ox():
    body = shape([(-44, -60), (-6, -50), (16, -60), (24, -73), (36, -64), (48, -58), (42, -36), (2, -42), (-40, -33)])
    head = shape([(46, -62), (64, -56), (74, -42), (66, -39), (50, -48)])
    horns = path("M58 -59C52 -76 62 -84 74 -84M62 -58C62 -72 72 -77 82 -74", 2.8)
    legs = "".join(line(p) for p in ([(-38, -36), (-43, -18), (-39, 0)], [(-30, -36), (-27, -18), (-30, 0)],
                                     [(34, -38), (29, -18), (33, 0)], [(41, -40), (45, -18), (43, 0)]))
    return body + head + horns + legs + path("M-44 -58C-58 -50 -54 -34 -59 -22M-59 -22L-63 -14M-59 -22L-56 -13", 2.6)


def team():
    """A farmer and two oxen at the plough."""
    beam = line([(34, -62), (-66, -42), (-112, -8)], 3.6) + shape([(-118, -14), (-96, -4), (-122, 6)]) + line([(-112, -8), (-126, -58)], 3.4)
    return at(ox(), 14, -7, 1) + ox() + beam + at(person("push"), -160, 0)


def bird(s=1.0):
    return path(f"M{-9 * s} {-5 * s}Q{-4 * s} {-9 * s} 0 0Q{4 * s} {-9 * s} {9 * s} {-5 * s}", 2.6)


def hawk():
    ribs = "".join(line([(x, -4 - abs(x) * .16), (x * 1.06, 14 - abs(x) * .1)], 2.4) for x in range(-76, 80, 9) if abs(x) > 10)
    wings = line([(-84, -16), (-42, -16), (0, -4), (42, -16), (84, -16)], 4)
    return ribs + wings + shape([(-10, -6), (10, -6), (0, 32)]) + dot(0, -14, 8) + shape([(6, -18), (17, -12), (6, -10)], 1) \
        + "".join(line([(0, 28), (x, 48)], 2.6) for x in (-10, -4, 4, 10))


def peacock():
    fan = ""
    for i in range(13):
        a = math.radians(98 + i * 7.4)
        x, y = 128 * math.cos(a), -128 * math.sin(a)
        fan += line([(-14, -46), (-14 + x, -46 + y)], 2.4) + dot(-14 + x, -46 + y, 6) + ring(-14 + x, -46 + y, 11, 2.2)
    body = path("M-16 -54C6 -66 26 -54 26 -78C26 -98 28 -112 38 -112C32 -92 46 -34 4 -28C-10 -28 -20 -40 -16 -54Z", 2, True)
    crest = "".join(line([(38, -118), (30 + k * 7, -138)], 2) + dot(30 + k * 7, -139, 2.6) for k in range(3))
    return fan + body + dot(38, -114, 8) + shape([(44, -118), (58, -111), (44, -109)], 1) + crest \
        + line([(4, -28), (0, 0), (10, 0)]) + line([(12, -30), (14, 0), (24, 0)])


def goat():
    return (shape([(-26, -38), (0, -31), (24, -40), (22, -20), (0, -26), (-24, -18)]) + shape([(22, -42), (40, -46), (34, -34), (24, -32)])
            + path("M28 -46C26 -58 18 -60 12 -58M34 -47C34 -58 28 -64 22 -64", 2.4) + line([(-26, -37), (-35, -44)], 2.6)
            + "".join(line(p, 2.6) for p in ([(-22, -20), (-24, 0)], [(-16, -22), (-13, 0)], [(16, -24), (14, 0)], [(21, -22), (24, 0)]))
            + line([(35, -34), (33, -25)], 2))


# ---------------------------------------------------------------- the farm

def tractor():
    def wheel(x, r, n):
        spokes = "".join(line([(x, -r), (x + r * .8 * math.cos(2 * math.pi * k / n), -r + r * .8 * math.sin(2 * math.pi * k / n))], 2.4) for k in range(n))
        return ring(x, -r, r - 3, 6) + ring(x, -r, r * .55, 2.4) + spokes + dot(x, -r, 4)
    hood = path("M2 -66H58C68 -66 70 -58 70 -50V-32H2Z", 3.4) + "".join(line([(x, -62), (x, -36)], 2.4) for x in range(12, 66, 8))
    cab = line([(-52, -112), (6, -112)], 6) + line([(-46, -110), (-46, -56), (2, -56)], 3.4) + line([(0, -110), (2, -34)], 3.4)
    driver = shape([(-34, -88), (-10, -88), (-22, -60)]) + dot(-21, -97, 6) + line([(-11, -87), (-2, -76), (4, -80)], 2.8)
    puffs = "".join(ring(50 - k * 9, -100 - k * 13, 4 + k * 2, 2.6) for k in range(3))
    return wheel(-28, 32, 10) + wheel(54, 18, 8) + hood + cab + driver + line([(50, -66), (50, -90)], 5) + f'<g class="drift">{puffs}</g>'


def wheat(h=60, lean=0.0):
    out = path(f"M0 0Q{lean * .3:.1f} {-h * .6:.1f} {lean:.1f} {-h}", 2.4)
    for k in range(5):
        y, x = -h + k * h * .085, lean * (1 - k * .06)
        out += path(f"M{x:.1f} {y:.1f}l-6 -7M{x:.1f} {y:.1f}l6 -7", 2.6)
    return out + path(f"M{lean * .2:.1f} {-h * .34:.1f}q10 -5 15 -16", 2.2)


def paddy(h=34):
    return path(f"M0 0Q-2 {-h * .6} -11 {-h * .9}M0 0V{-h}M0 0Q2 {-h * .6} 11 {-h * .9}", 2.6)


def corn(h=70):
    return (line([(0, 0), (0, -h)], 2.8) + path(f"M0 {-h * .3}q14 -4 20 -18M0 {-h * .5}q-14 -4 -20 -18M0 {-h}l-6 -9M0 {-h}l0 -12M0 {-h}l6 -9", 2.4)
            + f'<ellipse cx="6" cy="{-h * .66:.0f}" rx="5" ry="11" fill="currentColor" transform="rotate(16 6 {-h * .66:.0f})"/>')


def flower(h=70, r=9):
    petals = "".join(path(f"M{r * 1.25 * math.cos(a):.1f} {-h + r * 1.25 * math.sin(a):.1f}L{r * 2 * math.cos(a):.1f} {-h + r * 2 * math.sin(a):.1f}", 3.4)
                     for a in (k * math.pi / 6 for k in range(12)))
    return line([(0, 0), (0, -h + r)], 2.8) + path(f"M0 {-h * .3}q14 -2 18 -14M0 {-h * .42}q-14 -2 -18 -14", 2.6) + dot(0, -h, r) + petals


def carrot(depth=70):
    root = path(f"M-14 6C-16 {depth * .4} -4 {depth * .8} 0 {depth}C4 {depth * .8} 16 {depth * .4} 14 6Z", 2, True)
    leaves = "".join(path(f"M0 4Q{x * .4} -20 {x} {-34 - (14 - abs(x)) * .8}", 2.6) for x in (-16, -8, 0, 8, 16))
    return root + leaves + "".join(path(f"M{s * 12} {y}l{s * 9} 3", 2) for s, y in ((1, depth * .35), (-1, depth * .5), (1, depth * .62)))


def row(plant, x0, x1, y, step, s=1.0, seed=3):
    rnd = random.Random(seed)
    n = int((x1 - x0) / step) + 1
    return "".join(at(plant, x0 + i * step + rnd.uniform(-3, 3), y, s * rnd.uniform(.88, 1.1)) for i in range(n))


def tree(h=200, seed=1, spread=.52, depth=5, leaf=True, up=True):
    """A trunk that divides; the last twigs carry rows of leaves."""
    rnd, wood, leaves = random.Random(seed), {}, []

    def grow(x, y, a, size, d):
        x2, y2 = x + size * math.cos(a), y - size * math.sin(a) * (1 if up else -1)
        wood.setdefault(d, []).append(f"M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}")
        if d <= 1 and leaf:
            for k in range(5):
                t = .25 + k * .19
                px, py = x + (x2 - x) * t, y + (y2 - y) * t
                for side in (.9, -.9):
                    b = a + side
                    leaves.append(f"M{px:.1f} {py:.1f}l{8 * math.cos(b):.1f} {-8 * math.sin(b) * (1 if up else -1):.1f}")
        if d:
            for side in ((1, -1) if d < depth - 1 or not up else (1, 0, -1)):
                grow(x2, y2, a + side * spread * rnd.uniform(.7, 1.2), size * rnd.uniform(.68, .82), d - 1)
    grow(0, 0, math.pi / 2, h * .3, depth)
    out = "".join(path("".join(p), 1.6 + d * 1.5) for d, p in wood.items())
    return out + (path("".join(leaves), 2.2) if leaves else "")


def hut(w=120, h=60):
    roof = shape([(-w * .62, -h), (0, -h * 1.95), (w * .62, -h)], 3)
    walls = line([(-w / 2, -h), (-w / 2, 0), (w / 2, 0), (w / 2, -h)], 3.4)
    door = line([(-12, 0), (-12, -h * .66), (12, -h * .66), (12, 0)], 3)
    weave = "".join(line([(x, -h + 8), (x, -8)], 2) + "".join(line([(x - 7, y), (x + 7, y - 7)], 1.8) for y in range(-int(h) + 18, -6, 11))
                    for s in (-1, 1) for x in (s * w * .22, s * w * .36))
    return roof + walls + door + weave


def scarecrow():
    straw = lambda x, y, d: "".join(line([(x, y), (x + d * 16, y - 8 + k * 6)], 2.2) for k in range(4))
    return (line([(0, 0), (0, -190)], 5) + line([(-74, -132), (74, -132)], 5) + shape([(-46, -136), (46, -136), (0, -62)])
            + shape([(0, -74), (28, -34), (-28, -34)]) + dot(0, -166, 21) + shape([(-34, -180), (34, -180), (12, -190), (0, -212), (-12, -190)])
            + straw(-74, -132, -1) + straw(74, -132, 1) + "".join(line([(x, -34), (x * 1.15, -20)], 2.2) for x in range(-24, 28, 8)))


def well():
    stones = "".join(line([(x, y), (x + 14, y)], 2.2) for r, y in enumerate((-34, -22, -10)) for x in range(-52 + (r % 2) * 9, 44, 20))
    return (line([(-56, 0), (-56, -46), (56, -46), (56, 0), (-56, 0)], 3.6) + stones + line([(-46, -46), (-46, -128)], 4.4)
            + line([(46, -46), (46, -128)], 4.4) + line([(-58, -128), (58, -128)], 5) + ring(0, -112, 13, 3.4) + dot(0, -112, 3)
            + line([(-13, -112), (-13, -70)], 2.4) + shape([(-24, -70), (-2, -70), (-6, -50), (-20, -50)]))


def machan():
    legs = "".join(line([(x, 0), (x * .8, -150)], 4.4) for x in (-56, 56)) + line([(-52, -40), (48, -110)], 2.8) + line([(52, -40), (-48, -110)], 2.8)
    ladder = line([(84, 0), (54, -150)], 3) + line([(104, 0), (74, -150)], 3) + "".join(line([(84 - k * 4.3, -k * 21), (104 - k * 4.3, -k * 21)], 2.6) for k in range(1, 7))
    top = line([(-74, -152), (78, -152)], 6) + line([(-50, -152), (-50, -262)], 3.6) + line([(50, -152), (50, -262)], 3.6)
    roof = shape([(-78, -258), (0, -314), (78, -258)], 3)
    return legs + ladder + top + roof + at(person("point"), -6, -154, .82)


def fence(x0, x1, h=54):
    return ("".join(line([(x, 0), (x, -h), (x + 5, -h - 9), (x + 10, -h), (x + 10, 0)], 2.8) for x in range(int(x0), int(x1) - 8, 26))
            + line([(x0 - 6, -h * .72), (x1 + 4, -h * .72)], 3) + line([(x0 - 6, -h * .3), (x1 + 4, -h * .3)], 3))


def sun(r=60, rays=28, cls="turn"):
    beams = "".join(f"M{(r + 12) * math.cos(a - .055):.1f} {(r + 12) * math.sin(a - .055):.1f}L{(r + (40 if k % 2 else 26)) * math.cos(a):.1f} "
                    f"{(r + (40 if k % 2 else 26)) * math.sin(a):.1f}L{(r + 12) * math.cos(a + .055):.1f} {(r + 12) * math.sin(a + .055):.1f}Z"
                    for k, a in ((k, 2 * math.pi * k / rays) for k in range(rays)))
    return dot(0, 0, r) + ring(0, 0, r + 7, 2.6) + f'<g class="{cls}">{path(beams, 1.4, True)}</g>'


def cloud():
    return (path("M-50 0C-66 -2 -64 -24 -46 -24C-44 -44 -14 -46 -6 -32C6 -44 34 -38 32 -20C50 -22 54 0 38 0Z", 3.4)
            + "".join(path(f"M{x} -6q6 -10 12 0", 2.2) for x in (-42, -20, 2, 20)))


def rain(x0, x1, y0, y1):
    return "".join(line([(x, y), (x - 5, y + 13)], 2.4) for k, y in enumerate(range(y0, y1, 24)) for x in range(x0 + (k % 2) * 11, x1, 22))


def dance(r=62, n=15, s=.5):
    """The ring dance around the tarpa player."""
    ringers = "".join(at(person("dance", "bun" if k % 2 else "turban"), r * math.cos(a), r * math.sin(a), s, turn=math.degrees(a) + 90)
                      for k, a in ((k, 2 * math.pi * k / n) for k in range(n)))
    horn = line([(14, -84), (34, -70), (52, -40)], 3) + shape([(50, -46), (66, -30), (44, -28)])
    return f'<g class="turn">{ringers}</g>' + at(person("staff", "turban", horn), -3, 27, .52)


def scales(tilt=9):
    """Weighing scales; the right pan is the heavy one."""
    a = math.radians(tilt)
    lx, ly, rx, ry = -150 * math.cos(a), -300 - 150 * math.sin(a), 150 * math.cos(a), -300 + 150 * math.sin(a)
    out = line([(0, 0), (0, -320)], 6) + line([(-60, 0), (60, 0)], 7) + shape([(-34, 0), (34, 0), (0, -46)]) + dot(0, -322, 9)
    out += line([(lx, ly), (0, -300), (rx, ry)], 6)
    for x, y in ((lx, ly), (rx, ry)):
        out += line([(x, y), (x - 62, y + 120)], 2.4) + line([(x, y), (x + 62, y + 120)], 2.4) + path(f"M{x - 70:.0f} {y + 120:.0f}H{x + 70:.0f}Q{x:.0f} {y + 172:.0f} {x - 70:.0f} {y + 120:.0f}Z", 3, True)
    return out, (lx, ly + 116), (rx, ry + 116)


def heap(w=100, h=54, grain=4):
    out, rnd, y = "", random.Random(5), 0
    while y < h:
        half = w / 2 * (1 - (y / h) ** 1.3)
        x = -half
        while x <= half:
            out += dot(x + rnd.uniform(-1, 1), -y - grain, grain)
            x += grain * 2.3
        y += grain * 2
    return out


def bug():
    legs = "".join(line([(s * 7, y), (s * 19, y + d), (s * 24, y + d + 7)], 2.4) for s in (-1, 1) for y, d in ((-8, -7), (0, 0), (8, 6)))
    return f'<ellipse rx="10" ry="15" fill="currentColor"/>{legs}' + dot(0, -19, 6) + path("M-3 -24l-7 -10M3 -24l7 -10", 2.2)


def basket():
    return shape([(-16, -20), (16, -20), (11, 0), (-11, 0)]) + path("M-14 -20C-12 -34 12 -34 14 -20", 2.6)
