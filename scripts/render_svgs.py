#!/usr/bin/env python3
"""Draws the profile README's light and dark SVG panels into assets/svg/.

Run from the repo root: python3 scripts/render_svgs.py (uses ImageMagick's `magick`
if available, otherwise falls back to Pillow to resize screenshots). GitHub shows
SVGs as images: no scripts, no external files, links don't work inside them, so
each card is its own SVG and the README wraps it in a link. Screenshots are
embedded as data URIs.
"""
import base64
import html
import io
import pathlib
import shutil
import subprocess
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "svg"
SHOTS = ROOT / "assets" / "projects"

SANS = "-apple-system, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": {
        "out": OUT,
        "bg": "#f6f8fb",
        "bg2": "#eef2f7",
        "bg3": "#e3eaf5",
        "panel": "#ffffff",
        "line": "#d0d7e2",
        "fg": "#1f2335",
        "fg2": "#3b4261",
        "muted": "#5a6380",
        "ok": "#2f7a1c",
        "grid": "#2e5cc7",
        "grid_opacity": "0.07",
        "accent": ("#2e5cc7", "#7847bd", "#0f7a66"),
        "zone_product": "#0077b6",
        "zone_infra": "#7847bd",
        "zone_fill_opacity": "0.04",
        "colors": {},
    },
    "dark": {
        "out": OUT / "dark",
        "bg": "#0d1117",
        "bg2": "#161b22",
        "bg3": "#1c2432",
        "panel": "#161b22",
        "line": "#30363d",
        "fg": "#e6edf3",
        "fg2": "#c9d1d9",
        "muted": "#8b949e",
        "ok": "#3fb950",
        "grid": "#58a6ff",
        "grid_opacity": "0.07",
        "accent": ("#58a6ff", "#bc8cff", "#3fb950"),
        "zone_product": "#58a6ff",
        "zone_infra": "#d2a8ff",
        "zone_fill_opacity": "0.06",
        "colors": {
            "#2e5cc7": "#6cb6ff",
            "#8a5a12": "#e3b341",
            "#0f7a66": "#39c5cf",
            "#0f7686": "#56d4dd",
            "#c4314b": "#ff7b72",
            "#7847bd": "#d2a8ff",
            "#0077b6": "#58a6ff",
            "#ad5700": "#ffa657",
            "#4a7a12": "#7ee787",
            "#00809e": "#56d4dd",
            "#00728f": "#79c0ff",
            "#2f7a1c": "#56d364",
        },
    },
}

STYLE = f"""
    .t {{ font-family: {SANS}; }}
    .m {{ font-family: {MONO}; }}
    .pulse {{ animation: pulse 3.2s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: .35 }} 50% {{ opacity: 1 }} }}
    .flow {{ stroke-dasharray: 6 8; animation: flow 1.2s linear infinite; }}
    @keyframes flow {{ to {{ stroke-dashoffset: -14 }} }}
    .blink {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0 }} }}
    .in {{ animation: in .35s ease-out backwards; }}
    @keyframes in {{ from {{ opacity: 0 }} }}
    @media (prefers-reduced-motion: reduce) {{
      .pulse, .flow, .blink {{ animation: none; }}
      .in {{ animation: none; }}
    }}"""

PROJECTS = [
    # key, name, repo, colour, namespace + role, description, stack
    ("pgaas", "PGaas", "PGaas", "#2e5cc7", "infra-dev · databases",
     "Postgres as a Service. Register an app and it gets its own database; a sidecar puts the credentials in its Secret.",
     ["Spring Boot 4", "React 19", "PostgreSQL"]),
    ("vault-manager", "Vault Manager", "vault-manager", "#8a5a12", "infra-dev · secrets",
     "Write-only, encrypted secrets per app and environment, read at startup with credentials scoped to that app.",
     ["Spring Security", "React 19"]),
    ("heimdall", "Heimdall", "heimdall", "#0f7a66", "infra-dev · sign-in",
     "“Sign in with Heimdall”: an OpenID Connect provider with an account chooser, consent per scope and a Playground.",
     ["Spring Auth Server", "OIDC", "React 19"]),
    ("rpaas", "RPaaS", "RPaaS", "#0f7686", "infra-dev · releases",
     "A page for every release: schedule, rollback plan, test evidence and a ServiceNow change with two approvals.",
     ["Node.js", "React", "ServiceNow"]),
    ("red-skull", "Red Skull", "red-skull", "#c4314b", "infra-dev · kubernetes",
     "A Kubernetes console: apps, pods, live logs, scale and restart, and a dependency map with blast radius.",
     ["Spring Boot 4", "K8s API", "React 19"]),
    ("hawkeye", "Hawkeye", "hawkeye", "#7847bd", "infra-dev · kafka",
     "A Kafka console. Live flow follows records from producers to consumers; Generate Events writes test traffic.",
     ["Spring Boot 4", "Kafka 4", "React 19"]),
    ("eds", "EDS", "event-data-service", "#0077b6", "product-dev · event data",
     "Checks every card swipe (Luhn, duplicates, expiry, limits) and publishes the approved ones to Kafka.",
     ["Spring Kafka", "PostgreSQL", "React 19"]),
    ("ers", "ERS", "event-register-service", "#ad5700", "product-dev · event access",
     "Apps ask for an event with only the fields they need; an admin approves and the app gets access.",
     ["Spring Boot 4", "Spring Kafka"]),
    ("falcon", "Falcon", "falcon", "#4a7a12", "product-dev · consumer",
     "Reads the approved swipes, masks card data and shows spending by category, card and merchant. Signs in with Heimdall.",
     ["Node.js", "KafkaJS", "OIDC"]),
    ("bifrost", "Bifrost", "bifrost", "#00809e", "infra-dev · portal",
     "The front door: a card for every app of the suite, with the version and state read live from Kubernetes.",
     ["Spring Boot 4", "K8s API", "React 19"]),
    ("vision", "Vision", "vision", "#00728f", "localhost · docker",
     "A Docker Desktop-style console: containers grouped by compose project, logs, stats, images, volumes, networks.",
     ["Node.js", "Docker API", "React 19"]),
]

_SHOT_CACHE = {}


def esc(s):
    return html.escape(s, quote=True)


def tc(theme, color):
    return theme["colors"].get(color, color)


def defs_grid(theme):
    a0, a1, a2 = theme["accent"]
    return f"""<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="{theme['grid']}" stroke-opacity="{theme['grid_opacity']}" stroke-width="1"/>
    </pattern>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{a0}"/><stop offset="0.5" stop-color="{a1}"/><stop offset="1" stop-color="{a2}"/>
    </linearGradient>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{theme['bg']}"/><stop offset="0.6" stop-color="{theme['bg2']}"/><stop offset="1" stop-color="{theme['bg3']}"/>
    </linearGradient>"""


def svg(theme, w, h, label, body, extra_defs=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <defs>
    {defs_grid(theme)}
    {extra_defs}
    <style>{STYLE}
    </style>
  </defs>
{body}
</svg>
"""


def chip(x, y, text, color, size=12, pad=10, h=24, fill_opacity=0.12, stroke_opacity=0.45):
    w = int(len(text) * size * 0.62) + pad * 2
    return w, (f'<g transform="translate({x} {y})"><rect width="{w}" height="{h}" rx="{h // 2}" fill="{color}" fill-opacity="{fill_opacity}" '
               f'stroke="{color}" stroke-opacity="{stroke_opacity}"/><text x="{pad}" y="{h / 2 + size * 0.36:.1f}" class="m" font-size="{size}" '
               f'fill="{color}">{esc(text)}</text></g>')


# ---------------------------------------------------------------- hero: a terminal listing the platform

def hero(theme):
    W, H = 1280, 440
    fg, fg2, muted = theme["fg"], theme["fg2"], theme["muted"]
    panel, line, ok = theme["panel"], theme["line"], theme["ok"]
    rows = [
        ("bifrost", "infra-dev", "app portal", "#00809e"),
        ("pgaas", "infra-dev", "databases", "#2e5cc7"),
        ("vault-manager", "infra-dev", "secrets", "#8a5a12"),
        ("heimdall", "infra-dev", "sign-in (OIDC)", "#0f7a66"),
        ("rpaas", "infra-dev", "releases + RFC", "#0f7686"),
        ("red-skull", "infra-dev", "pods, logs, map", "#c4314b"),
        ("hawkeye", "infra-dev", "kafka console", "#7847bd"),
        ("kafka", "infra-dev", "3 brokers, KRaft", None),
        ("eds", "product-dev", "validate swipes", "#0077b6"),
        ("ers", "product-dev", "event access", "#ad5700"),
        ("falcon", "product-dev", "spending", "#4a7a12"),
    ]
    tx, ty, tw, th = 610, 32, 630, 384
    out = [f'  <rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>',
           f'  <rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>']
    # left: about me
    out.append(f"""  <text x="56" y="68" class="m" font-size="14" fill="{muted}"><tspan fill="{ok}">$</tspan> whoami</text>
  <text x="56" y="120" class="t" font-size="44" font-weight="800" fill="url(#accent)">Himanshu Koshti</text>
  <text x="56" y="158" class="t" font-size="21" font-weight="700" fill="{fg}">Senior Software Engineer <tspan fill="{tc(theme, '#7847bd')}">@</tspan> IntraEdge</text>
  <text x="56" y="204" class="t" font-size="18" fill="{fg2}">Java &amp; Spring Boot developer with 7+ years of</text>
  <text x="56" y="230" class="t" font-size="18" fill="{fg2}">experience building scalable backends. On the right:</text>
  <text x="56" y="256" class="t" font-size="18" fill="{fg2}">the developer platform I built and run on kind.</text>""")
    stats = [("7+", "years"), ("Java", "Spring Boot"), ("10", "cluster apps"), ("1", "kind cluster")]
    for i, (n, l) in enumerate(stats):
        x = 56 + i * 132
        out.append(f'  <g transform="translate({x} 312)"><rect width="120" height="64" rx="12" fill="{panel}" stroke="{line}"/>'
                   f'<text x="14" y="32" class="m" font-size="24" font-weight="700" fill="{fg}">{n}</text>'
                   f'<text x="14" y="52" class="m" font-size="12" fill="{muted}">{esc(l)}</text></g>')
    # right: the terminal
    out.append(f"""  <g transform="translate({tx} {ty})">
    <rect width="{tw}" height="{th}" rx="12" fill="{panel}" stroke="{line}"/>
    <path d="M0 12a12 12 0 0 1 12-12h{tw - 24}a12 12 0 0 1 12 12v22H0z" fill="{panel}"/>
    <circle cx="20" cy="17" r="5.5" fill="{tc(theme, '#c4314b')}"/><circle cx="38" cy="17" r="5.5" fill="{tc(theme, '#8a5a12')}"/><circle cx="56" cy="17" r="5.5" fill="{ok}"/>
    <text x="{tw / 2}" y="22" class="m" font-size="12" fill="{muted}" text-anchor="middle">kubectl · kind-learn</text>
    <g class="m" font-size="13">
      <text x="18" y="62" fill="{fg}"><tspan fill="{ok}">$</tspan> kubectl get apps -n infra-dev,product-dev</text>
      <text x="18" y="88" fill="{muted}">NAME</text><text x="190" y="88" fill="{muted}">NAMESPACE</text><text x="330" y="88" fill="{muted}">STATUS</text><text x="450" y="88" fill="{muted}">ROLE</text>""")
    for i, (name, ns, role, raw_color) in enumerate(rows):
        color = fg2 if raw_color is None else tc(theme, raw_color)
        y = 112 + i * 22
        d = 0.4 + i * 0.18
        out.append(f'      <g class="in" style="animation-delay:{d:.2f}s"><text x="18" y="{y}" fill="{color}">{name}</text>'
                   f'<text x="190" y="{y}" fill="{fg2}">{ns}</text>'
                   f'<circle cx="335" cy="{y - 4.5}" r="3.5" fill="{ok}" class="pulse" style="animation-delay:{i * 0.3:.1f}s"/>'
                   f'<text x="346" y="{y}" fill="{ok}">Running</text><text x="450" y="{y}" fill="{fg2}">{role}</text></g>')
    y = 112 + len(rows) * 22 + 6
    out.append(f"""      <g class="in" style="animation-delay:{0.4 + len(rows) * 0.18 + 0.2:.2f}s"><text x="18" y="{y}" fill="{fg}"><tspan fill="{ok}">$</tspan> </text><rect x="34" y="{y - 12}" width="8" height="15" fill="{fg}" class="blink"/></g>
    </g>
  </g>""")
    return svg(theme, W, H, "Himanshu Koshti, Senior Software Engineer at IntraEdge: Java and Spring Boot developer with 7+ years of experience building scalable backends. Beside it, the internal developer platform: ten apps and Kafka on one kind cluster, listed like kubectl output", "\n".join(out))


# ---------------------------------------------------------------- the platform map

def node(theme, cx, cy, w, h, name, role, raw_color, delay=0.0):
    color = tc(theme, raw_color)
    x, y = cx - w / 2, cy - h / 2
    return (f'  <g transform="translate({x} {y})"><rect width="{w}" height="{h}" rx="12" fill="{theme["panel"]}" stroke="{color}" stroke-opacity="0.55"/>'
            f'<rect x="0" y="12" width="3" height="{h - 24}" rx="1.5" fill="{color}"/>'
            f'<circle cx="{w - 16}" cy="16" r="4" fill="{color}" class="pulse" style="animation-delay:{delay:.1f}s"/>'
            f'<text x="18" y="{h / 2 - 2}" class="t" font-size="17" font-weight="700" fill="{theme["fg"]}">{esc(name)}</text>'
            f'<text x="18" y="{h / 2 + 18}" class="m" font-size="11.5" fill="{color}">{esc(role)}</text></g>')


def platform_map(theme):
    W, H = 1280, 680
    fg, fg2, muted = theme["fg"], theme["fg2"], theme["muted"]
    c_eds, c_ers, c_fal, c_hawk = tc(theme, "#0077b6"), tc(theme, "#ad5700"), tc(theme, "#4a7a12"), tc(theme, "#7847bd")
    z_prod, z_infra, z_op = theme["zone_product"], theme["zone_infra"], theme["zone_fill_opacity"]
    out = [f'  <rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>', f'  <rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>',
           f'  <text x="40" y="52" class="m" font-size="13" fill="{muted}">// how it fits together</text>',
           f'  <text x="40" y="82" class="t" font-size="26" font-weight="800" fill="{fg}">One cluster, two namespaces, events flowing through</text>']
    # zones
    out.append(f'  <rect x="40" y="108" width="1200" height="150" rx="16" fill="{z_prod}" fill-opacity="{z_op}" stroke="{z_prod}" stroke-opacity="0.35" stroke-dasharray="5 6"/>')
    out.append(f'  <text x="60" y="132" class="m" font-size="12" fill="{z_prod}">namespace/product-dev · the apps</text>')
    out.append(f'  <rect x="40" y="318" width="1200" height="330" rx="16" fill="{z_infra}" fill-opacity="{z_op}" stroke="{z_infra}" stroke-opacity="0.35" stroke-dasharray="5 6"/>')
    out.append(f'  <text x="60" y="342" class="m" font-size="12" fill="{z_infra}">namespace/infra-dev · the platform</text>')
    # edges (under the nodes)
    e1 = "M300 223 C300 330 400 392 480 392"
    e2 = "M800 392 C880 392 980 330 980 223"
    e3 = "M982 528 C982 470 800 470 760 424"
    out.append(f"""  <g fill="none" stroke-width="2">
    <path d="{e1}" stroke="{c_eds}" stroke-opacity="0.6"/>
    <path d="{e2}" stroke="{c_fal}" stroke-opacity="0.6"/>
    <path d="{e3}" stroke="{c_hawk}" stroke-opacity="0.55" class="flow"/>
    <path d="M410 188 H530" stroke="{c_ers}" stroke-opacity="0.6" class="flow"/>
    <path d="M870 188 H750" stroke="{c_ers}" stroke-opacity="0.6" class="flow"/>
    <path d="M110 318 V258" stroke="{fg2}" stroke-opacity="0.5" class="flow"/>
    <path d="M1170 318 V258" stroke="{fg2}" stroke-opacity="0.5" class="flow"/>
  </g>
  <g fill="{fg2}" fill-opacity="0.7"><path d="M104 266 l6 -10 l6 10z"/><path d="M1164 266 l6 -10 l6 10z"/></g>""")
    # events travelling EDS -> Kafka -> Falcon
    for i in range(3):
        out.append(f'  <circle r="4.5" fill="{c_eds}"><animateMotion dur="2.4s" begin="{i * 0.8}s" repeatCount="indefinite" path="{e1}"/></circle>')
        out.append(f'  <circle r="4.5" fill="{c_fal}"><animateMotion dur="2.4s" begin="{i * 0.8 + 0.4}s" repeatCount="indefinite" path="{e2}"/></circle>')
    # edge labels
    out.append(f"""  <g class="m" font-size="11.5">
    <text x="372" y="376" fill="{c_eds}" text-anchor="end">card-swipes</text>
    <text x="870" y="300" fill="{c_fal}" text-anchor="end">card-swipes-approved</text>
    <text x="470" y="178" fill="{c_ers}" text-anchor="middle">may publish</text>
    <text x="810" y="178" fill="{c_ers}" text-anchor="middle">may read</text>
    <text x="126" y="284" fill="{fg2}">database · secrets</text>
    <text x="126" y="301" fill="{fg2}">sign-in · releases</text>
    <text x="1154" y="284" fill="{fg2}" text-anchor="end">pods · logs</text>
    <text x="1154" y="301" fill="{fg2}" text-anchor="end">topics · lag</text>
    <text x="1224" y="512" fill="{c_hawk}" text-anchor="end">watches topics, writes test events</text>
  </g>""")
    # nodes
    out.append(node(theme, 300, 188, 220, 70, "EDS", "validate swipes", "#0077b6", 0))
    out.append(node(theme, 640, 188, 220, 70, "ERS", "who may read what", "#ad5700", .5))
    out.append(node(theme, 980, 188, 220, 70, "Falcon", "spending, masked", "#4a7a12", 1))
    # Kafka
    out.append(f"""  <g transform="translate(480 360)"><rect width="320" height="64" rx="32" fill="{theme['panel']}" stroke="{fg2}" stroke-opacity="0.5"/>
    <circle cx="36" cy="32" r="9" fill="none" stroke="{tc(theme, '#2e5cc7')}" stroke-width="2.5" class="pulse"/>
    <circle cx="60" cy="32" r="9" fill="none" stroke="{c_hawk}" stroke-width="2.5" class="pulse" style="animation-delay:.6s"/>
    <circle cx="84" cy="32" r="9" fill="none" stroke="{tc(theme, '#0f7a66')}" stroke-width="2.5" class="pulse" style="animation-delay:1.2s"/>
    <text x="108" y="29" class="t" font-size="17" font-weight="700" fill="{fg}">Kafka · Strimzi</text>
    <text x="108" y="47" class="m" font-size="11.5" fill="{fg2}">3 brokers · KRaft</text></g>""")
    services = [("PGaas", "a database per app", "#2e5cc7"), ("Vault Manager", "write-only secrets", "#8a5a12"),
                ("Heimdall", "OIDC sign-in", "#0f7a66"), ("RPaaS", "release + RFC", "#0f7686"),
                ("Red Skull", "pods, logs, map", "#c4314b"), ("Hawkeye", "topics, lag, flow", "#7847bd"),
                ("Bifrost", "every app, one page", "#00809e")]
    for i, (n, r, c) in enumerate(services):
        out.append(node(theme, 126 + i * 171.3, 570, 158, 84, n, r, c, i * .4))
    return svg(theme, W, H, "Platform map: EDS, ERS and Falcon in product-dev; PGaas, Vault Manager, Heimdall, RPaaS, Red Skull, Hawkeye, Bifrost and Kafka in infra-dev; card swipes flow from EDS through Kafka to Falcon", "\n".join(out))


# ---------------------------------------------------------------- section headers

def section(theme, num, title, sub, raw_color):
    color = tc(theme, raw_color)
    W, H = 1280, 96
    body = f"""  <rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" rx="16" fill="url(#grid)"/>
  <text x="28" y="70" class="m" font-size="64" font-weight="800" fill="none" stroke="{color}" stroke-opacity="0.7" stroke-width="1.5">{num}</text>
  <text x="132" y="44" class="t" font-size="26" font-weight="800" fill="{theme['fg']}">{esc(title)}</text>
  <text x="132" y="70" class="t" font-size="15" fill="{theme['muted']}">{esc(sub)}</text>
  <rect x="132" y="82" width="1120" height="2" rx="1" fill="{color}" fill-opacity="0.25"/>
  <rect x="132" y="82" width="120" height="2" rx="1" fill="{color}"/>"""
    return svg(theme, W, H, f"{num} {title}: {sub}", body)


# ---------------------------------------------------------------- project cards

def _encode_shot_pil(path):
    from PIL import Image

    with Image.open(path) as img:
        img = img.convert("RGB")
        tw, th = 776, 485
        scale = max(tw / img.width, th / img.height)
        nw, nh = round(img.width * scale), round(img.height * scale)
        img = img.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - tw) // 2
        img = img.crop((left, 0, left + tw, th))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=78, optimize=True)
        return buf.getvalue()


def shot_uri(key):
    if key in _SHOT_CACHE:
        return _SHOT_CACHE[key]
    path = SHOTS / f"{key}.png"
    if shutil.which("magick"):
        jpg = subprocess.run(
            ["magick", str(path), "-resize", "776x485^", "-gravity", "north",
             "-extent", "776x485", "-strip", "-quality", "78", "jpg:-"],
            check=True, capture_output=True,
        ).stdout
    else:
        jpg = _encode_shot_pil(path)
    uri = "data:image/jpeg;base64," + base64.b64encode(jpg).decode()
    _SHOT_CACHE[key] = uri
    return uri


def card(theme, key, name, repo, raw_color, ns, desc, stack_items):
    color = tc(theme, raw_color)
    W, H = 420, 452
    lines = textwrap.wrap(desc, 52)
    assert len(lines) <= 3, (name, lines)
    is_dark = theme is THEMES["dark"]
    out = [f'  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="{theme["bg2"]}" stroke="{theme["line"]}"/>',
           f'  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="url(#grid)"/>',
           f'  <rect x="24" y="0.5" width="72" height="3" rx="1.5" fill="{color}"/>',
           f'  <text x="24" y="34" class="m" font-size="11.5" fill="{color}">{esc(ns)}</text>',
           f'  <circle cx="{W - 28}" cy="30" r="4.5" fill="{color}" class="pulse"/>',
           f'  <text x="24" y="66" class="t" font-size="25" font-weight="800" fill="{theme["fg"]}">{esc(name)}<tspan fill="{color}"> ↗</tspan></text>',
           f'  <clipPath id="c-{key}"><rect x="16" y="82" width="388" height="242.5" rx="10"/></clipPath>',
           f'  <image x="16" y="82" width="388" height="242.5" preserveAspectRatio="xMidYMin slice" clip-path="url(#c-{key})" href="{shot_uri(key)}"/>',
           f'  <rect x="16.5" y="82.5" width="387" height="241.5" rx="10" fill="none" stroke="{color}" stroke-opacity="0.35"/>']
    for i, l in enumerate(lines):
        out.append(f'  <text x="24" y="{352 + i * 20}" class="t" font-size="14" fill="{theme["fg2"]}">{esc(l)}</text>')
    x = 24
    for s in stack_items:
        w, g = chip(
            x, 412, s, color, size=11, pad=9, h=22,
            fill_opacity=0.14 if is_dark else 0.12,
            stroke_opacity=0.45,
        )
        out.append("  " + g)
        x += w + 6
    return svg(theme, W, H, f"{name}: {desc}", "\n".join(out))


# ---------------------------------------------------------------- tech stack as layers

def stack(theme):
    W = 1280
    groups = [
        ("backend", "#7847bd", "Java 25 · Spring Boot 4 · Node.js"),
        ("frontend", "#0077b6", "React · TypeScript · Vite"),
        ("data", "#8a5a12", "PostgreSQL · Kafka · Flyway"),
        ("platform", "#2e5cc7", "Kubernetes · Kustomize · Strimzi"),
        ("delivery", "#2f7a1c", "Jenkins · Nexus · GitHub Actions"),
        ("integrations", "#c4314b", "OIDC · ServiceNow · OpenAPI"),
    ]
    cols, bw, bh, gap, top = 3, 392, 52, 12, 68
    H = top + 2 * bh + gap + 28
    out = [f'  <rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>', f'  <rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>',
           f'  <text x="40" y="46" class="t" font-size="22" font-weight="800" fill="{theme["fg"]}">Built with</text>']
    for i, (name, raw_color, items) in enumerate(groups):
        color = tc(theme, raw_color)
        x, y = 40 + (i % cols) * (bw + gap), top + (i // cols) * (bh + gap)
        out.append(f'  <g><rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="12" fill="{theme["panel"]}" stroke="{color}" stroke-opacity="0.35"/>'
                   f'<rect x="{x}" y="{y + 13}" width="3" height="26" rx="1.5" fill="{color}"/>'
                   f'<text x="{x + 20}" y="{y + 31}" class="m" font-size="12.5" font-weight="700" fill="{color}">{name}</text>'
                   f'<text x="{x + 130}" y="{y + 31}" class="t" font-size="14" fill="{theme["fg2"]}">{esc(items)}</text></g>')
    return svg(theme, W, H, "Built with: Java 25, Spring Boot 4, Node.js; React, TypeScript, Vite; PostgreSQL, Kafka, Flyway; Kubernetes, Kustomize, Strimzi; Jenkins, Nexus, GitHub Actions; OIDC, ServiceNow, OpenAPI", "\n".join(out))


def render_theme(name, theme):
    out_dir = theme["out"]
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "hero.svg": hero(theme),
        "map.svg": platform_map(theme),
        "section-1.svg": section(theme, "01", "Set up an app", "A database, its secrets and a sign-in page, without writing setup code", "#2e5cc7"),
        "section-2.svg": section(theme, "02", "Ship and watch it", "From release approval to the running pods and the Kafka cluster", "#c4314b"),
        "section-3.svg": section(theme, "03", "Events flow through", "A card-swipe pipeline on Kafka: validate, grant access, use what was approved", "#0077b6"),
        "section-4.svg": section(theme, "04", "Find and run it", "One page with every app on the cluster, and a console for the Docker engine under it", "#00809e"),
        "stack.svg": stack(theme),
    }
    for p in PROJECTS:
        files[f"card-{p[0]}.svg"] = card(theme, *p)
    for filename, content in files.items():
        (out_dir / filename).write_text(content)
        print(f"{name:5} {filename:28} {len(content) // 1024:5} KiB")


def main():
    for name, theme in THEMES.items():
        render_theme(name, theme)


if __name__ == "__main__":
    main()
