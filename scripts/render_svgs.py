#!/usr/bin/env python3
"""Draws the profile README's SVG panels into assets/svg/.

Run from the repo root: python3 scripts/render_svgs.py (needs ImageMagick's `magick` to shrink the screenshots that
the project cards embed). GitHub shows SVGs as images: no scripts, no external files, links don't work inside them, so
each card is its own SVG and the README wraps it in a link. Screenshots are embedded as data URIs.
"""
import base64
import html
import pathlib
import subprocess
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "svg"
SHOTS = ROOT / "assets" / "projects"

# Light theme: readable on both GitHub themes. Accents are darkened so text in them keeps a 4.5:1 contrast.
BG, BG2, PANEL, LINE = "#f6f8fb", "#eef2f7", "#ffffff", "#d0d7e2"
FG, FG2, MUTED = "#1f2335", "#3b4261", "#5a6380"
SANS = "-apple-system, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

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

GRID = f"""<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="#2e5cc7" stroke-opacity="0.07" stroke-width="1"/>
    </pattern>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#2e5cc7"/><stop offset="0.5" stop-color="#7847bd"/><stop offset="1" stop-color="#0f7a66"/>
    </linearGradient>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG}"/><stop offset="0.6" stop-color="{BG2}"/><stop offset="1" stop-color="#e3eaf5"/>
    </linearGradient>"""

PROJECTS = [
    # key, name, repo, colour, namespace + role, description, stack, screenshot alt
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

TOOLS = [
    ("ultron", "Ultron", "#2e5cc7", "builds a service, publishes JAR + image to Nexus", "Jenkins · Nexus"),
    ("k8s-learning", "k8s-learning", "#0f7a66", "hands-on Kubernetes notes with diagrams", "kind · Kustomize"),
    ("docker-image-cert-scanner", "cert-scanner", "#8a5a12", "finds X.509 certificates inside Docker images", "Actions · OpenSSL"),
    ("c-sysinfo-fetch", "c-sysinfo-fetch", "#c4314b", "a small neofetch-style system info tool", "C · Linux"),
]


def esc(s):
    return html.escape(s, quote=True)


def svg(w, h, label, body, extra_defs=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <defs>
    {GRID}
    {extra_defs}
    <style>{STYLE}
    </style>
  </defs>
{body}
</svg>
"""


def chip(x, y, text, color, size=12, pad=10, h=24):
    w = int(len(text) * size * 0.62) + pad * 2
    return w, (f'<g transform="translate({x} {y})"><rect width="{w}" height="{h}" rx="{h // 2}" fill="{color}" fill-opacity="0.12" '
               f'stroke="{color}" stroke-opacity="0.45"/><text x="{pad}" y="{h / 2 + size * 0.36:.1f}" class="m" font-size="{size}" '
               f'fill="{color}">{esc(text)}</text></g>')


# ---------------------------------------------------------------- hero: a terminal listing the platform

def hero():
    W, H = 1280, 440
    rows = [
        ("bifrost", "infra-dev", "app portal", "#00809e"),
        ("pgaas", "infra-dev", "databases", "#2e5cc7"),
        ("vault-manager", "infra-dev", "secrets", "#8a5a12"),
        ("heimdall", "infra-dev", "sign-in (OIDC)", "#0f7a66"),
        ("rpaas", "infra-dev", "releases + RFC", "#0f7686"),
        ("red-skull", "infra-dev", "pods, logs, map", "#c4314b"),
        ("hawkeye", "infra-dev", "kafka console", "#7847bd"),
        ("kafka", "infra-dev", "3 brokers, KRaft", FG2),
        ("eds", "product-dev", "validate swipes", "#0077b6"),
        ("ers", "product-dev", "event access", "#ad5700"),
        ("falcon", "product-dev", "spending", "#4a7a12"),
    ]
    tx, ty, tw, th = 610, 32, 630, 384
    out = [f'  <rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>',
           f'  <rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>']
    # left: about me
    out.append(f"""  <text x="56" y="80" class="m" font-size="14" fill="{MUTED}"><tspan fill="#2f7a1c">$</tspan> whoami</text>
  <text x="56" y="132" class="t" font-size="40" font-weight="800" fill="url(#accent)">Senior Software Engineer</text>
  <text x="56" y="180" class="t" font-size="40" font-weight="800" fill="{FG}"><tspan fill="#7847bd">@</tspan> IntraEdge</text>
  <text x="56" y="222" class="t" font-size="18" fill="{FG2}">Java &amp; Spring Boot developer with 7+ years of</text>
  <text x="56" y="248" class="t" font-size="18" fill="{FG2}">experience building scalable backends. On the right:</text>
  <text x="56" y="274" class="t" font-size="18" fill="{FG2}">the developer platform I built and run on kind.</text>""")
    stats = [("7+", "years"), ("Java", "Spring Boot"), ("11", "services"), ("1", "kind cluster")]
    for i, (n, l) in enumerate(stats):
        x = 56 + i * 132
        out.append(f'  <g transform="translate({x} 312)"><rect width="120" height="64" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
                   f'<text x="14" y="32" class="m" font-size="24" font-weight="700" fill="{FG}">{n}</text>'
                   f'<text x="14" y="52" class="m" font-size="12" fill="{MUTED}">{esc(l)}</text></g>')
    # right: the terminal
    out.append(f"""  <g transform="translate({tx} {ty})">
    <rect width="{tw}" height="{th}" rx="12" fill="#ffffff" stroke="{LINE}"/>
    <path d="M0 12a12 12 0 0 1 12-12h{tw - 24}a12 12 0 0 1 12 12v22H0z" fill="{PANEL}"/>
    <circle cx="20" cy="17" r="5.5" fill="#c4314b"/><circle cx="38" cy="17" r="5.5" fill="#8a5a12"/><circle cx="56" cy="17" r="5.5" fill="#2f7a1c"/>
    <text x="{tw / 2}" y="22" class="m" font-size="12" fill="{MUTED}" text-anchor="middle">kubectl · kind-learn</text>
    <g class="m" font-size="13">
      <text x="18" y="62" fill="{FG}"><tspan fill="#2f7a1c">$</tspan> kubectl get apps -n infra-dev,product-dev</text>
      <text x="18" y="88" fill="{MUTED}">NAME</text><text x="190" y="88" fill="{MUTED}">NAMESPACE</text><text x="330" y="88" fill="{MUTED}">STATUS</text><text x="450" y="88" fill="{MUTED}">ROLE</text>""")
    for i, (name, ns, role, color) in enumerate(rows):
        y = 112 + i * 22
        d = 0.4 + i * 0.18
        out.append(f'      <g class="in" style="animation-delay:{d:.2f}s"><text x="18" y="{y}" fill="{color}">{name}</text>'
                   f'<text x="190" y="{y}" fill="{FG2}">{ns}</text>'
                   f'<circle cx="335" cy="{y - 4.5}" r="3.5" fill="#2f7a1c" class="pulse" style="animation-delay:{i * 0.3:.1f}s"/>'
                   f'<text x="346" y="{y}" fill="#2f7a1c">Running</text><text x="450" y="{y}" fill="{FG2}">{role}</text></g>')
    y = 112 + len(rows) * 22 + 6
    out.append(f"""      <g class="in" style="animation-delay:{0.4 + len(rows) * 0.18 + 0.2:.2f}s"><text x="18" y="{y}" fill="{FG}"><tspan fill="#2f7a1c">$</tspan> </text><rect x="34" y="{y - 12}" width="8" height="15" fill="{FG}" class="blink"/></g>
    </g>
  </g>""")
    return svg(W, H, "Senior Software Engineer at IntraEdge: Java and Spring Boot developer with 7+ years of experience building scalable backends. Beside it, the internal developer platform: eleven services on one kind cluster, listed like kubectl output", "\n".join(out))


# ---------------------------------------------------------------- the platform map

def node(cx, cy, w, h, name, role, color, delay=0.0):
    x, y = cx - w / 2, cy - h / 2
    return (f'  <g transform="translate({x} {y})"><rect width="{w}" height="{h}" rx="12" fill="{PANEL}" stroke="{color}" stroke-opacity="0.55"/>'
            f'<rect x="0" y="12" width="3" height="{h - 24}" rx="1.5" fill="{color}"/>'
            f'<circle cx="{w - 16}" cy="16" r="4" fill="{color}" class="pulse" style="animation-delay:{delay:.1f}s"/>'
            f'<text x="18" y="{h / 2 - 2}" class="t" font-size="17" font-weight="700" fill="{FG}">{esc(name)}</text>'
            f'<text x="18" y="{h / 2 + 18}" class="m" font-size="11.5" fill="{color}">{esc(role)}</text></g>')


def platform_map():
    W, H = 1280, 680
    out = [f'  <rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>', f'  <rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>',
           f'  <text x="40" y="52" class="m" font-size="13" fill="{MUTED}">// how it fits together</text>',
           f'  <text x="40" y="82" class="t" font-size="26" font-weight="800" fill="{FG}">One cluster, two namespaces, events flowing through</text>']
    # zones
    out.append(f'  <rect x="40" y="108" width="1200" height="150" rx="16" fill="#0077b6" fill-opacity="0.04" stroke="#0077b6" stroke-opacity="0.35" stroke-dasharray="5 6"/>')
    out.append(f'  <text x="60" y="132" class="m" font-size="12" fill="#0077b6">namespace/product-dev · the apps</text>')
    out.append(f'  <rect x="40" y="318" width="1200" height="330" rx="16" fill="#7847bd" fill-opacity="0.04" stroke="#7847bd" stroke-opacity="0.35" stroke-dasharray="5 6"/>')
    out.append(f'  <text x="60" y="342" class="m" font-size="12" fill="#7847bd">namespace/infra-dev · the platform</text>')
    # edges (under the nodes)
    e1 = "M300 223 C300 330 400 392 480 392"
    e2 = "M800 392 C880 392 980 330 980 223"
    e3 = "M982 528 C982 470 800 470 760 424"
    out.append(f"""  <g fill="none" stroke-width="2">
    <path d="{e1}" stroke="#0077b6" stroke-opacity="0.6"/>
    <path d="{e2}" stroke="#4a7a12" stroke-opacity="0.6"/>
    <path d="{e3}" stroke="#7847bd" stroke-opacity="0.55" class="flow"/>
    <path d="M410 188 H530" stroke="#ad5700" stroke-opacity="0.6" class="flow"/>
    <path d="M870 188 H750" stroke="#ad5700" stroke-opacity="0.6" class="flow"/>
    <path d="M110 318 V258" stroke="{FG2}" stroke-opacity="0.5" class="flow"/>
    <path d="M1170 318 V258" stroke="{FG2}" stroke-opacity="0.5" class="flow"/>
  </g>
  <g fill="{FG2}" fill-opacity="0.7"><path d="M104 266 l6 -10 l6 10z"/><path d="M1164 266 l6 -10 l6 10z"/></g>""")
    # events travelling EDS -> Kafka -> Falcon
    for i in range(3):
        out.append(f'  <circle r="4.5" fill="#0077b6"><animateMotion dur="2.4s" begin="{i * 0.8}s" repeatCount="indefinite" path="{e1}"/></circle>')
        out.append(f'  <circle r="4.5" fill="#4a7a12"><animateMotion dur="2.4s" begin="{i * 0.8 + 0.4}s" repeatCount="indefinite" path="{e2}"/></circle>')
    # edge labels
    out.append(f"""  <g class="m" font-size="11.5">
    <text x="372" y="376" fill="#0077b6" text-anchor="end">card-swipes</text>
    <text x="870" y="300" fill="#4a7a12" text-anchor="end">card-swipes-approved</text>
    <text x="470" y="178" fill="#ad5700" text-anchor="middle">may publish</text>
    <text x="810" y="178" fill="#ad5700" text-anchor="middle">may read</text>
    <text x="126" y="284" fill="{FG2}">database · secrets</text>
    <text x="126" y="301" fill="{FG2}">sign-in · releases</text>
    <text x="1154" y="284" fill="{FG2}" text-anchor="end">pods · logs</text>
    <text x="1154" y="301" fill="{FG2}" text-anchor="end">topics · lag</text>
    <text x="994" y="512" fill="#7847bd">watches topics, writes test events</text>
  </g>""")
    # nodes
    out.append(node(300, 188, 220, 70, "EDS", "validate swipes", "#0077b6", 0))
    out.append(node(640, 188, 220, 70, "ERS", "who may read what", "#ad5700", .5))
    out.append(node(980, 188, 220, 70, "Falcon", "spending, masked", "#4a7a12", 1))
    # Kafka
    out.append(f"""  <g transform="translate(480 360)"><rect width="320" height="64" rx="32" fill="#ffffff" stroke="{FG2}" stroke-opacity="0.5"/>
    <circle cx="36" cy="32" r="9" fill="none" stroke="#2e5cc7" stroke-width="2.5" class="pulse"/>
    <circle cx="60" cy="32" r="9" fill="none" stroke="#7847bd" stroke-width="2.5" class="pulse" style="animation-delay:.6s"/>
    <circle cx="84" cy="32" r="9" fill="none" stroke="#0f7a66" stroke-width="2.5" class="pulse" style="animation-delay:1.2s"/>
    <text x="108" y="29" class="t" font-size="17" font-weight="700" fill="{FG}">Kafka · Strimzi</text>
    <text x="108" y="47" class="m" font-size="11.5" fill="{FG2}">3 brokers · KRaft</text></g>""")
    services = [("PGaas", "a database per app", "#2e5cc7"), ("Vault Manager", "write-only secrets", "#8a5a12"),
                ("Heimdall", "OIDC sign-in", "#0f7a66"), ("RPaaS", "release + RFC", "#0f7686"),
                ("Red Skull", "pods, logs, map", "#c4314b"), ("Hawkeye", "topics, lag, flow", "#7847bd"),
                ("Bifrost", "every app, one page", "#00809e")]
    for i, (n, r, c) in enumerate(services):
        out.append(node(126 + i * 171.3, 570, 158, 84, n, r, c, i * .4))
    return svg(W, H, "Platform map: EDS, ERS and Falcon in product-dev; PGaas, Vault Manager, Heimdall, RPaaS, Red Skull, Hawkeye, Bifrost and Kafka in infra-dev; card swipes flow from EDS through Kafka to Falcon", "\n".join(out))


# ---------------------------------------------------------------- section headers

def section(num, title, sub, color):
    W, H = 1280, 96
    body = f"""  <rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" rx="16" fill="url(#grid)"/>
  <text x="28" y="70" class="m" font-size="64" font-weight="800" fill="none" stroke="{color}" stroke-opacity="0.7" stroke-width="1.5">{num}</text>
  <text x="132" y="44" class="t" font-size="26" font-weight="800" fill="{FG}">{esc(title)}</text>
  <text x="132" y="70" class="t" font-size="15" fill="#5a6380">{esc(sub)}</text>
  <rect x="132" y="82" width="1120" height="2" rx="1" fill="{color}" fill-opacity="0.25"/>
  <rect x="132" y="82" width="120" height="2" rx="1" fill="{color}"/>"""
    return svg(W, H, f"{num} {title}: {sub}", body)


# ---------------------------------------------------------------- project cards

def shot_uri(key):
    jpg = subprocess.run(["magick", str(SHOTS / f"{key}.png"), "-resize", "776x485^", "-gravity", "north", "-extent", "776x485",
                          "-strip", "-quality", "78", "jpg:-"], check=True, capture_output=True).stdout
    return "data:image/jpeg;base64," + base64.b64encode(jpg).decode()


def card(key, name, repo, color, ns, desc, stack):
    W, H = 420, 452
    lines = textwrap.wrap(desc, 52)
    assert len(lines) <= 3, (name, lines)
    out = [f'  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="{BG2}" stroke="{LINE}"/>',
           f'  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="url(#grid)"/>',
           f'  <rect x="24" y="0.5" width="72" height="3" rx="1.5" fill="{color}"/>',
           f'  <text x="24" y="34" class="m" font-size="11.5" fill="{color}">{esc(ns)}</text>',
           f'  <circle cx="{W - 28}" cy="30" r="4.5" fill="{color}" class="pulse"/>',
           f'  <text x="24" y="66" class="t" font-size="25" font-weight="800" fill="{FG}">{esc(name)}<tspan fill="{color}"> ↗</tspan></text>',
           f'  <clipPath id="c-{key}"><rect x="16" y="82" width="388" height="242.5" rx="10"/></clipPath>',
           f'  <image x="16" y="82" width="388" height="242.5" preserveAspectRatio="xMidYMin slice" clip-path="url(#c-{key})" href="{shot_uri(key)}"/>',
           f'  <rect x="16.5" y="82.5" width="387" height="241.5" rx="10" fill="none" stroke="{color}" stroke-opacity="0.35"/>']
    for i, l in enumerate(lines):
        out.append(f'  <text x="24" y="{352 + i * 20}" class="t" font-size="14" fill="{FG2}">{esc(l)}</text>')
    x = 24
    for s in stack:
        w, g = chip(x, 412, s, color, size=11, pad=9, h=22)
        out.append("  " + g)
        x += w + 6
    return svg(W, H, f"{name}: {desc}", "\n".join(out))


def tool(key, name, color, what, stack):
    W, H = 300, 132
    lines = textwrap.wrap(what, 36)
    out = [f'  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{BG2}" stroke="{LINE}"/>',
           f'  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="url(#grid)"/>',
           f'  <text x="20" y="36" class="m" font-size="16" font-weight="700" fill="{color}">{esc(name)}<tspan fill="{MUTED}"> ↗</tspan></text>']
    for i, l in enumerate(lines[:2]):
        out.append(f'  <text x="20" y="{64 + i * 19}" class="t" font-size="13.5" fill="{FG2}">{esc(l)}</text>')
    out.append(f'  <text x="20" y="114" class="m" font-size="11.5" fill="{MUTED}">{esc(stack)}</text>')
    return svg(W, H, f"{name}: {what}", "\n".join(out))


# ---------------------------------------------------------------- tech stack as layers

def stack():
    W = 1280
    layers = [
        ("delivery", "#2f7a1c", ["Jenkins", "Nexus (Maven + Docker)", "GitHub Actions", "release PRs + changelogs"]),
        ("frontend", "#0077b6", ["React 18/19", "TypeScript", "Vite", "TanStack Query", "dark + light themes"]),
        ("backend", "#7847bd", ["Java 21–25", "Spring Boot 3.5 / 4", "Spring Security", "Spring Authorization Server", "Node.js + Express"]),
        ("data", "#8a5a12", ["PostgreSQL 17", "Kafka 4 (KRaft)", "Flyway", "Testcontainers", "HikariCP"]),
        ("platform", "#2e5cc7", ["Kubernetes on kind", "Kustomize overlays", "Strimzi", "native sidecars", "RBAC + NetworkPolicies"]),
        ("integrations", "#c4314b", ["ServiceNow Change API", "Kubernetes API", "OpenID Connect", "OpenAPI"]),
    ]
    top, step = 112, 62
    H = top + len(layers) * step + 28
    out = [f'  <rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>', f'  <rect width="{W}" height="{H}" rx="18" fill="url(#grid)"/>',
           f'  <text x="40" y="52" class="m" font-size="13" fill="{MUTED}">// the stack, layer by layer</text>',
           f'  <text x="40" y="82" class="t" font-size="26" font-weight="800" fill="{FG}">What it is built with</text>']
    for i, (name, color, items) in enumerate(layers):
        y = top + i * step
        indent = 40 + i * 10
        out.append(f'  <g><rect x="{indent}" y="{y}" width="{W - 2 * indent}" height="50" rx="12" fill="{PANEL}" stroke="{color}" stroke-opacity="0.35"/>'
                   f'<rect x="{indent}" y="{y + 12}" width="3" height="26" rx="1.5" fill="{color}"/>'
                   f'<text x="{indent + 22}" y="{y + 31}" class="m" font-size="13" font-weight="700" fill="{color}">{name}</text>')
        x = indent + 150
        for it in items:
            w, g = chip(x, y + 13, it, color, size=11.5, pad=10, h=24)
            out.append("  " + g)
            x += w + 8
        out.append("  </g>")
    return svg(W, H, "Tech stack: delivery, frontend, backend, data, platform and integrations", "\n".join(out))


# ---------------------------------------------------------------- footer status bar

def footer():
    W, H = 1280, 64
    items = [("#2f7a1c", "11/11 running"), ("#2e5cc7", "infra-dev"), ("#0077b6", "product-dev"), ("#7847bd", "kafka · 3 brokers"),
             ("#0f7a66", "sign-in · heimdall"), ("#8a5a12", "secrets · vault")]
    out = [f'  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{BG2}" stroke="{LINE}"/>']
    x = 28
    for i, (c, t) in enumerate(items):
        out.append(f'  <circle cx="{x}" cy="32" r="4.5" fill="{c}" class="pulse" style="animation-delay:{i * .4:.1f}s"/>'
                   f'<text x="{x + 12}" y="37" class="m" font-size="13" fill="{FG2}">{esc(t)}</text>')
        x += 24 + int(len(t) * 13 * 0.62) + 28
    out.append(f'  <text x="{W - 28}" y="37" class="m" font-size="13" fill="{MUTED}" text-anchor="end">built and run on kind <tspan class="blink" fill="{FG}">▍</tspan></text>')
    return svg(W, H, "Status: all eleven services running on kind in infra-dev and product-dev", "\n".join(out))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "hero.svg": hero(),
        "map.svg": platform_map(),
        "section-1.svg": section("01", "Set up an app", "A database, its secrets and a sign-in page, without writing setup code", "#2e5cc7"),
        "section-2.svg": section("02", "Ship and watch it", "From release approval to the running pods and the Kafka cluster", "#c4314b"),
        "section-3.svg": section("03", "Events flow through", "A card-swipe pipeline on Kafka: validate, grant access, use what was approved", "#0077b6"),
        "section-4.svg": section("04", "Find and run it", "One page with every app on the cluster, and a console for the Docker engine under it", "#00809e"),
        "section-5.svg": section("05", "More tools", "Smaller things built along the way", "#2f7a1c"),
        "stack.svg": stack(),
        "footer.svg": footer(),
    }
    for p in PROJECTS:
        files[f"card-{p[0]}.svg"] = card(*p)
    for t in TOOLS:
        files[f"tool-{t[0]}.svg"] = tool(*t)
    for name, content in files.items():
        (OUT / name).write_text(content)
        print(f"{name:32} {len(content) // 1024:5} KiB")


if __name__ == "__main__":
    main()
