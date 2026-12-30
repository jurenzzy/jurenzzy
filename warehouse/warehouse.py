"""The warehouse on my GitHub profile.

A visitor opens an issue titled "pick: B3". This script reads the open picks,
plans the robot's route, redraws the scene as an animated SVG and updates the
README. It uses only the Python standard library and the GitHub CLI.

    python3 warehouse/warehouse.py render     redraw from state.json
    python3 warehouse/warehouse.py collect    apply open picks, then redraw
    python3 warehouse/warehouse.py answer     reply to those issues and close them
"""

import heapq
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "warehouse" / "state.json"
REPLIES = ROOT / "warehouse" / ".replies.json"
GLYPHS = json.loads((ROOT / "warehouse" / "glyphs.json").read_text("utf-8"))
README = ROOT / "README.md"
BOARD = ROOT / "board"
REPO = "jurenzzy/jurenzzy"
OWNER = REPO.split("/")[0]
IMAGES = f"https://raw.githubusercontent.com/{REPO}/main/board"

# --- layout, in floor units ---------------------------------------------------

FLOOR_X, FLOOR_Y = 10.0, 7.5
BAY = 1.15                       # width of one bay
RACK_START = 1.9                 # where the first bay begins
RACK_NEAR, RACK_FAR = 0.3, 1.3   # rack depth
AISLE = 2.3                      # guide line in front of the racks
CROSS = 5.0                      # guide line in front of the outbound pallet
DOCK = (9.2, CROSS)
DROP = (6.1, CROSS)
PALLET = (5.2, 5.95, 7.0, 7.15)  # 1.8 x 1.2, the 3:2 ratio of a EUR pallet
BOX = 0.55

RACK_A = ["A1", "A2", "A3", "A4"]
RACK_B = ["B1", "B2", "B3", "B4", "B5", "B6"]
BAYS = RACK_A + RACK_B


def bay_middle(bay):
    return RACK_START + BAY * (int(bay[1]) - 0.5)


def bay_stop(bay):
    """Where the robot stops to pick from a bay."""
    m = bay_middle(bay)
    return (AISLE, m) if bay[0] == "A" else (m, AISLE)


def bay_shelf(bay):
    m = bay_middle(bay)
    middle = (RACK_NEAR + RACK_FAR) / 2
    return (middle, m, 0.16) if bay[0] == "A" else (m, middle, 0.16)


def pallet_place(n):
    """Position of the n-th box on the pallet. Back row first, two layers."""
    x0, y0, x1, y1 = PALLET
    cells = [(c, r) for r in range(2) for c in range(3)]
    cells.sort(key=lambda cell: (cell[0] * 0.6 + cell[1] * 0.6, cell[1]))
    col, row = cells[n % 6]
    return (x0 + 0.3 + col * 0.6, y0 + 0.3 + row * 0.6, 0.17 + BOX * (n // 6))


# --- route planning -----------------------------------------------------------

def guide_lines():
    """The painted lines as a graph: every stop and crossing is a node."""
    rows = {
        "a": sorted({(AISLE, AISLE), (AISLE, CROSS)} | {bay_stop(b) for b in RACK_A}),
        "b": sorted({(AISLE, AISLE), (DOCK[0], AISLE)} | {bay_stop(b) for b in RACK_B}),
        "cross": sorted({(AISLE, CROSS), DROP, DOCK}),
        "side": sorted({(DOCK[0], AISLE), DOCK}),
    }
    graph = {}
    for nodes in rows.values():
        for p, q in zip(nodes, nodes[1:]):
            d = abs(p[0] - q[0]) + abs(p[1] - q[1])
            graph.setdefault(p, []).append((q, d))
            graph.setdefault(q, []).append((p, d))
    return graph


def shortest_route(start, goal):
    """Dijkstra along the guide lines. Returns only the corners."""
    graph = guide_lines()
    queue, seen = [(0.0, start, [start])], set()
    while queue:
        cost, node, path = heapq.heappop(queue)
        if node == goal:
            break
        if node in seen:
            continue
        seen.add(node)
        for nxt, d in graph[node]:
            if nxt not in seen:
                heapq.heappush(queue, (cost + d, nxt, path + [nxt]))
    corners = [path[0]]
    for before, here, after in zip(path, path[1:], path[2:]):
        straight = (before[0] == here[0] == after[0]) or (before[1] == here[1] == after[1])
        if not straight:
            corners.append(here)
    return corners + [path[-1]] if len(path) > 1 else corners


def route_length(bay):
    points = shortest_route(DOCK, bay_stop(bay)) + shortest_route(bay_stop(bay), DROP)
    points += shortest_route(DROP, DOCK)
    return sum(abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(points, points[1:]))


# --- drawing ------------------------------------------------------------------

WIDTH, HEIGHT = 1200, 652
OX, OY, CX, CY, CZ = 527, 104, 58, 29, 62

LIGHT = dict(
    floor="#E6EAEE", floor_l="#C2CAD3", floor_r="#B1BAC5", grid="#D8DEE4", line="#B4BEC9",
    paint="#66727F", tape="#F2BE22", route="#1F6FEB",
    rack=("#4C82D8", "#2F63B8", "#264F95"), deck=("#C9D1DA", "#A9B4C0", "#98A4B2"),
    stock=("#BAC4CF", "#A0ACB9", "#8D9AA8"),
    box=("#DDB483", "#C4965F", "#AB7F4B"), seal="#EED3AF",
    wood=("#E3CBA0", "#C6A974", "#B1945F"),
    robot=("#3A434E", "#262D36", "#1B2129"), plate="#525D6A", glow="#2DA44E",
    ready="#2DA44E", empty="#98A4B2", active="#F2BE22", shadow="#1B2129", shade="0.16",
)
DARK = dict(
    floor="#1D2630", floor_l="#141B23", floor_r="#10161D", grid="#25303B", line="#3B4857",
    paint="#8593A3", tape="#E3B341", route="#58A6FF",
    rack=("#5B94EC", "#3B72CB", "#2E5CA8"), deck=("#465361", "#364250", "#2C3743"),
    stock=("#4B5967", "#3B4754", "#303B47"),
    box=("#D3A874", "#B48651", "#97703F"), seal="#E6C79D",
    wood=("#C8AC7C", "#A58958", "#8C7347"),
    robot=("#F0F4F8", "#C6D0DA", "#A7B3C0"), plate="#DCE4EC", glow="#3FB950",
    ready="#3FB950", empty="#556270", active="#F2CC60", shadow="#000000", shade="0.4",
)


def iso(x, y, z=0.0):
    return OX + (x - y) * CX, OY + (x + y) * CY - z * CZ


def points(*corners):
    return " ".join("%.1f,%.1f" % iso(*c) for c in corners)


def polygon(corners, fill, extra=""):
    return f'<polygon points="{points(*corners)}" fill="{fill}"{extra}/>'


def line(corners, stroke, width, extra=""):
    return (f'<polyline points="{points(*corners)}" fill="none" stroke="{stroke}" '
            f'stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{extra}/>')


def block(x0, y0, z0, x1, y1, z1, colours):
    top, left, right = colours
    return (polygon([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], left)
            + polygon([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], right)
            + polygon([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top))


def carton(x, y, z, c):
    h = BOX / 2
    body = block(x - h, y - h, z, x + h, y + h, z + BOX, c["box"])
    seal = polygon([(x - h, y - 0.05, z + BOX), (x + h, y - 0.05, z + BOX),
                    (x + h, y + 0.05, z + BOX), (x - h, y + 0.05, z + BOX)], c["seal"])
    flap = polygon([(x + h, y - 0.05, z + BOX), (x + h, y + 0.05, z + BOX),
                    (x + h, y + 0.05, z + BOX - 0.16), (x + h, y - 0.05, z + BOX - 0.16)],
                   c["seal"], ' opacity="0.7"')
    return body + seal + flap


def floor_text(text, x, y, size, colour, along):
    """Lettering painted on the floor, centred on (x, y)."""
    scale = size / GLYPHS["capHeight"]
    width = sum(GLYPHS["glyphs"][ch][0] for ch in text) * scale
    px, py = iso(x, y)
    if along == "x":
        ux, uy, vx, vy = CX, CY, -CX, CY
    else:
        ux, uy, vx, vy = CX, -CY, CX, CY
    px += -ux * width / 2 + vx * size / 2
    py += -uy * width / 2 + vy * size / 2
    out, pen = [], 0
    for ch in text:
        advance, path = GLYPHS["glyphs"][ch]
        if path:
            out.append(f'<path transform="translate({pen} 0)" d="{path}"/>')
        pen += advance
    m = [v * scale for v in (ux, uy, vx, vy)]
    return (f'<g fill="{colour}" transform="matrix({m[0]:.5f} {m[1]:.5f} {m[2]:.5f} '
            f'{m[3]:.5f} {px:.1f} {py:.1f})">{"".join(out)}</g>')


def rack(bays, stock, active, c):
    """One rack: pick level with cartons, reserve level above."""
    side = bays[0][0]
    end = RACK_START + BAY * len(bays)
    near, far, post = RACK_NEAR, RACK_FAR, 0.045

    def put(a0, d0, z0, a1, d1, z1, colours):
        """a runs along the rack, d is depth."""
        if side == "A":
            return block(d0, a0, z0, d1, a1, z1, colours)
        return block(a0, d0, z0, a1, d1, z1, colours)

    out = []
    posts = [RACK_START + BAY * i for i in range(len(bays) + 1)]
    for a in posts:
        out.append(put(a - post, near - post, 0, a + post, near + post, 2.15, c["rack"]))
    out.append(put(RACK_START, near, 0.08, end, far, 0.16, c["deck"]))
    for bay in bays:
        if bay == active:
            out.append(f'<g class="shelved">{carton(*bay_shelf(bay), c)}</g>')
        elif bay in stock:
            out.append(carton(*bay_shelf(bay), c))
    out.append(put(RACK_START, near, 1.12, end, far, 1.2, c["deck"]))
    for i, bay in enumerate(bays):
        m = bay_middle(bay)
        tall = (0.62, 0.5, 0.7, 0.56, 0.66, 0.48)[(i + (side == "A")) % 6]
        out.append(put(m - 0.42, near + 0.12, 1.2, m + 0.42, far - 0.12, 1.2 + tall, c["stock"]))
    out.append(put(RACK_START, far - 0.03, 1.02, end, far + 0.03, 1.14, c["rack"]))
    for a in posts:
        out.append(put(a - post, far - post, 0, a + post, far + post, 2.15, c["rack"]))
    for bay in bays:
        m = bay_middle(bay)
        x, y = iso(far + 0.04, m, 1.08) if side == "A" else iso(m, far + 0.04, 1.08)
        colour = c["ready"] if bay in stock and bay != active else c["empty"]
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.6" fill="{colour}"/>')
        if bay == active:
            out.append(f'<circle class="lamp" cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{c["active"]}"/>')
    return "".join(out)


def robot(c):
    """Drawn at the floor origin; the animation moves it."""
    r = 0.42
    ox, oy = iso(0, 0)
    parts = [
        polygon([(-r - .06, -r - .06), (r + .06, -r - .06), (r + .06, r + .06), (-r - .06, r + .06)],
                c["shadow"], f' opacity="{c["shade"]}"'),
        block(-r, -r, 0.06, r, r, 0.3, c["robot"]),
        polygon([(-.3, -.3, .3), (.3, -.3, .3), (.3, .3, .3), (-.3, .3, .3)], c["plate"]),
        line([(-r, r, .13), (r, r, .13), (r, -r, .13)], c["glow"], 3.5),
    ]
    return f'<g transform="translate({-ox} {-oy})">{"".join(parts)}</g>'


def timeline(bay, place):
    """Key moments of one pick: time, robot position, carton position.

    Also returns when the carton leaves the shelf and when it is above the
    pallet. The carton is drawn in three layers, inside the rack, behind the
    pallet and in front of it, and those two times switch between them.
    """
    speed, deck = 2.7, 0.3
    shelf, stop = bay_shelf(bay), bay_stop(bay)
    t, moments = 0.8, [(0.0, DOCK, shelf), (0.8, DOCK, shelf)]

    def drive(route, loaded, resting):
        nonlocal t
        for p, q in zip(route, route[1:]):
            t += max(0.55, (abs(p[0] - q[0]) + abs(p[1] - q[1])) / speed)
            moments.append((t, q, (q[0], q[1], deck) if loaded else resting))

    drive(shortest_route(DOCK, stop), False, shelf)
    t += 0.35
    moments.append((t, stop, shelf))
    picked = t
    t += 0.7
    moments.append((t, stop, (stop[0], stop[1], deck)))
    t += 0.25
    moments.append((t, stop, (stop[0], stop[1], deck)))
    drive(shortest_route(stop, DROP), True, None)
    t += 0.25
    moments.append((t, DROP, (DROP[0], DROP[1], deck)))
    t += 0.45
    moments.append((t, DROP, (DROP[0], DROP[1], place[2] + 0.6)))
    lifted = t
    t += 0.5
    moments.append((t, DROP, (place[0], place[1], place[2] + 0.6)))
    t += 0.3
    moments.append((t, DROP, place))
    drive(shortest_route(DROP, DOCK), False, place)
    return moments, picked, lifted, t + 3.0


def keyframes(name, moments, which, total):
    steps = []
    for m in moments:
        x, y = iso(*m[which])
        steps.append(f"{m[0] / total * 100:.2f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}")
    x, y = iso(*moments[-1][which])
    steps.append(f"100%{{transform:translate({x:.1f}px,{y:.1f}px)}}")
    return f"@keyframes {name}{{{''.join(steps)}}}"


def scene(state, c):
    bay = state["last"]["bay"]
    stock = set(state["stock"])
    on_pallet = state["pallet"]          # includes the carton being delivered
    place = pallet_place(on_pallet - 1)
    moments, picked, lifted, total = timeline(bay, place)
    home, rest = iso(*DOCK), iso(*place)
    ox, oy = iso(0, 0)

    def shown(name, since, until):
        """Visible only between two moments of the timeline."""
        a, b = since / total * 100, until / total * 100
        before = f"0%,{a:.2f}%{{opacity:0}}" if a else ""
        after = f"{b + .01:.2f}%,100%{{opacity:0}}" if b < 100 else ""
        return f"@keyframes {name}{{{before}{a + .01 if a else 0:.2f}%,{b:.2f}%{{opacity:1}}{after}}}"

    loop = f"{total:.2f}s"
    style = (
        f".robot{{transform:translate({home[0]:.1f}px,{home[1]:.1f}px);"
        f"animation:drive {loop} ease-in-out infinite}}"
        f".load{{transform:translate({rest[0]:.1f}px,{rest[1]:.1f}px)}}"
        f".behind{{opacity:0;animation:carry {loop} ease-in-out infinite,behind {loop} linear infinite}}"
        f".front{{animation:carry {loop} ease-in-out infinite,front {loop} linear infinite}}"
        f".shelved,.lamp{{opacity:0;animation:shelved {loop} linear infinite}}"
        + keyframes("drive", moments, 1, total) + keyframes("carry", moments, 2, total)
        + shown("shelved", 0, picked) + shown("behind", picked, lifted) + shown("front", lifted, total)
        + "@media (prefers-reduced-motion:reduce){.robot,.load,.shelved,.lamp{animation:none}}"
    )

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="Warehouse robot picking box {bay}">',
        f"<style>{style}</style>",
        block(0, 0, -0.28, FLOOR_X, FLOOR_Y, 0, (c["floor"], c["floor_l"], c["floor_r"])),
    ]
    for i in range(1, int(FLOOR_X)):
        out.append(line([(i, 0), (i, FLOOR_Y)], c["grid"], 1))
    for i in range(1, int(FLOOR_Y) + 1):
        out.append(line([(0, i), (FLOOR_X, i)], c["grid"], 1))

    last_a = bay_stop(RACK_A[-1])
    for lane in ([last_a, (AISLE, AISLE), (DOCK[0], AISLE), DOCK, (AISLE, CROSS)],):
        out.append(line(lane, c["line"], 5))
    route = shortest_route(DOCK, bay_stop(bay)) + shortest_route(bay_stop(bay), DROP)[1:]
    out.append(line(route, c["route"], 3, ' stroke-dasharray="1 10"'))

    for b in RACK_A:
        out.append(floor_text(b, 1.72, bay_middle(b), 0.34, c["paint"], "y"))
    for b in RACK_B:
        out.append(floor_text(b, bay_middle(b), 1.72, 0.34, c["paint"], "x"))

    d = 0.62
    out.append(line([(DOCK[0] - d, DOCK[1] - d), (DOCK[0] + d, DOCK[1] - d), (DOCK[0] + d, DOCK[1] + d),
                     (DOCK[0] - d, DOCK[1] + d), (DOCK[0] - d, DOCK[1] - d)], c["line"], 4))
    out.append(floor_text("Dock", DOCK[0], DOCK[1] + 0.98, 0.32, c["paint"], "x"))

    x0, y0, x1, y1 = PALLET
    g = 0.17
    out.append(line([(x0 - g, y0 - g), (x1 + g, y0 - g), (x1 + g, y1 + g),
                     (x0 - g, y1 + g), (x0 - g, y0 - g)], c["tape"], 8))
    out.append(floor_text("Outbound", x0 - 1.68, (y0 + y1) / 2, 0.38, c["paint"], "x"))

    out.append(rack(RACK_B, stock, bay, c))
    out.append(rack(RACK_A, stock, bay, c))

    # The robot never drives in front of the pallet, so this order is always right.
    load = f'<g transform="translate({-ox} {-oy})">{carton(0, 0, 0, c)}</g>'
    out.append(f'<g class="robot">{robot(c)}</g><g class="load behind">{load}</g>')
    for i in range(3):
        y = y0 + i * 0.5
        out.append(block(x0, y, 0, x1, y + 0.2, 0.1, c["wood"]))
    out.append(block(x0, y0, 0.1, x1, y1, 0.17, c["wood"]))
    for i in range(1, 5):
        out.append(line([(x0, y0 + i * 0.24, .17), (x1, y0 + i * 0.24, .17)], c["wood"][2], 1.5))
    for i in range(on_pallet - 1):
        out.append(carton(*pallet_place(i), c))
    out.append(f'<g class="load front">{load}</g>')
    out.append("</svg>")
    return "".join(out)


# --- state --------------------------------------------------------------------

PICK = re.compile(r"\s*pick:\s*([AB][1-6])\s*", re.IGNORECASE)
LOGIN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")


def apply_pick(state, bay, user):
    """Take one box. Returns the reply for the visitor."""
    if bay not in BAYS:
        return f"There is no box {bay}. {still_there(state)}"
    if bay not in state["stock"]:
        return f"Somebody was faster, box {bay} is already gone. {still_there(state)}"
    if state["delivered"] == 0 or state["pallet"] == len(BAYS):
        state["pallet"] = 0              # clear the test run, or send the full pallet off
    state["stock"].remove(bay)
    state["pallet"] += 1
    state["delivered"] += 1
    state["revision"] += 1
    state["last"] = {"bay": bay, "user": user}
    state["recent"] = ([{"bay": bay, "user": user}] + state["recent"])[:5]
    pickers = state["pickers"]
    pickers[user] = pickers.get(user, 0) + 1
    # Visitors read this after the new picture is saved, so the trip is ready to watch.
    reply = (f"Box {bay} is on the pallet. The robot drove {route_length(bay):.0f} floor tiles to get it.\n\n"
             f"[Watch the trip on my profile](https://github.com/{OWNER}), and send a friend for the next box.")
    if not state["stock"]:
        state["stock"] = list(BAYS)
        reply += "\n\nThat was the last box, so the racks have been refilled."
    return reply


def still_there(state):
    """Offers the boxes that can still be picked."""
    return "You can still pick " + ", ".join(f"[{b}]({pick_link(b)})" for b in state["stock"]) + "."


def pick_link(bay):
    query = urlencode({
        "title": f"pick: {bay}",
        "body": f"Press Create and the robot will fetch box {bay}. This issue closes by itself.",
    })
    return f"https://github.com/{REPO}/issues/new?{query}"


def controls(state):
    """The picture and its buttons, in the same order as the racks from left to right."""
    def row(bays):
        """The line breaks make the keys tall enough to hit with a thumb."""
        keys = []
        for b in bays:
            if b in state["stock"]:
                keys.append(f'<a href="{pick_link(b).replace("&", "&amp;")}"><kbd><br>&nbsp;{b}&nbsp;<br><br></kbd></a>')
            else:
                keys.append(f"<kbd><br>&nbsp;<s>{b}</s>&nbsp;<br><br></kbd>")
        return "&nbsp;".join(keys)

    r, bay = state["revision"], state["last"]["bay"]
    alt = f"A warehouse seen from above. A robot takes box {bay} from the rack to the outbound pallet."
    if state["recent"]:
        n = state["delivered"]
        who = ", ".join(f'<a href="https://github.com/{p["user"]}">{p["user"]}</a> ({p["bay"]})'
                        for p in state["recent"])
        news = (f"{n} {'box' if n == 1 else 'boxes'} delivered, {len(state['stock'])} still on the racks. "
                f"Latest picks: {who}.")
    else:
        news = "Nobody has sent the robot yet, so this is a test run. Yours will be the first pick."
    return f"""<picture>
  <source media="(prefers-color-scheme: dark)" srcset="{IMAGES}/{r}-dark.svg">
  <img src="{IMAGES}/{r}-light.svg" width="100%" alt="{alt}">
</picture>

<p align="center">
{row(RACK_A[::-1])}&emsp; {row(RACK_B)}
</p>

<p align="center">Click a box, press <b>Create</b>, and refresh this page in a minute.<br>
{news}</p>{leaderboard(state)}"""


def leaderboard(state):
    """The ten busiest visitors. I leave myself out."""
    visitors = [(n, user) for user, n in state["pickers"].items() if user != OWNER]
    if not visitors:
        return ""
    visitors.sort(key=lambda v: (-v[0], v[1].lower()))
    rows = "\n".join(f"| [{user}](https://github.com/{user}) | {n} |" for n, user in visitors[:10])
    return f"""

<details>
<summary>Leaderboard</summary>
<br>

| Visitor | Boxes |
| :-- | --: |
{rows}

</details>"""


def render(state):
    BOARD.mkdir(exist_ok=True)
    # A new file name for every pick, because GitHub caches images by address.
    for old in BOARD.glob("*.svg"):
        old.unlink()
    for name, colours in (("light", LIGHT), ("dark", DARK)):
        (BOARD / f"{state['revision']}-{name}.svg").write_text(scene(state, colours), "utf-8")
    text = README.read_text("utf-8")
    start, end = "<!-- warehouse:start -->", "<!-- warehouse:end -->"
    before, rest = text.split(start, 1)
    after = rest.split(end, 1)[1]
    README.write_text(f"{before}{start}\n{controls(state)}\n{end}{after}", "utf-8")


# --- GitHub -------------------------------------------------------------------

def gh(*args):
    """Arguments go to gh as a list, so nothing in an issue can reach a shell."""
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def collect(state):
    issues = json.loads(gh("issue", "list", "--repo", REPO, "--state", "open",
                           "--limit", "100", "--json", "number,title,author"))
    # The list can lag behind a brand-new issue, so ask for that one by number.
    number = os.environ.get("ISSUE", "")
    if number.isdigit() and int(number) not in {i["number"] for i in issues}:
        issue = json.loads(gh("issue", "view", number, "--repo", REPO,
                              "--json", "number,title,author,state"))
        if issue["state"] == "OPEN":
            issues.append(issue)

    replies = []
    for issue in sorted(issues, key=lambda i: i["number"]):
        if not issue["title"].strip().lower().startswith("pick:"):
            continue                     # an ordinary issue, leave it alone
        match = PICK.fullmatch(issue["title"])
        user = (issue.get("author") or {}).get("login", "")
        if not match:
            reply = f"I couldn't tell which box you want. {still_there(state)}"
        elif not LOGIN.fullmatch(user):
            reply = "Only personal accounts can send the robot."
        else:
            reply = apply_pick(state, match.group(1).upper(), user)
        replies.append({"number": issue["number"], "reply": reply})
    REPLIES.write_text(json.dumps(replies), "utf-8")


def answer():
    for item in json.loads(REPLIES.read_text("utf-8")):
        gh("issue", "close", str(item["number"]), "--repo", REPO, "--comment", item["reply"])
    REPLIES.unlink()


def main():
    command = sys.argv[1] if len(sys.argv) == 2 else ""
    if command == "answer":
        return answer()
    if command not in ("render", "collect"):
        sys.exit(__doc__)
    state = json.loads(STATE.read_text("utf-8"))
    if "pickers" not in state:           # saved before there was a leaderboard
        state["pickers"] = {}
        for pick in state["recent"]:
            state["pickers"][pick["user"]] = state["pickers"].get(pick["user"], 0) + 1
    if command == "collect":
        collect(state)
    render(state)
    STATE.write_text(json.dumps(state, indent=2) + "\n", "utf-8")


if __name__ == "__main__":
    main()
