#!/usr/bin/env python3
"""O-017 projection v7 (orch 23:16 UTC): v6 with a SIZE-DEPENDENT multigrid cost factor F(n), for FP64 and for mixed precision.
v4-v6 took F from the stock mesh at np 5 (82k cells per rank, in cache). Here F(n) = multigrid / FFT poisson_solve measured at
82k-6.6M cells per rank (fn.json, from d1 job 326, main 228e534) and picked by nearest log(n) the way bench/model/project.py's pick()
picks c_cell:
  'shared'   (primary, agreed with orch 23:38 UTC): among the np 4/5 points (memory bandwidth shared by busy cores, as on a full cluster node);
  'single'   (shown alongside): among the np 1 points.
n per rank at each p comes from the model itself (a first pass with F = 1; the grid choice does not depend on F's compute factor).
Everything else as v6 (o017-layout-projection-v6): the v4 'multigrid measured' layout (2 fixed V(2,1) cycles, as-built terms, model #72),
F_eff = F(n) x span ('chosen' spans: runs sized for the hierarchy), network ASSUMED (spec injection model), calibration as v4.
Run from the repo root: python3 results/o017proj-v7/proj.py"""
import copy, io, contextlib, json, math, runpy, sys
sys.argv = ["x", "results/wt-model/bench"]
with contextlib.redirect_stdout(io.StringIO()):
    m = runpy.run_path("results/o016proj/project_options.py")
geometry, spec, xo, xf, calf, dt = m["geometry"], m["spec"], m["xo"], m["xf"], m["calf"], m["dt"]
NET0 = dict(spec["network"], intra_node_Bps=1.0e11, alpha_intra_s=5e-7)
MGM = json.load(open("results/o017proj-v7/mg_measured.json"))
FN = json.load(open("results/o017proj-v7/fn.json"))
P = [1000, 3000, 10000, 30000, 100000, 300000, 1000000]
SPAN = {"strong": [1.019, 1.020, 1.000, 1.001, 1.002, 1.006, 1.027], "weak": [1.078, 1.007, 1.000, 1.000, 1.000, 1.000, 1.000]}   # v5/v6 'chosen'
def pickF(n, prec, regime):
    pts = [r for r in FN if (r["np"] >= 4) == (regime == "shared")]
    r = min(pts, key=lambda r: abs(math.log(r["n"] / n)))
    return r[f"F_{prec}"], r
def run(kind, p, F):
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
    return (f["T"] / dt["openfoam"]) / (o["T"] / dt["ours"]), o
L = ["| row | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P)]
out = {"P": P, "rows": {}, "n": {}, "F": {}}
for kind in ("strong", "weak"):
    n = [run(kind, p, 1.0)[1]["n_per_rank"] for p in P]
    out["n"][kind] = n
    L.append(f"| cells per rank (ours) | {kind} | " + " | ".join(f"{x:,.0f}" for x in n) + " |")
for kind in ("strong", "weak"):
    r = [run(kind, p, MGM["F"] * s) for p, s in zip(P, SPAN[kind])]
    L.append(f"| v6 (F 1.09 everywhere) | {kind} | " + " | ".join(f"{x:.2f}{o['dominant'][0]}" for x, o in r) + " |")
    out["rows"][f"v6-{kind}"] = [x for x, _ in r]
for regime in ("shared", "single"):
    for prec in ("dbl", "mix"):
        for kind in ("strong", "weak"):
            Fs = [pickF(n, prec, regime)[0] for n in out["n"][kind]]
            r = [run(kind, p, F * s) for p, F, s in zip(P, Fs, SPAN[kind])]
            name = f"v7 {'FP64' if prec == 'dbl' else 'mixed'}, F from np {'4/5' if regime == 'shared' else '1'}"
            L.append(f"| {name} | {kind} | " + " | ".join(f"{x:.2f}{o['dominant'][0]}" for x, o in r) + " |")
            L.append(f"| &nbsp;&nbsp;F(n) used | {kind} | " + " | ".join(f"{F:.2f}" for F in Fs) + " |")
            out["rows"][f"{prec}-{regime}-{kind}"] = [x for x, _ in r]; out["F"][f"{prec}-{regime}-{kind}"] = Fs
L += ["", "(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED; suffix: dominant term of ours, c compute, l latency, b bandwidth)"]
print("\n".join(L)); open("results/o017proj-v7/proj.md", "w").write("\n".join(L) + "\n")
json.dump(out, open("results/o017proj-v7/proj.json", "w"), indent=1)
