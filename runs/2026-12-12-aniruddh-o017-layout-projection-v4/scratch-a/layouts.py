#!/usr/bin/env python3
"""O-017 layout study v4: v3 with the mg_tol 1e-2 operating point (A-012 spread: tol 1e-1 shifts the statistics). v3 was: v2 plus the MEASURED multigrid parameters (results/o017proj-v4/scratch-a/mg_measured.json: cost factor F at the
matched-accuracy tolerance, V-cycles per solve, halo planes per cycle per level, the solve share of a step), O-016 dropped (not adopted).
Original docstring: O-017 layout study: PROJECTED cost ratio pimpleFoam / ours (per unit simulated time) for each candidate layout, 1e3-1e6 ranks,
strong (1e9 pimpleFoam cells) and weak (4 boxes/rank), on 60x76x90 and 40x50x60, without and with the O-016+/O-015 cuts, under two
network scenarios (the spec's injection model; bisection-limited all-to-all, m0 = 128 nodes, exponent 1/3). Network and every new
parameter ASSUMED. Uses bench/model/geometry.py from THIS checkout (O-017 options) and the scorecard v2 calibration, via
results/o016proj/project_options.py. Run from the repo root: python3 results/o017proj-v4/scratch-a/layouts.py
"""
import copy, io, contextlib, json, runpy, sys
sys.argv = ["x", "results/wt-model/bench"]   # v4: the model with the as-built multigrid terms (branch aniruddh/A-015-model-mg)
with contextlib.redirect_stdout(io.StringIO()):
    m = runpy.run_path("results/o016proj/project_options.py")
geometry, spec, xo, xf, calf, dt = m["geometry"], m["spec"], m["xo"], m["xf"], m["calf"], m["dt"]
nt_share = m["poisson_nt_share"]
P = [1000, 3000, 10000, 30000, 100000, 300000, 1000000]
DT40 = 0.270940837
NET0 = dict(spec["network"], intra_node_Bps=1.0e11, alpha_intra_s=5e-7)            # on-node: ASSUMED 100 GB/s per node, 0.5 us
NETB = dict(NET0, bisection={"m0_nodes": 128, "exp": 1.0 / 3.0})                    # ASSUMED full-bisection island of 128 nodes
PHI3 = sum(nt_share(s) for s in ("stock", "x4", "x16")) / 3                          # direct-solve share of a step, 3 solves/step
MGM = json.load(open("results/o017proj-v4/scratch-a/mg_measured.json"))                       # A-012 measurements (see its "source")

def layout(name, g, cal, cuts):
    g = copy.deepcopy(g); S = g["alltoall"]["per_step"] / 4.0                       # solves per step: 3 as built, 1 with O-016
    phi = PHI3 if S == 3 else (PHI3 / 3) / (1 - 2 / 3 * PHI3)
    if name == "x-pencil as built":
        pass
    elif name == "x-pencil, y-comm node-local":
        g["node_local"] = "y"
    elif name.startswith("y-pencil"):
        g["decomp"] = "y-pencil"
        g["alltoall"] = {"per_step": 6 * S, "comms": ["x", "z"], "calls_per_step": {"x": 4 * S, "z": 2 * S}}
        if name == "y-pencil, x-comm node-local":
            g["node_local"] = "x"
    elif name.startswith("multigrid measured"):
        d = 1 if name.endswith("+1/decade") else 0
        g["decomp"] = "y-pencil"; g.pop("alltoall")
        g["pressure"] = {"model": "mg", "solves_per_step": S, "cost_factor": MGM["F"], "poisson_frac": MGM["phi_solve"],
                         "iters": MGM["cycles_per_solve"], "iters_per_decade": d, "halo_planes": MGM["halo_planes"],
                         "reductions_per_cycle": MGM["reductions_per_cycle"], "agglomeration": MGM["agglomeration"]}
    elif name.startswith("multigrid"):
        F, d = {"multigrid F=4": (4, 0), "multigrid F=10": (10, 0), "multigrid F=14": (14, 0), "multigrid F=10, iters +1/decade": (10, 1)}[name]
        g["decomp"] = "y-pencil"; g.pop("alltoall")
        g["pressure"] = {"model": "mg", "solves_per_step": S, "cost_factor": F, "poisson_frac": phi, "iters": 4,
                         "iters_per_decade": d, "halo_planes": 6}
    return g, cal

LAYOUTS = ["x-pencil as built", "x-pencil, y-comm node-local", "y-pencil, x-comm node-local", "y-pencil (no node-local)",
           "multigrid measured", "multigrid measured, iters +1/decade", "multigrid F=4", "multigrid F=10"]

def ratios(name, cutkw, box, dt_o, net):
    g0, cal = m["variant"](**cutkw)
    if box: g0["box_cells"] = box
    g, cal = layout(name, g0, cal, cutkw)
    sp = copy.deepcopy(spec); sp["network"] = net; sp["codes"]["ours"]["geometry"] = g
    out = {}
    for kind in ("strong", "weak"):
        row = []
        for p in P:
            sp["projection"]["ranks"] = [p]
            sp["projection"]["strong_cells"] = 1e9 if kind == "strong" else 4 * p * 40 * 50 * 30
            try:
                o = geometry.project(cal, sp, "ours", xo, net)[kind][0]; f = geometry.project(calf, sp, "openfoam", xf, net)[kind][0]
                row.append(((f["T"] / dt["openfoam"]) / (o["T"] / dt_o), o["dominant"][0], o["grid"]))
            except ValueError:
                row.append(None)
        out[kind] = row
    return out

MESH = {"60x76x90": (None, dt["ours"]), "40x50x60": ([40, 50, 60], DT40)}
CUTS = {"no cuts": {}, "O-015": dict(o15=True)}   # O-016 not adopted (o016-cfl-scan-m60x76x90); O-015 only affects all-to-alls
NETS = {"injection": NET0, "bisection m0=128": NETB}
res = []
L = [f"PHI3 (direct Poisson share of a step, 3 solves, measured median over sizes) = {PHI3:.3f}",
     f"multigrid MEASURED (A-012): {json.dumps({k: v for k, v in MGM.items() if k != 'source'})}", f"source: {MGM['source']}", ""]
for netname, net in NETS.items():
    for mesh, (box, dto) in MESH.items():
        for cutname, kw in CUTS.items():
            L += [f"### {mesh}, {cutname}, network: {netname}", "",
                  "| layout | kind | " + " | ".join(f"{p:.0e}" for p in P) + " | 1e6/1e5 |", "|---|---|" + "---|" * (len(P) + 1)]
            for name in LAYOUTS:
                r = ratios(name, kw, box, dto, net)
                for kind in ("strong", "weak"):
                    v = r[kind]
                    sl = f"{v[-1][0] / v[-3][0]:.2f}" if v[-1] and v[-3] else "n/a"
                    L.append(f"| {name} | {kind} | " + " | ".join("n/a" if x is None else f"{x[0]:.2f}{x[1]}" for x in v) + f" | {sl} |")
                    res.append({"net": netname, "mesh": mesh, "cuts": cutname, "layout": name, "kind": kind,
                                "ratio": [None if x is None else x[0] for x in v], "dominant": [None if x is None else x[1] for x in v],
                                "grid": [None if x is None else list(x[2]) for x in v]})
            L.append("")
L.append("(suffix: dominant term of ours: c compute, l latency, b bandwidth; 1e6/1e5 = ratio change over the last decade)")
open("results/o017proj-v4/scratch-a/layouts.md", "w").write("\n".join(L) + "\n")
json.dump({"P": P, "rows": res, "phi3": PHI3, "mg_measured": MGM}, open("results/o017proj-v4/scratch-a/layouts.json", "w"), indent=0)
print("\n".join(L))
