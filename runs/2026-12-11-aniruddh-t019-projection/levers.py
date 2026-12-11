#!/usr/bin/env python3
"""T-019 addendum (shortlist re-rank, 2026-12-12): two levers the geometry model can quantify for our solver. PROJECTED.
1. process-grid autotune: best p_y against the better of the naive valid grids p_y = 1 and p_y = N_y.
2. node-aware placement: the y sub-communicator (p_y <= ranks per node, rank order y-fastest) inside a node; y halo faces and
   the 6 y all-to-alls per step leave the network. On-node copies are treated as free (optimistic: they cost memory bandwidth).
Needs bench/model/geometry.py and spec codes.ours.geometry from PR #30 (paths below) and the scorecard manifest's comm entries."""
import json, math, sys
sys.path.insert(0, "/home/bespoke/bespoke-solvers/bench/model")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import geometry_mod as G, project as M   # geometry_mod = PR #30's bench/model/geometry.py
spec = json.load(open(__import__("pathlib").Path(__file__).resolve().parent / "spec_geom.json"))   # PR #30's spec.json
man = json.load(open("/home/bespoke/bespoke-solvers/results/eval/scorecard-v0/manifest.json"))
ld = lambda p: json.load(open(p))
geom = spec["codes"]["ours"]["geometry"]
cal = G.calibrate(geom, man["comm"]["ours"], spec["performance"]["sizes"], ld)
x = M.latency_exposure(ld(man["latency"]["ours"]["base"]), ld(man["latency"]["ours"]["injected"]))["exposure"]
net = spec["network"]
beta = net["ranks_per_node"] / net["node_bandwidth_Bps"]
for kind, k_of_p in (("weak", lambda p: 4 * p), ("strong", lambda p: 1e9 / 60000)):
    for p in (1000, 10000):
        k = k_of_p(p)
        Nx, Ny, Nz = 40 * math.sqrt(k), 50, 60 * math.sqrt(k)
        best = G.best_grid(cal, geom, p, k, net, x)
        naive = min(((py, G.step(cal, geom, p, k, net, x, (1, py, p / py))["T"]) for py in (1, 50) if p / py <= min(Nx, Nz)),
                    key=lambda t: t[1])

        def t_node(P):
            r = G.step(cal, geom, p, k, net, x, P)
            n, py = r["n_per_rank"], P[1]
            face, edges, nbr, _ = G.faces(r["N"], P)
            hy = 8.0 * (10 * edges["y"] + 12 * face["y"])
            a2a_y = 6 * 8.0 * n * cal["a2a_f"] * (py - 1) / py if py > 1 else 0.0
            lat_y = (10 * nbr["y"] + 6 * (py - 1)) * net["alpha_p2p_s"] * x
            return r["T"] - (hy + a2a_y) * beta - lat_y
        tn, pyn = min((t_node((1, py, p / py)), py) for py in G.PY_CANDS
                      if py <= Ny and py <= net["ranks_per_node"] and 1 <= p / py <= min(Nx, Nz))
        print(f"{kind:6} p={p:.0e}: best 1x{best['grid'][1]}x{best['grid'][2]:.0f} {best['T'] * 1e3:.1f} ms; naive p_y={naive[0]} "
              f"{naive[1] * 1e3:.1f} ms -> autotune saves {100 * (1 - best['T'] / naive[1]):.0f} %; node-aware (p_y={pyn}) "
              f"{tn * 1e3:.1f} ms saves {100 * (1 - tn / best['T']):.0f} %")
