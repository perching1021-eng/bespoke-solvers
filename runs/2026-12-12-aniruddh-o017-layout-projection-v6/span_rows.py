#!/usr/bin/env python3
"""O-017 projection v6 rows (A-021): v5 (o017-layout-projection-v5) with the multigrid cost factor of the vectorisable transfers,
F 1.32 -> 1.09 (np 5; 0.99 at np 1; record a021-mg-transfers-lab-12900k-2). Everything else as v5: the v4 'multigrid measured' layout
(2 fixed V(2,1) cycles, as-built terms, model #72) with the multigrid cost factor multiplied by the hierarchy's span ratio at each p, F_eff = F x span
(span = critical-path cells over the levels / perfect distribution, PoissonMG::spanRatio; first order: every level costs alike per cell).
Two span sets from results/a019 (span_projection.py, span_search.py):
  'chosen': mesh (whole boxes) and rank count chosen so the hierarchy divides: best span at every p (<= 1.03);
  'naive' : s x s boxes with s the nearest 2^a 3^b 5^c to sqrt(k) and the nearest smooth rank count, best valid grid (2.0-3.2 at >= 1e5).
Network ASSUMED (spec injection model), calibration and everything else as v4 (o017-layout-projection-v4). 60x76x90, no cuts.
Run from the repo root: python3 results/o017proj-v6/span_rows.py"""
import copy, io, contextlib, json, runpy, sys
sys.argv = ["x", "results/wt-model/bench"]
with contextlib.redirect_stdout(io.StringIO()):
    m = runpy.run_path("results/o016proj/project_options.py")
geometry, spec, xo, xf, calf, dt = m["geometry"], m["spec"], m["xo"], m["xf"], m["calf"], m["dt"]
NET0 = dict(spec["network"], intra_node_Bps=1.0e11, alpha_intra_s=5e-7)
MGM = json.load(open("results/o017proj-v6/mg_measured.json"))
P = [1000, 3000, 10000, 30000, 100000, 300000, 1000000]
SPAN = {   # results/a019/span_projection.md and span_search.txt (best grid at the given mesh and rank count)
    "chosen": {"strong": [1.019, 1.020, 1.000, 1.001, 1.002, 1.006, 1.027], "weak": [1.078, 1.007, 1.000, 1.000, 1.000, 1.000, 1.000]},
    "naive": {"strong": [1.019, 1.020, 1.045, 1.046, 2.033, 2.100, 3.167], "weak": [1.078, 1.007, 1.022, 1.022, 2.034, 1.000, 1.041]},
}
def ratio(kind, p, F):
    g0, cal = m["variant"]()
    g = copy.deepcopy(g0); S = g["alltoall"]["per_step"] / 4.0
    g["decomp"] = "y-pencil"; g.pop("alltoall")
    g["pressure"] = {"model": "mg", "solves_per_step": S, "cost_factor": F, "poisson_frac": MGM["phi_solve"],
                     "iters": MGM["cycles_per_solve"], "iters_per_decade": 0, "halo_planes": MGM["halo_planes"],
                     "reductions_per_cycle": MGM["reductions_per_cycle"], "agglomeration": MGM["agglomeration"]}
    sp = copy.deepcopy(spec); sp["network"] = NET0; sp["codes"]["ours"]["geometry"] = g
    sp["projection"]["ranks"] = [p]
    sp["projection"]["strong_cells"] = 1e9 if kind == "strong" else 4 * p * 40 * 50 * 30
    o = geometry.project(cal, sp, "ours", xo, NET0)[kind][0]; f = geometry.project(calf, sp, "openfoam", xf, NET0)[kind][0]
    return (f["T"] / dt["openfoam"]) / (o["T"] / dt["ours"]), o["dominant"][0]
L = ["| span set | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P)]
out = {}
for kind in ("strong", "weak"):
    r = [ratio(kind, p, MGM["F"]) for p in P]
    L.append(f"| F 1.09, span 1 | {kind} | " + " | ".join(f"{x:.2f}{d}" for x, d in r) + " |")
    out[f"v4-{kind}"] = [x for x, _ in r]
for kind in ("strong", "weak"):
    r = [ratio(kind, p, 1.32 * s) for p, s in zip(P, SPAN["chosen"][kind])]
    L.append(f"| v5 chosen (F 1.32) | {kind} | " + " | ".join(f"{x:.2f}{d}" for x, d in r) + " |")
    out[f"v5chosen-{kind}"] = [x for x, _ in r]
for name in ("chosen", "naive"):
    for kind in ("strong", "weak"):
        r = [ratio(kind, p, MGM["F"] * s) for p, s in zip(P, SPAN[name][kind])]
        L.append(f"| {name} | {kind} | " + " | ".join(f"{x:.2f}{d}" for x, d in r) + " |")
        out[f"{name}-{kind}"] = [x for x, _ in r]
L.append("")
L.append("(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED; suffix: dominant term of ours, c compute, l latency, b bandwidth)")
print("\n".join(L))
open("results/o017proj-v6/span_rows.md", "w").write("\n".join(L) + "\n")
json.dump({"P": P, "span": SPAN, "rows": out, "F": MGM["F"]}, open("results/o017proj-v6/span_rows.json", "w"), indent=1)
