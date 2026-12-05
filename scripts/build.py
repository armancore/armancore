"""Builds the profile README's SVG cards (light + dark) into assets/.

Run: python scripts/build.py
"""
import json
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
W = 900

# logo paths + brand colours from Simple Icons (CC0), keyed by stack label
ICONS = json.loads((Path(__file__).resolve().parent / "icons.json").read_text(encoding="utf-8"))

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Code', Consolas, 'Liberation Mono', monospace"

# cards sit on GitHub's own page colours; text and the one amber accent come from the logo
THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", ink="#f4f1ed", muted="#9da3ab", faint="#21262d",
                 accent="#f5a344", chip="#161b22", star="#f5a344"),
    "light": dict(bg="#ffffff", border="#d0d7de", ink="#191511", muted="#656d76", faint="#eaeef2",
                  accent="#df6100", chip="#f6f8fa", star="#df6100"),
}

STYLE = """<style>
@keyframes glow{0%,24%,100%{opacity:1}12%{opacity:.4}}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
.d{animation:glow 6s ease-in-out infinite}
.caret{animation:blink 1.1s steps(1) infinite}
@keyframes tw{0%,100%{opacity:.15}50%{opacity:.8}}
.tw{animation:tw 4.5s ease-in-out infinite}
@keyframes shoot{0%{transform:translate(0,0);opacity:0}1.5%{opacity:1}7%{transform:translate(240px,80px);opacity:0}100%{transform:translate(240px,80px);opacity:0}}
.shoot{animation:shoot 11s ease-out infinite}
@keyframes ping{0%{transform:scale(.2);opacity:.9}100%{transform:scale(1);opacity:0}}
.ping{transform-box:fill-box;transform-origin:center;animation:ping 3s ease-out infinite}
@media (prefers-reduced-motion:reduce){.d,.caret,.tw,.shoot,.ping{animation:none}.shoot{opacity:0}}
</style>"""

# The logo: an Archivo Bold "A" (font units, 1000/em, y up) inside a tilted orbit,
# with a four-point star travelling round it, the same mark as the portfolio navbar.
A_PATH = ("M6 0 270 686H454L718 0H557L508 135H209L160 0ZM252 255H465L404 424Q400 435 394.5 450.5"
          "Q389 466 383 485Q377 504 371.5 522.5Q366 541 361 556H355Q350 537 342 511.5Q334 486 326 462.5"
          "Q318 439 313 424Z")
STAR_PATH = "M12 0 L14 10 L24 12 L14 14 L12 24 L10 14 L0 12 L10 10 Z"
RX, RY, TILT, STAR = 920, 280, -14, 330

def svg(h, body, t, frame=True):
    rect = (f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}"/>'
            if frame else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">'
            f'{STYLE}{rect}{body}</svg>')


def text(x, y, s, t, size=15, color="ink", font=SANS, weight=400, anchor="start", spacing=0):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{t.get(color, color)}" text-anchor="{anchor}" letter-spacing="{spacing}">{escape(s)}</text>')


def chip_w(s, size=12):
    return len(s) * size * 0.62 + 22


def chip(x, y, s, t, size=12):
    w = chip_w(s, size)
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="24" rx="6" fill="{t["chip"]}" stroke="{t["border"]}"/>'
            + text(x + w / 2, y + 16, s, t, size, "muted", MONO, anchor="middle")), w


def mark(cx, cy, scale, t, uid, stroke=1.4, animate=True):
    """The orbit logo centred on (cx, cy); scale is pixels per font unit."""
    orbit = f"M{RX} 0 A{RX} {RY} 0 1 1 {-RX} 0 A{RX} {RY} 0 1 1 {RX} 0"
    star_at = f"translate({-RX * 0.5:.0f} {RY * 0.87:.0f})"  # resting spot on the near side
    motion = (f'<animateMotion dur="6s" repeatCount="indefinite" path="{orbit}"/>' if animate else "")
    star = (f'<g transform="{"" if animate else star_at}">{motion}'
            f'<path d="{STAR_PATH}" transform="rotate({-TILT}) translate({-STAR / 2} {-STAR / 2}) scale({STAR / 24:.3f})" '
            f'fill="{t["star"]}"/></g>')
    sw = stroke / scale

    def half(side, opacity, color):
        return (f'<g clip-path="url(#{uid}-{side})"><ellipse rx="{RX}" ry="{RY}" fill="none" stroke="{t[color]}" '
                f'stroke-opacity="{opacity}" stroke-width="{sw:.1f}"/>{star}</g>')

    return (f'<defs><clipPath id="{uid}-far"><rect x="-3000" y="-3000" width="6000" height="3000"/></clipPath>'
            f'<clipPath id="{uid}-near"><rect x="-3000" y="0" width="6000" height="3000"/></clipPath></defs>'
            f'<g transform="translate({cx} {cy}) scale({scale})">'
            f'<g transform="rotate({TILT})">{half("far", 0.5, "muted")}</g>'
            f'<path d="{A_PATH}" transform="translate(-362 330) scale(1 -1)" fill="{t["ink"]}"/>'
            f'<g transform="rotate({TILT})">{half("near", 0.9, "ink")}</g></g>')

def sky(seed, n, box, t, twinkle=4):
    """A few faint star dots inside box (x0, y0, x1, y1); some of them twinkle."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    out = []
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r = rnd.choice([0.8, 0.9, 1.1, 1.4])
        if i < twinkle:
            out.append(f'<circle class="tw" style="animation-delay:{rnd.uniform(0, 4.5):.1f}s" cx="{x:.0f}" cy="{y:.0f}" '
                       f'r="{r + 0.3}" fill="{t["ink"]}"/>')
        else:
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{t["muted"]}" opacity="0.45"/>')
    return "".join(out)


def ring_path(rx, ry, start=0):
    """Closed elliptical path starting at angle `start` (degrees), for animateMotion."""
    a = math.radians(start)
    x, y = rx * math.cos(a), ry * math.sin(a)
    return f"M{x:.1f} {y:.1f} A{rx} {ry} 0 1 1 {-x:.1f} {-y:.1f} A{rx} {ry} 0 1 1 {x:.1f} {y:.1f}"


def planet(rx, ry, t, start, dur, r=3, color="accent", animate=True):
    """A dot travelling round an orbit of radii rx, ry (centred on 0, 0)."""
    a = math.radians(start)
    if not animate:
        return f'<circle cx="{rx * math.cos(a):.1f}" cy="{ry * math.sin(a):.1f}" r="{r}" fill="{t[color]}"/>'
    return (f'<circle r="{r}" fill="{t[color]}"><animateMotion dur="{dur}s" repeatCount="indefinite" '
            f'path="{ring_path(rx, ry, start)}"/></circle>')


def orbit_glyph(cx, cy, rx, t, phase, dur, core=2.2, ring_color="muted", animate=True):
    """A tiny orbit diagram: a core dot, a tilted ring and a red planet at `phase` degrees."""
    ry = rx * 0.32
    return (f'<g transform="translate({cx} {cy}) rotate({TILT})">'
            f'<ellipse rx="{rx}" ry="{ry:.1f}" fill="none" stroke="{t[ring_color]}" stroke-opacity="0.55"/>'
            f'<circle r="{core}" fill="{t["ink"]}"/>{planet(rx, ry, t, phase, dur, 2.6, animate=animate)}</g>')



def comet(x1, x2, y, t, dur=7, delay=0):
    """A red comet with a fading tail that runs along a straight trail from x1 to x2."""
    uid = f"comet{x1:.0f}{y}"
    return (f'<defs><linearGradient id="{uid}" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity="0.9"/></linearGradient></defs>'
            f'<g opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.08;0.55;0.62;1" '
            f'dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animateMotion path="M{x1:.0f} {y} L{x2:.0f} {y}" keyPoints="0;1;1" keyTimes="0;0.62;1" calcMode="linear" '
            f'dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<rect x="-34" y="-1" width="34" height="2" rx="1" fill="url(#{uid})"/><circle r="2.6" fill="{t["accent"]}"/></g>')


def shooting_star(x, y, t, delay=0):
    """A short streak that crosses the card now and then."""
    uid = f"shoot{x}{y}"
    return (f'<defs><linearGradient id="{uid}" x1="0" y1="0" x2="1" y2="0.33"><stop offset="0" stop-color="{t["ink"]}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{t["ink"]}" stop-opacity="0.9"/></linearGradient></defs>'
            f'<g class="shoot" style="animation-delay:{delay}s"><line x1="{x - 60}" y1="{y - 20}" x2="{x}" y2="{y}" '
            f'stroke="url(#{uid})" stroke-width="1.4" stroke-linecap="round"/><circle cx="{x}" cy="{y}" r="1.4" fill="{t["ink"]}"/></g>')


def solar_system(cx, cy, t, scale=1.0):
    """A red sun with three tilted orbits and their planets, for empty corners."""
    rings, k = [], scale
    for rx, start, dur, r, col in [(34, 40, 9, 2.4, "muted"), (62, 200, 16, 3.2, "accent"), (92, 310, 26, 2.2, "ink")]:
        ry = rx * 0.32
        rings.append(f'<ellipse rx="{rx * k:.1f}" ry="{ry * k:.1f}" fill="none" stroke="{t["muted"]}" stroke-opacity="0.4"'
                     f'{" stroke-dasharray=\"2 6\"" if rx == 92 else ""}/>')
        rings.append(planet(rx * k, ry * k, t, start, dur, r, col))
    return (f'<g transform="translate({cx} {cy}) rotate({TILT})">'
            f'<circle r="{9 * k:.1f}" fill="{t["accent"]}" opacity="0.18"/>'
            f'<circle r="{4.5 * k:.1f}" fill="{t["accent"]}"/>{"".join(rings)}</g>')


def hero(t):
    H, cx, cy = 250, 762, 122
    clip = (f'<defs><clipPath id="hero-card"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="13"/></clipPath>'
            f'<linearGradient id="hero-fade" x1="0" x2="1"><stop offset="0.25" stop-color="{t["bg"]}" stop-opacity="1"/>'
            f'<stop offset="0.62" stop-color="{t["bg"]}" stop-opacity="0"/></linearGradient></defs>')
    # orbits rippling out from the logo; the outer ones fade before they reach the name
    rings = []
    for i, (rx, dashed) in enumerate([(150, False), (235, True), (330, False), (450, True), (590, False)]):
        ry = rx * 0.3
        dash = ' stroke-dasharray="2 7"' if dashed else ""
        rings.append(f'<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{t["muted"]}" stroke-opacity="{0.32 - i * 0.04:.2f}"{dash}/>')
    rings.append(planet(235, 70.5, t, 200, 48, 3.2))
    rings.append(planet(330, 99, t, 330, 80, 2.4, "muted"))
    rings.append(planet(450, 135, t, 140, 120, 2.8))
    space = (f'<g clip-path="url(#hero-card)">'
             f'<g transform="translate({cx} {cy}) rotate({TILT})">{"".join(rings)}</g>'
             f'{sky(7, 22, (380, 18, 890, 236), t, 6)}'
             f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#hero-fade)"/></g>')
    b = [clip, space,
         text(48, 62, "~/armancore", t, 13, "muted", MONO),
         f'<rect class="caret" x="142" y="51" width="8" height="14" fill="{t["accent"]}"/>',
         text(45, 134, "Arman Khan", t, 60, "ink", SANS, 700, spacing=-1.5),
         text(48, 174, "I build the interface people use and the systems behind it.", t, 18, "muted"),
         text(48, 210, "react  ·  next.js  ·  node.js  ·  postgresql", t, 12, "muted", MONO, spacing=0.5),
         f'<circle cx="{cx}" cy="{cy}" r="58" fill="{t["bg"]}"/>',  # clear space so the rings don't cross the A
         mark(cx, cy, 0.1, t, "hero", stroke=2.6)]
    return svg(H, "".join(b), t)

def button(label, t):
    w = int(len(label) * 13 * 0.62 + 78)
    b = (orbit_glyph(22, 22, 10, t, 300, 9, core=1.8, animate=False)
         + text(42, 27, label, t, 13, "ink", MONO, 600) + text(w - 16, 27, "↗", t, 14, "accent", MONO, anchor="end"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="44" viewBox="0 0 {w} 44">'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="43" rx="22" fill="{t["bg"]}" stroke="{t["border"]}"/>{b}</svg>')

def views(count, t):
    # pill with an offset shadow; the workflow redraws it with the latest count
    label = "profile views"
    num = f"{count:,}"
    w = int((len(num) + len(label) + 1) * 13 * 0.62 + 58)
    b = (f'<rect x="4.5" y="4.5" width="{w-1}" height="39" rx="19.5" fill="{t["faint"]}"/>'
         f'<rect x="0.75" y="0.75" width="{w-1.5}" height="39" rx="19.5" fill="{t["bg"]}" stroke="{t["muted"]}" stroke-width="1.5"/>'
         f'<circle cx="22" cy="20" r="8" fill="{t["accent"]}" opacity="0.25"/>'
         f'<circle cx="22" cy="20" r="4.5" fill="{t["accent"]}"/>'
         f'<text x="38" y="25" font-family="{MONO}" font-size="13">'
         f'<tspan font-weight="700" fill="{t["ink"]}">{num}</tspan><tspan fill="{t["muted"]}"> {label}</tspan></text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 4}" height="44" viewBox="0 0 {w + 4} 44">{b}</svg>')


def heading(num, title, right, t):
    H = 66
    phase = {"01": 20, "02": 140, "03": 260}.get(num, 0)
    tw = len(title) * 22 * 0.56
    b = [orbit_glyph(16, 35, 13, t, phase, 14, core=1.8),
         text(40, 40, num, t, 13, "accent", MONO, 700),
         text(70, 42, title, t, 22, "ink", SANS, 700, spacing=-0.3),
         f'<line x1="{70 + tw + 18:.0f}" y1="35" x2="{(898 - len(right) * 7.5 - 16) if right else 898:.0f}" y2="35" '
         f'stroke="{t["muted"]}" stroke-opacity="0.5" stroke-dasharray="1 6" stroke-linecap="round" stroke-width="1.6"/>',
         comet(70 + tw + 30, (898 - len(right) * 7.5 - 22) if right else 890, 35, t, 7 + int(num), int(num) * 1.3),
         text(898, 40, right, t, 12, "muted", MONO, anchor="end")]
    return svg(H, "".join(b), t, frame=False)

def project(num, name, lang, lines, tags, t):
    H = 150
    i = int(num)
    b = [sky(10 + i, 9, (660, 70, 890, 142), t, 2),
         orbit_glyph(812, 112, 40, t, 70 + i * 110, 26 + i * 8, core=3),
         text(32, 46, num, t, 13, "accent", MONO, 700),
         text(72, 47, name, t, 21, "ink", SANS, 700, spacing=-0.3),
         text(868, 46, f"{lang}  ↗", t, 12, "muted", MONO, anchor="end")]
    for j, line in enumerate(lines):
        b.append(text(72, 76 + j * 21, line, t, 15, "muted"))
    x = 72
    for tag in tags:
        c, w = chip(x, 112, tag, t, 11)
        b.append(c)
        x += w + 8
    return svg(H, "".join(b), t)

def icon_color(hexcode, t):
    # near-black brand colours (Next.js, Express…) vanish on dark cards, so use the text colour
    r, g, b = (int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return t["ink"] if 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.2 else f"#{hexcode}"


def icon_chip_w(s):
    return chip_w(s) + 22


def icon_chip(x, y, s, t):
    w = icon_chip_w(s)
    icon = ICONS[s]
    # Simple Icons are one-colour 24px paths; multi-colour logos (Java, from Devicon) list their own parts
    parts = icon.get("parts") or [{"fill": icon_color(icon["hex"], t), "path": icon["path"]}]
    scale = 15 / icon.get("size", 24)
    logo = "".join(f'<path d="{p["path"]}" fill="{p["fill"]}"/>' for p in parts)
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="28" rx="7" fill="{t["chip"]}" stroke="{t["border"]}"/>'
            f'<g transform="translate({x + 11} {y + 6.5}) scale({scale:.4f})">{logo}</g>'
            + text(x + 33, y + 18.5, s, t, 12, "ink", MONO)), w


def stack(t):
    rows = [("frontend", ["React", "Next.js", "Vite", "Tailwind CSS", "TypeScript", "JavaScript"]),
            ("backend", ["Node.js", "Express", "Django REST", "Socket.IO", "JWT auth"]),
            ("databases", ["PostgreSQL", "Prisma", "Redis"]),
            ("mobile", ["Expo"]),
            ("languages", ["JavaScript", "TypeScript", "Python"]),
            ("tools", ["Git", "GitHub Actions", "Docker", "ESLint"])]
    b, y = [], 40
    for i, (label, items) in enumerate(rows):
        b.append(f'<circle cx="36" cy="{y + 10}" r="2.6" fill="{t["accent"]}"/>'
                 f'<circle cx="36" cy="{y + 10}" r="6" fill="none" stroke="{t["muted"]}" stroke-opacity="0.45"/>')
        b.append(text(50, y + 15, label, t, 13, "muted", MONO))
        x = 170
        for it in items:
            if x + icon_chip_w(it) > 868:
                x, y = 170, y + 38
            c, w = icon_chip(x, y - 4, it, t)
            b.append(c)
            x += w + 8
        y += 50
        if i < len(rows) - 1:
            b.append(f'<line x1="32" y1="{y-14}" x2="868" y2="{y-14}" stroke="{t["muted"]}" stroke-opacity="0.45" '
                     f'stroke-dasharray="1 6" stroke-linecap="round" stroke-width="1.4"/>')
    top, bottom = 50, y - 40
    deco = [f'<line x1="36" y1="{top + 6}" x2="36" y2="{bottom - 6}" stroke="{t["accent"]}" stroke-opacity="0.35" '
            f'stroke-dasharray="1 5" stroke-linecap="round" stroke-width="1.4"/>',
            sky(5, 18, (560, 130, 890, 280), t, 5),
            solar_system(745, 205, t),
            shooting_star(640, 70, t, 3), shooting_star(470, 250, t, 8.5)]
    return svg(y + 6, "".join(deco + b), t)


def footer(t):
    H = 120
    b = [f'<defs><clipPath id="foot-card"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="13"/></clipPath></defs>',
         f'<g clip-path="url(#foot-card)">{sky(3, 12, (420, 14, 890, 106), t, 4)}'
         f'<g transform="translate(806 60) rotate({TILT})">'
         f'<ellipse rx="120" ry="36" fill="none" stroke="{t["muted"]}" stroke-opacity="0.3" stroke-dasharray="2 7"/>'
         f'{planet(120, 36, t, 200, 40, 2.6)}</g></g>',
         text(40, 56, "Thanks for stopping by.", t, 22, "ink", SANS, 700, spacing=-0.3),
         text(40, 84, "armankhan.com.np ↗", t, 13, "muted", MONO),
         f'<circle cx="806" cy="60" r="24" fill="{t["bg"]}"/>',
         mark(806, 60, 0.042, t, "foot", stroke=1.4, animate=False)]
    return svg(H, "".join(b), t)

PROJECTS = [
    ("01", "TriLearn", "live demo",
     ["Self-hosted college management system: admissions, QR attendance,",
      "marks, assignments, real-time notices and a student mobile app."],
     ["React 19", "Express 5", "PostgreSQL", "Redis", "Socket.IO", "Expo", "Docker"]),
    ("02", "Kiteen Nepal", "client · live",
     ["Online store and admin panel for a kids' shop in Damak: Cash on",
      "Delivery, Google sign-in, and product, order and category management."],
     ["Next.js", "TypeScript", "PostgreSQL", "Prisma", "Tailwind CSS", "Clerk"]),
    ("03", "Sajilo Bus Ticket", "live demo",
     ["Bus booking with a Django REST API and a React frontend. Safe seat",
      "holds, eSewa payments and printable QR tickets."],
     ["Django REST", "React", "PostgreSQL", "JWT", "eSewa"]),
]

BUTTONS = ["portfolio", "resume", "email", "linkedin"]


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    for mode, t in THEMES.items():
        files = {"hero": hero(t), "stack": stack(t), "footer": footer(t),
                 "head-work": heading("01", "Selected work", "all live", t),
                 "head-stack": heading("02", "Stack", "", t),
                 "head-commits": heading("03", "Contributions", "last 12 months", t)}
        for p in PROJECTS:
            files[f"work-{p[1].lower().replace(' ', '-')}"] = project(*p, t)
        for label in BUTTONS:
            files[f"btn-{label}"] = button(label, t)
        for name, content in files.items():
            (OUT / f"{name}-{mode}.svg").write_text(content, encoding="utf-8")
    print("built", len(list(OUT.glob("*.svg"))), "files")


def build_views(count, out):
    # used by the workflow: python scripts/build.py --views 123 dist
    out = Path(out)
    out.mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        (out / f"views-{mode}.svg").write_text(views(count, t), encoding="utf-8")


LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def star_map(weeks, t):
    """The contribution calendar as glowing dots, bigger and brighter on busier days. Asteroids
    keep striking random commit days: the shockwave blasts the day and the dots around it away,
    and they grow back a moment later."""
    H, x0, y0, gap = 182, 52, 62, 15.4
    days = []  # (x, y, level, date)
    for wi, week in enumerate(weeks):
        for d in week["contributionDays"]:
            days.append((x0 + wi * gap, y0 + d["weekday"] * gap, LEVELS.get(d["contributionLevel"], 0), d["date"]))

    labels, last, last_w = [], None, -9
    for wi, week in enumerate(weeks):
        m = int(week["contributionDays"][-1]["date"][5:7])
        if m != last and wi - last_w >= 3 and wi < len(weeks) - 2:
            labels.append(text(x0 + wi * gap - 6, 40, MONTHS[m - 1].lower(), t, 11, "muted", MONO))
            last_w = wi
        last = m

    # nonstop random strikes over a long loop, so it never feels like a short replay. Every build
    # (the workflow runs every 3 hours) deals a new set. Any day with a commit can be hit, several
    # asteroids can be in the air at once, and a dot is never caught by two blasts at the same time.
    rnd = random.Random()
    cycle, blast, regrow = 120.0, 34, 1.9
    e = f'dur="{cycle}s" repeatCount="indefinite"'
    kt = lambda *v: ";".join(f"{min(max(x / cycle, 0), 1):.4f}" for x in v)  # seconds -> loop fractions
    pool = [d for d in days if d[2] >= 1]
    near = {(x, y): [(i, math.hypot(x - d[0], y - d[1])) for i, d in enumerate(days)
                     if math.hypot(x - d[0], y - d[1]) <= blast] for x, y, _, _ in pool}
    busy = [[] for _ in days]  # (from, to) windows when each dot is already blasted
    impact, clock = [], 0.0
    while pool:
        flight = rnd.uniform(0.8, 1.5)
        start = clock
        hit = start + flight
        if hit + regrow + 0.4 > cycle:
            break
        for _ in range(25):  # pick a random commit day whose area is free at that moment
            tx, ty, _, _ = rnd.choice(pool)
            if all(not (a < hit + regrow + 0.4 and hit - 0.1 < b) for i, _ in near[(tx, ty)] for a, b in busy[i]):
                break
        else:
            clock += 0.3
            continue
        for i, dist in near[(tx, ty)]:
            busy[i].append((hit - 0.1, hit + regrow + 0.4))
        angle = rnd.uniform(-65, 65)  # degrees from straight down
        dist = rnd.uniform(190, 290)
        impact.append((tx, ty, start, hit, tx - math.sin(math.radians(angle)) * dist,
                       ty - math.cos(math.radians(angle)) * dist))
        clock += rnd.uniform(0.35, 1.5)  # the next one is often already on its way

    radius = {0: 1.6, 1: 3.0, 2: 3.9, 3: 4.8, 4: 5.8}
    alpha = {0: 1, 1: 0.45, 2: 0.65, 3: 0.85, 4: 1}
    dots = []
    for x, y, lv, date in days:
        fill = t["faint"] if lv == 0 else t["accent"]
        r, op = radius[lv], alpha[lv]
        # every blast that reaches this dot: it swells, vanishes, then grows back
        rv, ov, ks = [r], [op], [0.0]
        for tx, ty, _, hit, _, _ in impact:
            dist = math.hypot(x - tx, y - ty)
            if dist <= blast:
                h = hit + (dist / blast) * 0.36      # the wave reaches farther dots a moment later
                for k, rr, oo in [(h, r, op), (h + 0.07, r * 1.6, 1), (h + 0.24, 0, 0),
                                  (h + 1.2, 0, 0), (h + 1.7, r, op)]:
                    ks.append(k); rv.append(rr); ov.append(oo)
        anim = ""
        if len(ks) > 1:
            ks.append(cycle); rv.append(r); ov.append(op)
            keys = kt(*ks)
            anim = (f'<animate attributeName="r" values="{";".join(f"{v:.1f}" for v in rv)}" keyTimes="{keys}" {e}/>'
                    f'<animate attributeName="opacity" values="{";".join(f"{v:g}" for v in ov)}" keyTimes="{keys}" {e}/>')
        glow = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 1.9:.1f}" fill="{t["accent"]}" opacity="0.12"/>'
                if lv == 4 and not anim else "")
        dots.append(f'{glow}<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" opacity="{op}">'
                    f'<title>{date}</title>{anim}</circle>')

    strikes = []
    rock = "M-4 -3 L1 -5 L5 -2 L4 3 L-1 5 L-5 2 Z"
    for tx, ty, start, hit, sx, sy in impact:
        end = hit + 0.84
        strikes.append(
            f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="{kt(0, start, start + 0.05, hit, hit + 0.03, cycle)}" {e}/>'
            f'<animateMotion path="M{sx:.1f} {sy:.1f} L{tx:.1f} {ty:.1f}" keyPoints="0;0;1;1" '
            f'keyTimes="{kt(0, start, hit, cycle)}" calcMode="linear" rotate="auto" {e}/>'
            f'<path d="M-70 -1 L-4 -4.5 L-4 4.5 L-70 1 Z" fill="url(#ast-tail)"/>'
            f'<circle r="7" fill="{t["accent"]}" opacity="0.3"/>'
            f'<path d="{rock}" transform="scale(1.5)" fill="{t["muted"]}" stroke="{t["ink"]}" stroke-width="0.7"/></g>'
            # the shockwave
            f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="0" fill="none" stroke="{t["accent"]}" stroke-width="2" opacity="0">'
            f'<animate attributeName="r" values="0;0;{blast + 4};{blast + 4}" keyTimes="{kt(0, hit, end, cycle)}" {e}/>'
            f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="{kt(0, hit, hit + 0.05, end, cycle)}" {e}/></circle>')

    b = [f'<defs><clipPath id="map-card"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="13"/></clipPath>'
         f'<linearGradient id="ast-tail" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity="0.9"/></linearGradient></defs>',
         sky(13, 30, (12, 8, 888, 176), t, 8),
         *labels, *dots,
         f'<g clip-path="url(#map-card)">{"".join(strikes)}</g>']
    return svg(H, "".join(b), t)

def build_graph(data_file, out):
    # used by the workflow: python scripts/build.py --graph contributions.json dist
    data = json.loads(Path(data_file).read_text(encoding="utf-8"))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    out = Path(out)
    out.mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        (out / f"star-map-{mode}.svg").write_text(star_map(weeks, t), encoding="utf-8")


if __name__ == "__main__":
    import sys
    if len(sys.argv) == 4 and sys.argv[1] == "--views":
        build_views(int(sys.argv[2]), sys.argv[3])
    elif len(sys.argv) == 4 and sys.argv[1] == "--graph":
        build_graph(sys.argv[2], sys.argv[3])
    else:
        main()
