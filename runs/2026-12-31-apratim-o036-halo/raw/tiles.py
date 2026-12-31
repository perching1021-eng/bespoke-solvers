#!/usr/bin/env python3
"""O-036: blocks of one node as a tile a x b instead of a piece of a row: halos and the pressure solve's exchanges inside rows and columns together. PROJECTED [us per step]."""
import math
import cfmodel as m
from halo import IT, SIZES, exchanges, rest
N = m.NET["ranks_per_node"]


def cost(nx, ny, p, a, gap_t, gap=0.25):
    """a: blocks of a node in x; None: as now, numbered along the rows. gap_t: share of a latency for each message after the first in a transpose."""
    px, py = m.grid(nx, ny, p)
    n = nx * ny / p
    if a is None:
        ox, oy = m.off_node(p, px)
        ow, oc = m.off_node_line(px, 1), m.off_node_line(py, px)
    else:
        b = N // a
        ox, oy = 1 / a if a < px else 0, 1 / b if b < py else 0
        ow, oc = (1 - (a - 1) / (px - 1) if px > a else 0), (1 - (b - 1) / (py - 1) if py > b else 0)
    ex, ey, s = min(px - 1, 2), min(py - 1, 2), m.stages(nx)
    (ax, bx), (ay, by), (ar, br), (ac, bc) = (m.link(p, o) for o in (ox, oy, ow, oc))
    h = 0
    for _, k, f, size, corners in exchanges(s, True):
        first = ax + ay if corners else max(ax, ay)
        h += k * (first + gap * ((ex - 1) * ax + (ey - 1) * ay + (0 if corners else min(ax, ay))) + f * size * (ex * (math.ceil(ny / py) + 3 * corners) * bx + ey * (math.ceil(nx / px) + 2 * corners) * by))
    many = lambda c: 1 + (c - 2) * gap_t
    t = IT * (4 * (many(px) * ar + 8 * n * br) + 2 * (many(py) * ac + 8 * n * bc))
    return h * 1e6, t * 1e6


print("| mesh | ranks | grid | rows of ranks: halo + transposes | best tile | halo + transposes | rest | saved | the same, transposes' messages overlapping: now | best tile | halo + transposes | saved |")
for nx, ny in m.MESHES:
    for p in SIZES:
        g = m.grid(nx, ny, p)
        if p < 64 or not g or nx * ny / p < 16:
            continue
        x = m.step(nx, ny, p, "rows", )
        other = 1e6 * rest(nx, ny, p)
        keep = m.RUN["its"]; m.RUN["its"] = IT
        other -= 1e6 * m.step(nx, ny, p, "rows")["parts"]["all-to-all"]; m.RUN["its"] = keep
        out = f"| {nx}x{ny} | {p} | {g[0]}x{g[1]} "
        for gt in (1, 0.25):
            now = cost(nx, ny, p, None, gt)
            tiles = {f"{a}x{N // a}": cost(nx, ny, p, a, gt) for a in range(1, N + 1) if N % a == 0 and a <= g[0] and N // a <= g[1]}
            if not tiles:
                out += "| no tile fits | | | | "
                continue
            k = min(tiles, key=lambda k: sum(tiles[k]))
            out += f"| {now[0]:.0f} + {now[1]:.0f} | {k} | {tiles[k][0]:.0f} + {tiles[k][1]:.0f} " + (f"| {other:.0f} " if gt == 1 else "") + f"| {100 * (sum(now) - sum(tiles[k])) / (other + sum(now)):.1f} % "
        print(out + "|")
