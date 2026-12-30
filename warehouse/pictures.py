"""The two other animated pictures on my profile. Run it after changing one.

    python3 warehouse/pictures.py

story   my route so far, drawn as a bus line
floors  a robot shaking with real sensor recordings from four floors
"""

import json
from pathlib import Path

from warehouse import DARK, GLYPHS, LIGHT, ROOT, block, iso, line, polygon, robot

ASSETS = ROOT / "assets"
FLOORS = json.loads((Path(__file__).parent / "floors.json").read_text("utf-8"))["floors"]

# year, name, detail. The last stop is still ahead, so the bus waits before it.
STOPS = [
    ("2017", "First code", "Coding school"),
    ("2020", "Bus tracker", "4th in Croatia"),
    ("2025", "Abysalto", "Java backend"),
    ("2026", "Digital twin", "Bachelor's thesis"),
    ("2028", "Master's", "Next stop"),
]


def text(words, x, y, size, colour, anchor="start"):
    """Lettering as outlines, so it looks the same on every computer."""
    scale = size / GLYPHS["unitsPerEm"]
    width = sum(GLYPHS["glyphs"][ch][0] for ch in words) * scale
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    out, pen = [], 0
    for ch in words:
        advance, path = GLYPHS["glyphs"][ch]
        if path:
            out.append(f'<path transform="translate({pen} 0)" d="{path}"/>')
        pen += advance
    return f'<g fill="{colour}" transform="translate({x:.1f} {y}) scale({scale:.4f})">{"".join(out)}</g>'


def svg(width, height, label, style, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-label="{label}"><style>{style}</style>{body}</svg>')


# --- the bus line --------------------------------------------------------------

def bus(c, windows):
    """Side view, 128 wide, standing on y = 0. Its middle is at x = -37."""
    wheel = (f'<g class="wheel"><circle r="11" fill="{c["robot"][2]}"/><circle r="4.5" fill="{c["deck"][0]}"/>'
             f'<path d="M0-8V8M-8 0H8" stroke="{c["deck"][1]}" stroke-width="2"/></g>')
    glass = "".join(f'<rect x="{x}" y="-49" width="20" height="17" rx="2" fill="{windows}"/>'
                    for x in (-92, -68, -44, -20))
    return (f'<path d="M-101-9V-52a7 7 0 0 1 7-7H14a9 9 0 0 1 9 8L27-26V-9Z" fill="{c["tape"]}"/>'
            f'<rect x="-101" y="-23" width="128" height="5" fill="{c["rack"][1]}"/>{glass}'
            f'<path d="M4-49H14.500L19-32H4Z" fill="{windows}"/>'
            f'<g transform="translate(-74 -10)">{wheel}</g><g transform="translate(4 -10)">{wheel}</g>')


def story(c, ink, windows):
    left, gap, rail = 76, 244, 104
    xs = [left + gap * i for i in range(len(STOPS))]
    here = len(STOPS) - 2
    hold, drive, rest = 0.9, 1.5, 4.0
    total = hold + here * (drive + hold) - hold + rest

    moments, arrivals, t = [(0, xs[0]), (hold, xs[0])], [0.0], hold
    for i in range(1, here + 1):
        t += drive
        arrivals.append(t)
        moments.append((t, xs[i]))
        t += hold if i < here else rest
        moments.append((t, xs[i]))
    steps = "".join(f"{m / total * 100:.2f}%{{transform:translate({x + 37}px,{rail - 9}px)}}" for m, x in moments)

    style = (f".bus{{transform:translate({xs[here] + 37}px,{rail - 9}px);animation:bus {total:.2f}s ease-in-out infinite}}"
             f"@keyframes bus{{{steps}}}"
             f".wheel{{animation:turn 1.2s linear infinite}}@keyframes turn{{to{{transform:rotate(360deg)}}}}")
    body = [f'<path d="M{xs[0]} {rail}H{xs[here]}" stroke="{c["rack"][1]}" stroke-width="10" stroke-linecap="round"/>',
            f'<path d="M{xs[here] + 24} {rail}H{xs[-1] - 16}" stroke="{c["line"]}" stroke-width="8" '
            f'stroke-dasharray="1 17" stroke-linecap="round"/>']
    for i, (x, (year, name, detail)) in enumerate(zip(xs, STOPS)):
        ahead = i > here
        body.append(f'<circle cx="{x}" cy="{rail}" r="12" fill="{c["page"]}" '
                    f'stroke="{c["line"] if ahead else c["rack"][1]}" stroke-width="6"/>')
        if not ahead:
            a = arrivals[i] / total * 100
            style += (f".stop{i}{{animation:stop{i} {total:.2f}s linear infinite}}"
                      f"@keyframes stop{i}{{0%,{max(a - .5, 0):.2f}%{{opacity:{int(i == 0)}}}{a + .5:.2f}%,100%{{opacity:1}}}}")
            body.append(f'<circle class="stop{i}" cx="{x}" cy="{rail}" r="6" fill="{c["tape"]}"/>')
        muted = c["note"]
        body.append(text(year, x - 12, rail + 54, 30, muted if ahead else c["route"]))
        body.append(text(name, x - 12, rail + 94, 38, muted if ahead else ink))
        body.append(text(detail, x - 12, rail + 128, 27, muted))
    body.append(f'<g class="bus">{bus(c, windows)}</g>')
    style += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    label = "My route: " + ", ".join(f"{y} {n}, {d}" for y, n, d in STOPS)
    return svg(1200, rail + 146, label, style, "".join(body))


# --- the floors -----------------------------------------------------------------

def surface(kind, c, dark):
    """A small slab of floor, drawn around the floor origin."""
    s = 1.05
    base = {
        "soft_tiles": (("#CFE0F5", "#A9C3E3", "#94B2D8"), ("#3A5676", "#2B425C", "#22364C")),
        "wood": (c["wood"], c["wood"]),
        "concrete": (c["stock"], c["stock"]),
        "carpet": (("#D9A9A4", "#BC857F", "#A8726C"), ("#8A5A56", "#6B4441", "#583735")),
    }[kind][dark]
    out = [block(-s, -s, -0.22, s, s, 0, base)]
    if kind == "soft_tiles":
        for v in (-0.35, 0.35):
            out += [line([(v, -s), (v, s)], base[1], 3), line([(-s, v), (s, v)], base[1], 3)]
    elif kind == "wood":
        for i in range(-2, 3):
            out.append(line([(-s, i * 0.35), (s, i * 0.35)], base[2], 2))
        for x, y in ((-.5, -.875), (.4, -.525), (-.2, -.175), (.6, .175), (-.6, .525), (.1, .875)):
            out.append(line([(x, y - .175), (x, y + .175)], base[2], 2))
    elif kind == "concrete":
        spots = [(-.8, -.6), (-.3, -.85), (.4, -.7), (.8, -.3), (-.9, .1), (-.75, .75), (-.2, .85),
                 (.5, .8), (.9, .5), (.75, .1), (-.55, -.2), (.1, -.55)]
        out += [polygon([(x - .05, y), (x, y - .04), (x + .06, y), (x, y + .05)], base[2]) for x, y in spots]
    else:
        for i in range(-9, 10):
            out.append(line([(-s + .03, i * .11), (s - .03, i * .11)], base[1], 2.5, ' stroke-dasharray="4 5"'))
    return "".join(out)


def floors(c, ink, dark):
    names = {"soft_tiles": "Soft tiles", "wood": "Wood", "concrete": "Concrete", "carpet": "Carpet"}
    loop, ox, oy = 5.0, *iso(0, 0)
    style = "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
    style += f".trace{{stroke-dasharray:1;animation:draw {loop}s linear infinite}}"
    body = []
    for i, (kind, data) in enumerate(FLOORS.items()):
        x, values = 150 + 300 * i, data["acceleration"]
        steps = "".join(f"{n / (len(values) - 1) * 100:.1f}%{{transform:translateY({-v * 1.7:.1f}px)}}"
                        for n, v in enumerate(values))
        style += f".r{i}{{animation:shake{i} {loop}s linear infinite}}@keyframes shake{i}{{{steps}}}"
        shift = f'<g transform="translate({-ox} {-oy})">'
        body.append(f'<g transform="translate({x} 92) scale(1.08)">{shift}{surface(kind, c, dark)}</g>'
                    f'<g class="r{i}">{robot(c)}</g></g>')
        trace = " ".join(f"{x - 118 + 236 * n / (len(values) - 1):.1f},{240 - v * 7:.1f}" for n, v in enumerate(values))
        body.append(f'<path d="M{x - 118} 240H{x + 118}" stroke="{c["line"]}" stroke-width="2"/>')
        body.append(f'<polyline points="{trace}" fill="none" stroke="{c["line"]}" stroke-width="2"/>')
        body.append(f'<polyline class="trace" pathLength="1" points="{trace}" fill="none" '
                    f'stroke="{c["route"]}" stroke-width="3" stroke-linejoin="round"/>')
        body.append(text(names[kind], x - 118, 336, 36, ink))
        body.append(text(f'{data["f1"]:.2f}', x + 118, 336, 36, ink, "end"))
        body.append(f'<rect x="{x - 118}" y="352" width="236" height="10" rx="5" fill="{c["floor_l"]}"/>')
        body.append(f'<rect x="{x - 118}" y="352" width="{max(236 * data["f1"], 10):.0f}" height="10" rx="5" '
                    f'fill="{c["route"]}"/>')
    style += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    label = "Four floors and how well the model recognises each: " + ", ".join(
        f'{names[k].lower()} {d["f1"]:.2f}' for k, d in FLOORS.items())
    return svg(1200, 376, label, style, "".join(body))


def main():
    for name, colours, ink, windows in (("light", dict(LIGHT, page="#FFFFFF", note="#59636E"), "#1F2328", "#26405F"),
                                        ("dark", dict(DARK, page="#0D1117", note="#9198A1"), "#F0F6FC", "#0F1B2A")):
        (ASSETS / f"story-{name}.svg").write_text(story(colours, ink, windows), "utf-8")
        (ASSETS / f"floors-{name}.svg").write_text(floors(colours, ink, name == "dark"), "utf-8")


if __name__ == "__main__":
    main()
