"""Desk check (A-072 follow-up): does counting the z faces as (lx + 2G) x Ny (poisson_mg.cpp ghosts(): whole planes, x ghost
columns included; G = 1 without mg_ca_smooth) remove the growth with np of the busiest-rank MG bytes residual (host6 job 021)?"""
import json, sys, math
sys.path.insert(0, "bench/model"); import geometry
SC = json.load(open("results/v11b/out/structure_constants.json"))
THR = 2.0 ** -16 * 17811.263381092474
N = (240, 50, 192); NP = {4: 2, 16: 4, 64: 8}; G = 1
def pieces(q, zplus):
    st = {"box_cells": [60, 50, 48], "box_len": [4.0, 2.0], "fp64_shift_below": THR, "share": "raw", "msgs_per_level_neighbour": 1, "msgs_per_agg": 0, "bytes_per_face_cell": 1}
    px, pz, nx, nz = geometry.reference_tiling(N, (q, 1, q), st)
    H = geometry.mg_hierarchy(px * nx, pz * nz, px, pz, 4.0 / 60, 2.0 / 48)
    ny = N[1]; byts = cb = 0.0; lv = []
    for idx, (kind, NX, NZ, qx, qz, lx, lz, hlx, hlz) in enumerate(H):
        if kind == "agg": continue
        m = 2.0 if 2.0 * (1.0 / hlx ** 2 + 1.0 / hlz ** 2) < THR else 1.0
        b = 0.0
        if qx > 1: b += 2 * ny * lz * m
        if qz > 1: b += 2 * ny * (lx + (2 * G if zplus else 0)) * m
        lv.append((NX, NZ, qx, qz, lx, lz, m, b))
        if idx == len(H) - 1: cb += b
        else: byts += b
    return byts, cb, lv
rows = {r["np"]: r for r in SC["rows"]}
for zplus in (False, True):
    P = {np_: pieces(q, zplus) for np_, q in NP.items()}
    meas = {np_: rows[np_]["mg_bytes_per_cycle"]["max"] for np_ in NP}
    c = sum(P[n][0] * (meas[n] - 4 * P[n][1]) for n in NP) / sum(P[n][0] ** 2 for n in NP)
    print(f"z face {'lx+2G' if zplus else 'lx   '}: refit c = {c:.3f} B/face cell;", "  ".join(f"np{n}: meas/model {meas[n] / (c * P[n][0] + 4 * P[n][1]):.3f}" for n in NP))
    if zplus:
        for n in NP:
            print(f"  np{n} levels (NX x NZ on qx x qz, block lx x lz, FP64 x2?):", "; ".join(f"{a}x{b} {c_}x{d} {e}x{f} m{g:.0f}" for a, b, c_, d, e, f, g, _ in P[n][2]))

print("\n-- with the inter-cycle exchange as its own term (measured per solve / 2 cycles), the levels fitted on the rest --")
for zplus in (False, True):
    P = {np_: pieces(q, zplus) for np_, q in NP.items()}
    ic = {n: rows[n]["intercycle_bytes_per_solve"]["max"] / 2 for n in NP}
    meas = {n: rows[n]["mg_bytes_per_cycle"]["max"] - ic[n] for n in NP}
    c = sum(P[n][0] * (meas[n] - 4 * P[n][1]) for n in NP) / sum(P[n][0] ** 2 for n in NP)
    print(f"z face {'lx+2G' if zplus else 'lx   '}: c = {c:.3f};", "  ".join(f"np{n}: {meas[n] / (c * P[n][0] + 4 * P[n][1]):.3f} (ic {ic[n]:.0f})" for n in NP))

print("\n-- + the level directly above an agglomeration: one more exchange per cycle (prolongFrom from an agg returns 0: no post-sweep skip) --")
def pieces2(q, zplus, extra):
    st = {"box_cells": [60, 50, 48], "box_len": [4.0, 2.0]}
    px, pz, nx, nz = geometry.reference_tiling(N, (q, 1, q), st)
    H = geometry.mg_hierarchy(px * nx, pz * nz, px, pz, 4.0 / 60, 2.0 / 48)
    ny = N[1]; byts = cb = 0.0; nabove = 0
    for idx, (kind, NX, NZ, qx, qz, lx, lz, hlx, hlz) in enumerate(H):
        if kind == "agg": continue
        m = 2.0 if 2.0 * (1.0 / hlx ** 2 + 1.0 / hlz ** 2) < THR else 1.0
        b = 0.0
        if qx > 1: b += 2 * ny * lz * m
        if qz > 1: b += 2 * ny * (lx + (2 * G if zplus else 0)) * m
        if idx == len(H) - 1: cb += b; continue
        above = idx + 1 < len(H) and H[idx + 1][0] == "agg"
        nabove += above and b > 0
        byts += b * ((1 + extra) if above else 1.0)
    return byts, cb, nabove
for zplus in (False, True):
    P = {n: pieces2(q, zplus, 1 / 6) for n, q in NP.items()}
    meas = {n: rows[n]["mg_bytes_per_cycle"]["max"] for n in NP}
    c = sum(P[n][0] * (meas[n] - 4 * P[n][1]) for n in NP) / sum(P[n][0] ** 2 for n in NP)
    print(f"z face {'lx+2G' if zplus else 'lx   '}, above-agg x7/6: c = {c:.3f};", "  ".join(f"np{n}: {meas[n] / (c * P[n][0] + 4 * P[n][1]):.3f} ({P[n][2]} levels above an agg with comm)" for n in NP))
