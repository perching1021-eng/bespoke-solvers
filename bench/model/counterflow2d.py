#!/usr/bin/env python3
"""Projected time per step and per run of our counterflow2d solver (GRI) on many ranks. Every time printed is PROJECTED.

  counterflow2d.py                 tables: strong scaling of 200x80 and finer meshes, weak scaling, other ways to do the pressure solve
  counterflow2d.py --comm NX NY PX PY   messages and bytes per step of an inner rank, to compare with a count (bench/mpicount)
  counterflow2d.py --self-test

Counted from the code (solvers/counterflow2d/src): which exchange happens how often per step. s = RKL2 stages, it = CG iterations,
nq = 53 scalars, g = groups of scalars (scalar_cache).
  halo exchanges   s*g + s + it + 6     (scalars; momentum; pressure; properties, scalars for the expansion, pressure gradient, last
                                         pressure, velocity twice). Each: 2 messages per split direction, one after the other.
  fields in them   s*nq + 2*s + it + nq + 9; of these (s-1)*nq in 32 bits (the changes in the transport stages, A-077), the others in 64
  all-reduces      3*it + 4             all-gathers  1 (the ranks' chemistry work)
  all-to-alls      4*it: blocks -> x lines and back, with the px - 1 others of the row of blocks; x lines -> y lines and back, with all p - 1.
                   Each is called on all ranks, but the empty messages are not sent (record 2026-12-30-apratim-o033-pressure-messages)
  chemistry        7 messages per pair of ranks that share work: a count, 3 out, 3 back; 165 numbers per cell
Limits of the pressure solve on nx x ny cells: x lines occupy at most ny ranks, y lines at most nx ranks.
"""
import argparse
import math

NQ = 53
W = 4                                   # cells per vector: doubles with AVX2
# Measured inputs, all GRI at chem_rel 1e-2, chem_abs 1e-8, on one lab PC, one rank per P-core. Seconds of the slowest rank, medians of 3.
# Records: a074 = 2026-12-29-aniruddh-a074-kc-factors, o031 = 2026-12-28-aniruddh-o031-transport (job 654), o029 = ...-o029-gri-tolerances
RUN = {"nx": 200, "ny": 80, "ranks": 4, "steps": 3367, "stages": 11.0, "its": 7.9,          # o031, a074
       "kernel_us": 11.17, "busy": 0.138, "tries": 1.18,                                    # a074; o031 (share of cells, steps + rejected per cell)
       "around": 6.0, "scalars": 10.0, "properties": 3.0, "momentum": 1.0}                  # o031
PRESSURE_1 = 0.59 / (1692 * 4000 * 8.2)  # a074, 100x40 on 1 rank: seconds per cell and iteration, without any message
# Scalars: time over the best against the working set in MB (8 fields of the scalars in one group), 4 ranks: o031 section 2
CACHE = [(1, 1.0), (2, 1.04), (4, 1.13), (8, 1.41), (16, 2.2), (54, 2.56)]
# ASSUMED. The first four are bench/eval/spec.json's network (O-002); the rest are guesses, to be measured.
NET = {"alpha": 2e-6, "alpha_coll": 3e-6, "node_Bps": 12.5e9, "ranks_per_node": 48,
       "alpha_intra": 0.5e-6, "node_mem_Bps": 1e11,
       "per_rank_loop": 3e-9,            # one pass over a list with an entry per rank
       "lines": 0.5}                     # share of the pressure time in line transforms and tridiagonal solves
MESHES = [(200, 80), (400, 160), (800, 320), (1600, 640)]


def stages(nx):
    """RKL2 stages: (s^2 + s - 2)/4 grows like dt/dx^2, so like nx at a fixed Courant number; through the measured 11.0 at nx = 200."""
    r = (RUN["stages"] ** 2 + RUN["stages"] - 2) * nx / RUN["nx"]
    return max(3.0, (-1 + math.sqrt(9 + 4 * r)) / 2)


def cache(mb):
    if mb <= CACHE[0][0]:
        return 1.0
    for (a, fa), (b, fb) in zip(CACHE, CACHE[1:]):
        if mb <= b:
            return fa + (fb - fa) * (mb - a) / (b - a)
    return CACHE[-1][1]


def grid(nx, ny, p):
    """As Block: the shortest halo; None if a block would have fewer than two cells in a direction."""
    c = [(nx / a + ny / (p // a), a, p // a) for a in range(1, p + 1) if p % a == 0 and nx >= 2 * a and ny >= 2 * (p // a)]
    return min(c)[1:] if c else None


def comm(nx, ny, px, py, g, s, it):
    """Per step, busiest rank: halo exchanges, messages and bytes; the all-to-alls' bytes that leave a rank."""
    bx, by = math.ceil(nx / px), math.ceil(ny / py)
    ex = s * g + s + it + 6
    sent = 4 * (s - 1) * NQ + 8 * (2 * NQ + 2 * s + it + 9)     # bytes per cell of an edge
    dirs = min(px - 1, 2) + min(py - 1, 2)
    return {"exchanges": ex, "messages": ex * dirs, "bytes_x": sent * min(px - 1, 2) * (by + 3), "bytes_y": sent * min(py - 1, 2) * (bx + 2),
            "allreduce": 3 * it + 4, "alltoall": 4 * it, "alltoall_bytes": 8 * bx * by * 4 * it}


def pressure_messages(px, py, pressure="built"):
    """All-to-all messages one rank sends per iteration. Equal to the count in 28 cases (record 2026-12-30-apratim-o033-pressure-messages)."""
    return 2 * (px - 1) + 2 * (px * py - 1) if pressure == "built" else 4 * (px - 1) + 2 * (py - 1)


def off_node(p, px=None):
    """Share of a rank's messages that leave its node: to all ranks alike, or (east-west, north-south) with px ranks per row of blocks."""
    m = NET["ranks_per_node"]
    if p <= m:
        return 0.0 if px is None else (0.0, 0.0)
    return 1 - m / p if px is None else (1 / m, min(1.0, px / m))


def link(p, off):
    """Seconds per message and per byte of one rank while its node's other ranks send as much; `off` of it leaves the node."""
    busy = min(p, NET["ranks_per_node"])
    return (off * NET["alpha"] + (1 - off) * NET["alpha_intra"], busy * (off / NET["node_Bps"] + (1 - off) / NET["node_mem_Bps"]))


def off_node_line(count, stride):
    """Share of the messages that leave the node among `count` ranks whose numbers are `stride` apart, for a rank in the average place."""
    m = NET["ranks_per_node"]
    return sum(2 * (count - d) * min(1.0, d * stride / m) for d in range(1, count)) / (count * (count - 1)) if count > 1 else 0.0


def step(nx, ny, p, pressure="built", q=None, groups=None):
    """Seconds per step, by part. pressure: "built" (2 all-to-alls per iteration in the row, 2 over all ranks), "phases" (each in two phases of about sqrt(p) messages,
    twice the bytes), "rows" (blocks to x lines and back inside a row of blocks, blocks to y lines and back inside a column: 4 + 2 per iteration) or "few" (blocks gathered on q ranks, which hold the lines)."""
    px, py = grid(nx, ny, p)
    s, it, n = stages(nx), RUN["its"], nx * ny / p
    a, beta = link(p, off_node(p))
    ac = NET["alpha_coll"] if p > NET["ranks_per_node"] else NET["alpha_intra"]
    logp = math.ceil(math.log2(p))
    r, cell_steps = RUN, RUN["steps"] * RUN["nx"] * RUN["ny"] / RUN["ranks"]
    t = {}
    # chemistry: whole vectors, shared evenly
    work = nx * ny * r["busy"] * r["tries"] / p
    t["kernel"] = W * r["kernel_us"] * 1e-6 * max(1.0, work / W + (0.5 if p > 1 else 0))
    peak = min(p, 1 / r["busy"])                      # busiest block over the mean: a block all inside the flame
    t["sharing"] = 0 if p == 1 else (7 * math.ceil(peak - 1) * a + (peak - 1) * n * r["busy"] * 165 * 8 * beta
                                     + logp * ac + 8 * p * beta + 4 * p * NET["per_rank_loop"])
    # fields
    t["fields"] = n * (r["around"] + r["properties"] + r["momentum"] * s / r["stages"]) / cell_steps
    (ax, bx), (ay, by) = (link(p, off) for off in off_node(p, px))
    best = None
    for size in ([math.ceil(NQ / groups)] if groups else range(1, NQ + 1)):
        c = comm(nx, ny, px, py, math.ceil(NQ / size), s, it)
        halo = c["exchanges"] * (min(px - 1, 2) * ax + min(py - 1, 2) * ay) + c["bytes_x"] * bx + c["bytes_y"] * by
        x = (n * r["scalars"] / cell_steps * s / r["stages"] * cache(size * 64 * n / 1e6), halo, size)
        if best is None or x[0] + x[1] < best[0] + best[1]:
            best = x
    t["fields"] += best[0]
    t["halo"] = best[1]
    # pressure
    full, one = PRESSURE_1 * nx * ny * it, NET["lines"]
    loops = 0 if p == 1 else 4 * it * 2 * p * NET["per_rank_loop"]
    if pressure == "few":
        q = min(q, p)
        aq, bq = link(q, off_node(q))
        t["pressure"] = full * ((1 - one) / p + one * max(1 / q, 1 / ny))
        share = 8 * nx * ny / q                       # bytes of one of the q ranks. It is alone on its node if there are enough nodes
        t["all-to-all"] = 0 if p == 1 else 2 * it * (math.ceil(p / q) * a + share * beta / min(p, NET["ranks_per_node"])
                                                     * max(1, q * NET["ranks_per_node"] / p) + (q - 1) * aq + share * bq)
    else:
        t["pressure"] = full * ((1 - one) / p + one * (max(1 / p, 1 / ny) + max(1 / p, 1 / nx)) / 2) + loops
        many = p > NET["ranks_per_node"]
        if pressure in ("rows", "built"):
            (ar, br), (av, bv) = (link(p, off_node_line(c, d) if many else 0.0) for c, d in ((px, 1), (py, px)))
            row = (px > 1) * ((px - 1) * ar + 8 * n * br)
            if pressure == "built":
                t["all-to-all"] = 2 * it * (row + (p > 1) * ((p - 1) * a + 8 * n * beta))
            else:
                t["pressure"] -= loops
                t["all-to-all"] = it * (4 * row + 2 * (py > 1) * ((py - 1) * av + 8 * n * bv))
        else:
            t["all-to-all"] = 4 * it * ((2 * math.ceil(math.sqrt(p)) - 2) * a + 2 * 8 * n * beta) if p > 1 else 0
    t["reductions"] = (3 * it + 4) * logp * ac
    return {"grid": (px, py), "size": best[2], "parts": t, "total": sum(t.values())}


def ideal(nx, ny):
    """Seconds per step of one rank with every vector full and every array in cache: what the efficiencies refer to."""
    s, r = stages(nx), RUN
    cell_steps = r["steps"] * r["nx"] * r["ny"] / r["ranks"]
    return nx * ny * (r["busy"] * r["tries"] * r["kernel_us"] * 1e-6 + PRESSURE_1 * r["its"]
                      + (r["around"] + r["properties"] + (r["momentum"] + r["scalars"]) * s / r["stages"]) / cell_steps)


def other(nx, ny, p):
    """The best pressure solve that is not built: (seconds per step, which)."""
    few = [(step(nx, ny, p, "few", 2 ** k)["total"], f"{2 ** k} ranks") for k in range(0, 1 + int(math.log2(min(p, ny))))]
    return min([(step(nx, ny, p, "rows")["total"], "rows and columns"), (step(nx, ny, p, "phases")["total"], "two phases")] + few)


def run_steps(nx):
    return RUN["steps"] * nx / RUN["nx"]


def ranks(nx, ny):
    return [p for p in (2 ** k for k in range(0, 15)) if grid(nx, ny, p) and nx * ny / p >= 8]


def summary(nx, ny, time):
    """The rank count with the shortest step, that step, and the largest rank count that still has half the ideal efficiency."""
    all_ = [(time(nx, ny, p), p) for p in ranks(nx, ny)]
    t, p = min(all_)
    return p, t, max([q for u, q in all_ if ideal(nx, ny) / q / u >= 0.5], default=0)


def tables():
    names = ["kernel", "sharing", "fields", "halo", "pressure", "all-to-all", "reductions"]
    print("Every time is PROJECTED, also those of 1 and 4 ranks. Network and guesses, ASSUMED:", NET, "\n")
    for nx, ny in MESHES[:3]:
        print(f"## Strong scaling, {nx}x{ny}: {run_steps(nx):.0f} steps, {stages(nx):.1f} stages\n")
        print("| ranks | cells per rank | scalars per group | " + " | ".join(f"{k} [us]" for k in names) + " | step [us] | full run [s] | efficiency | with the best other pressure solve |")
        print("|" + "---|" * (len(names) + 7))
        for p in ranks(nx, ny):
            x, (o, which) = step(nx, ny, p), other(nx, ny, p)
            print(f"| {p} | {nx * ny / p:.0f} | {x['size']} | " + " | ".join(f"{1e6 * x['parts'][k]:.0f}" for k in names)
                  + f" | {1e6 * x['total']:.0f} | {x['total'] * run_steps(nx):.1f} | {ideal(nx, ny) / p / x['total']:.2f} | {ideal(nx, ny) / p / o:.2f} ({which}) |")
        print()
    print("## How far each mesh goes\n\n| mesh | messages cost | as built: fastest at | step [us] | half efficiency up to | other pressure solve: fastest at | step [us] | half efficiency up to |\n" + "|---" * 8 + "|")
    keep = dict(NET)
    for nx, ny in MESHES:
        for f in (1, 0.25):
            NET.update({k: f * keep[k] for k in ("alpha", "alpha_coll", "alpha_intra")})
            a, b = summary(nx, ny, lambda *x: step(*x)["total"]), summary(nx, ny, lambda *x: other(*x)[0])
            print(f"| {nx}x{ny} | {'as assumed' if f == 1 else 'a quarter'} | {a[0]} | {1e6 * a[1]:.0f} | {a[2]} | {b[0]} | {1e6 * b[1]:.0f} | {b[2]} |")
    NET.update(keep)
    print("\n## Weak scaling, time per step\n\n| cells per rank | mesh | ranks | stages | as built [us] | efficiency | other pressure solve [us] | efficiency |\n" + "|---" * 8 + "|")
    for n in (500, 2000):
        for nx, ny in MESHES + [(3200, 1280)]:
            p = nx * ny // n
            a, b = step(nx, ny, p)["total"], other(nx, ny, p)[0]
            e = ideal(nx, ny) / p
            print(f"| {n} | {nx}x{ny} | {p} | {stages(nx):.1f} | {1e6 * a:.0f} | {e / a:.2f} | {1e6 * b:.0f} | {e / b:.2f} |")


def self_test():
    assert abs(stages(200) - 11.0) < 1e-9 and 14.5 < stages(400) < 16.5, stages(400)      # 14.9 measured on 400x160
    assert grid(200, 80, 4) == (4, 1) and grid(200, 80, 16) == (8, 2) and grid(10, 4, 64) is None
    assert cache(0.5) == 1 and cache(100) == 2.56 and 1.13 < cache(6) < 1.41
    c = comm(200, 80, 4, 1, 1, 11, 8)                                                      # no neighbours in y
    assert c["messages"] == 2 * c["exchanges"] == 2 * (11 + 11 + 8 + 6) and c["allreduce"] == 28
    # the measured run is given back: parts of 4 ranks without messages
    x = step(200, 80, 4)["parts"]
    n = RUN["steps"]
    assert abs(x["fields"] * n - 20.0) < 0.5, x["fields"] * n
    assert abs(x["kernel"] * n - 24.5) < 1.5, x["kernel"] * n                              # a074: 24.5 s on the slowest rank
    assert step(200, 80, 1)["parts"]["all-to-all"] == 0
    big = [step(200, 80, p)["parts"]["all-to-all"] for p in (64, 128, 256)]
    assert big[0] < big[1] < big[2]
    assert step(200, 80, 256, "few", 16)["parts"]["all-to-all"] < big[2] and step(200, 80, 256, "phases")["parts"]["all-to-all"] < big[2]
    assert abs(off_node_line(2, 24) - 0.5) < 1e-12 and off_node_line(4, 48) == 1 and off_node_line(1, 5) == 0
    x = step(200, 80, 64, "rows")                                                          # 16 x 4: 4 * 15 + 2 * 3 messages per iteration
    assert x["grid"] == (16, 4) or x["grid"] == (8, 8), x["grid"]
    assert step(200, 80, 4, "rows")["parts"]["all-to-all"] < 2 * step(200, 80, 4)["parts"]["all-to-all"]
    # counted below the collectives, per iteration: grid, as built, rows
    for px, py, built, rows in ((2, 1, 4, 4), (1, 2, 2, 2), (2, 2, 8, 6), (3, 2, 14, 10), (8, 1, 28, 28), (4, 2, 20, 14), (2, 4, 16, 10), (1, 8, 14, 14)):
        assert (pressure_messages(px, py), pressure_messages(px, py, "rows")) == (built, rows), (px, py)
    # and step() charges that many: bytes for nothing, every message 1 s
    keep = dict(NET)
    NET.update(alpha=1.0, alpha_intra=1.0, node_Bps=1e30, node_mem_Bps=1e30)
    for p in (4, 8, 64):
        for kind in ("built", "rows"):
            x = step(200, 80, p, kind)
            assert abs(x["parts"]["all-to-all"] / RUN["its"] - pressure_messages(*x["grid"], kind)) < 1e-6, (p, kind)
    NET.update(keep)
    # counted with bench/mpicount, 100x40, 4x1 ranks (A-078, PR 245): 56.8 messages, 27.8 all-reduces, 31.8 all-to-alls per step
    c = comm(100, 40, 4, 1, 1, 7.1, 7.98)
    assert abs(c["messages"] / 56.8 - 1) < 0.02 and abs(c["allreduce"] / 27.8 - 1) < 0.02 and abs(c["alltoall"] / 31.8 - 1) < 0.02
    # and the halos since the stages send 32 bits: 9.4 stages, 7.8 iterations (record 2026-12-31-apratim-o036-halo): messages, bytes per step
    for px, py, messages, size in ((4, 1, 65.2, 250570), (4, 2, 97.8, 212693)):
        c = comm(100, 40, px, py, 1, 9.4, 7.8)
        assert abs(c["messages"] - messages) < 0.01 and abs(c["bytes_x"] + c["bytes_y"] - size) < 1, (px, py)
    assert off_node(48) == 0 and off_node(96) == 0.5 and link(48, 0)[0] == NET["alpha_intra"] and link(96, 1)[0] == NET["alpha"]
    print("counterflow2d.py self-test: passed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--comm", nargs=4, type=int, metavar=("NX", "NY", "PX", "PY"))
    ap.add_argument("--groups", type=int, default=1)
    ap.add_argument("--stages", type=float, default=RUN["stages"])
    ap.add_argument("--iterations", type=float, default=RUN["its"])
    o = ap.parse_args()
    if o.self_test:
        self_test()
    elif o.comm:
        print(comm(*o.comm, o.groups, o.stages, o.iterations))
    else:
        tables()
