#!/usr/bin/env python3
"""O-036: what the halo exchanges of counterflow2d cost per step, and what each way of making them cheaper saves. All times PROJECTED.
Uses bench/model/counterflow2d.py (as cfmodel.py) for the network, the grid and the rest of the step."""
import math
import cfmodel as m

IT, NQ = 3.4, m.NQ                       # iterations with the absolute stop (A-079)
GAP = 0.25                               # ASSUMED: of messages sent together, each after the first costs this share of a latency
SIZES = (32, 64, 128, 256, 512, 1024, 2048)


def exchanges(s, drop=False, it=IT):
    """(name, how many per step, fields, bytes per value, corners needed) of the frozen code; drop: without those whose values the rank already has."""
    d = 1 if drop else 0
    return [("scalar stages", s - 1, NQ, 4, False), ("scalars, start", 1 - d, NQ, 8, False), ("scalars, expansion", 1, NQ, 8, False),
            ("momentum stages", s - d, 2, 8, True), ("pressure iterations", it, 1, 8, False), ("pressure, last", 1 - d, 1, 8, False),
            ("pressure extrapolated", 1 - d, 1, 8, False), ("properties", 1, 3, 8, True), ("velocity, projection", 2 - d, 2, 8, True),
            ("velocity, divergence", d, 2, 8, False)]


def tile(px, py):
    """Ranks of a node as a tile a x b of blocks instead of a piece of a row: the shares of east-west and north-south messages that leave the node."""
    n = m.NET["ranks_per_node"]
    if px * py <= n:
        return 0.0, 0.0
    best = min(((1 / a * (a < px) + 1 / (n // a) * (n // a < py), a) for a in range(1, n + 1) if n % a == 0 and a <= px and n // a <= py), default=None)
    if best is None:
        return m.off_node(px * py, px)
    a, b = best[1], n // best[1]
    return (1 / a if a < px else 0.0), (1 / b if b < py else 0.0)


def halo(nx, ny, p, way="now", drop=False, gap=GAP, tiles=False, overlap=False, deep=False, grid=None, s=None, it=IT):
    """Seconds per step, messages, waits (one after the other), bytes, for the busiest rank."""
    px, py = grid or m.grid(nx, ny, p)
    s = s or m.stages(nx)
    bx, by = math.ceil(nx / px), math.ceil(ny / py)
    ex, ey = min(px - 1, 2), min(py - 1, 2)
    (ax, betax), (ay, betay) = (m.link(p, o) for o in (tile(px, py) if tiles else m.off_node(p, px)))
    per = {"scalar stages": m.RUN["scalars"], "momentum stages": m.RUN["momentum"]}
    cell_stage = {k: v / (m.RUN["steps"] * m.RUN["nx"] * m.RUN["ny"] / m.RUN["ranks"] * m.RUN["stages"]) for k, v in per.items()}
    t = msgs = waits = data = 0
    for name, n, fields, size, corners in exchanges(s, drop, it):
        if not ex + ey:
            break
        cx, cy = (by, bx) if way == "four" and not corners else (by + 3, bx + 2)      # all four sides at once: only the cells of the block
        b = fields * size * (ex * cx * betax + ey * cy * betay)
        latency = {"now": ex * ax + ey * ay, "pairs": (ax * (1 + (ex - 1) * gap) if ex else 0) + (ay * (1 + (ey - 1) * gap) if ey else 0)}
        latency["four"] = latency["pairs"] if corners else max(ax * (ex > 0), ay * (ey > 0)) + gap * ((ex + ey - 1) * (ax * ex + ay * ey) / (ex + ey))
        w = {"now": ex + ey, "pairs": (ex > 0) + (ey > 0), "four": 1 if not corners else (ex > 0) + (ey > 0)}[way]
        one, k = latency[way] + b, n
        if deep and name == "scalar stages":  # 2 deep: every other stage; corners needed, so two phases; the rim is computed twice
            k = n / 2
            one = latency["pairs"] + 2 * b
            w = (ex > 0) + (ey > 0)
            t += k * cell_stage[name] * (ex * by + ey * bx) + 9 / NQ * 2 * b   # and once per step the source and 8 weights in the rim
        if overlap and name in cell_stage:
            one = max(0.0, one - cell_stage[name] * max(0, bx - 2) * max(0, by - 2))
        t += k * one
        msgs, waits, data = msgs + k * (ex + ey), waits + k * w, data + k * fields * size * (ex * cx + ey * cy) * (2 if deep and name == "scalar stages" else 1)
    return t, msgs, waits, data


def rest(nx, ny, p):
    """The step without its halos: rows and columns, absolute stop, 2 all-reduces per iteration."""
    keep = m.RUN["its"]
    m.RUN["its"] = IT
    x = m.step(nx, ny, p, "rows")
    m.RUN["its"] = keep
    logp = math.ceil(math.log2(p))
    ac = m.NET["alpha_coll"] if p > m.NET["ranks_per_node"] else m.NET["alpha_intra"]
    return x["total"] - x["parts"]["halo"] - (IT + 1) * logp * ac


WAYS = [("now", dict()), ("A pairs", dict(way="pairs")), ("B four", dict(way="four")), ("C drop", dict(drop=True)), ("B+C", dict(way="four", drop=True)),
        ("B+C, overlap", dict(way="four", drop=True, overlap=True)), ("B+C, 2 deep", dict(way="four", drop=True, deep=True)), ("B+C, node tiles", dict(way="four", drop=True, tiles=True))]


if __name__ == "__main__":
    print("PROJECTED. gap =", GAP, m.NET)
    print("\n| mesh | ranks | cells | messages now | B+C | waits now | A | B+C | kB now | (64-bit stages) | B+C | " + " | ".join(f"{w[0]} [us]" for w in WAYS) + " | rest of the step [us] | saved by B+C | with gap 1 |")
    for nx, ny in m.MESHES:
        for p in SIZES:
            if nx * ny / p < 16 or not m.grid(nx, ny, p):
                continue
            r = [halo(nx, ny, p, **o) for _, o in WAYS]
            z, s = rest(nx, ny, p), m.stages(nx)
            c = m.comm(nx, ny, *m.grid(nx, ny, p), 1, s, IT)
            full = halo(nx, ny, p, gap=1)[0]
            bc1 = halo(nx, ny, p, "four", True, gap=1)[0]
            print(f"| {nx}x{ny} | {p} | {nx * ny // p} | {r[0][1]:.0f} | {r[4][1]:.0f} | {r[0][2]:.0f} | {r[1][2]:.0f} | {r[4][2]:.0f} | {r[0][3] / 1e3:.0f} | {(c['bytes_x'] + c['bytes_y']) / 1e3:.0f} | {r[4][3] / 1e3:.0f} | "
                  + " | ".join(f"{1e6 * x[0]:.0f}" for x in r) + f" | {1e6 * z:.0f} | {100 * (r[0][0] - r[4][0]) / (z + r[0][0]):.1f} % | {100 * (full - bc1) / (z + full):.1f} % |")
