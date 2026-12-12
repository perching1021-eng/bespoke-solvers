#!/usr/bin/env python3
"""Asymptotic trend of the PROJECTED speedup (Aniruddh 2026-12-12: 'at least asymptotically better'): ratio vs p from 1e3 to 1e6,
strong (1e9 pimpleFoam cells) and weak (4 boxes/rank). Same unmodified bench/model and calibration as project_options.py; only the
rank list is extended. A point where no valid x-pencil grid exists (p > N_y * min(N_x, N_z)) is shown as 'n/a' (ours cannot run there)."""
import copy, io, contextlib, runpy, sys
sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    m = runpy.run_path("results/o016proj/project_options.py")
geometry, spec, xo, xf, calf, dt = m["geometry"], m["spec"], m["xo"], m["xf"], m["calf"], m["dt"]
P = [1000, 3000, 10000, 30000, 100000, 300000, 1000000]
def ratios(kw, box=None, dt_o=None, net=None):
    net = net or spec["network"]; g, cal = m["variant"](**kw); sp = copy.deepcopy(spec); sp["network"] = net
    if box: g["box_cells"] = box
    sp["codes"]["ours"]["geometry"] = g; d = dt_o or dt["ours"]
    out = {}
    for kind in ("strong", "weak"):
        row = []
        for p in P:
            sp["projection"]["ranks"] = [p]
            if kind == "weak":  # project() also runs strong; give strong the weak problem's size so its grid check cannot blank the weak point
                sp["projection"]["strong_cells"] = 4 * p * 40 * 50 * 30
            try:
                o = geometry.project(cal, sp, "ours", xo, net)[kind][0]; f = geometry.project(calf, sp, "openfoam", xf, net)[kind][0]
                row.append(((f["T"] / dt["openfoam"]) / (o["T"] / d), o["dominant"], f["dominant"]))
            except ValueError:
                row.append(None)
        out[kind] = row
    return out
SC = [("as built, 60x76x90", {}, {}), ("O-016+ & O-015, 60x76x90", dict(o16plus=True, o15=True), {}),
      ("as built, 40x50x60", {}, dict(box=[40, 50, 60], dt_o=0.270940837)),
      ("O-016+ & O-015, 40x50x60", dict(o16plus=True, o15=True), dict(box=[40, 50, 60], dt_o=0.270940837)),
      ("all three, 40x50x60", dict(o16plus=True, o15=True, a04=True), dict(box=[40, 50, 60], dt_o=0.270940837))]
L = ["| scenario | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P)]
for name, kw, o in SC:
    r = ratios(kw, **o)
    for kind in ("strong", "weak"):
        L.append(f"| {name} | {kind} | " + " | ".join("n/a" if x is None else f"{x[0]:.2f} ({x[1][0]}/{x[2][0]})" for x in r[kind]) + " |")
txt = "\n".join(L) + "\n\n(c/l/b = dominant term of ours/pimpleFoam: compute, latency, bandwidth)"
open("results/o016proj/asymptote.md", "w").write(txt + "\n"); print(txt)
