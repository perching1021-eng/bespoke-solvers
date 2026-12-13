#!/usr/bin/env python3
"""O-017 projection v8 (orch 00:21 UTC): v7 with ours' compute recalibrated for A-005 (vectorised Channel::rhs, #90, momentum -43..-48 %).
- ours' calibration: geometry.calibrate on NEW comm records made with the A-005 build (lab-4 job 168, results/v8comm: d1 job 140's recipe,
  FFT at run.dims mpi, np 4, long/short per size, mpicount), instead of scorecard v2's (d1 job 140, scalar rhs).
- latency exposure: v7's (scorecard v2's stock inj20 pair, 1.596) in the primary rows. A-005 changes compute, not messaging; the new
  inj20 pair gives 0.843, a measurement difference between the two series, shown as a sensitivity row only. pimpleFoam's calibration is unchanged (scorecard v2, d1; lab-4's OpenFOAM agrees within 4 %).
- phi (the FFT solve's share of the step, as v3 took it at np 1, stock) rescaled for A-005: phi' = 0.275 x 98.26 / 73.17 = 0.369
  (a005-rhs-split-lab-12900k-4: stock np 1 step A 98.26 -> H 73.17 ms, poisson 34.59 -> 34.64 ms, unchanged).
- F(n) per precision from v7's fn.json (MG / FFT poisson_solve; A-005 does not touch either solve), picked by nearest log n among the
  np 4/5 points ('shared', primary) or the np 1 points ('single'); spans 'chosen'; network ASSUMED; model as v4-v7.
Run from the repo root: python3 results/o017proj-v8/proj.py"""
import copy, io, contextlib, json, math, runpy, sys
from pathlib import Path
sys.argv = ["x", "results/wt-model/bench"]
with contextlib.redirect_stdout(io.StringIO()):
    m = runpy.run_path("results/o016proj/project_options.py")
geometry, model, spec, xf, calf, dt, sizes = m["geometry"], m["model"], m["spec"], m["xf"], m["calf"], m["dt"], m["sizes"]
NET0 = dict(spec["network"], intra_node_Bps=1.0e11, alpha_intra_s=5e-7)
V8 = Path("results/v8comm")
lj = lambda p: json.loads(Path(p).read_text())
entries = {s: {k: str(V8 / f"ours-{s}-{k}" / "record" / "record.json") for k in ("long", "short")} for s in ("stock", "x4", "x16")}
cal8 = geometry.calibrate(m["g0"], entries, sizes, lj)
le = model.latency_exposure(lj(V8 / "ours-stock-long/record/record.json"), lj(V8 / "ours-stock-inj20-long/record/record.json"))
xo8 = le["exposure"] if le["exposure"] is not None else 1.0
MGM = json.load(open("results/o017proj-v8/mg_measured.json"))
FN = json.load(open("results/o017proj-v8/fn.json"))
PHI8 = 0.275 * 98.26 / 73.17
P = [1000, 3000, 10000, 30000, 100000, 300000, 1000000]
SPAN = {"strong": [1.019, 1.020, 1.000, 1.001, 1.002, 1.006, 1.027], "weak": [1.078, 1.007, 1.000, 1.000, 1.000, 1.000, 1.000]}
def pickF(n, prec, regime):
    pts = [r for r in FN if (r["np"] >= 4) == (regime == "shared")]
    r = min(pts, key=lambda r: abs(math.log(r["n"] / n)))
    return r[f"F_{prec}"]
def run(kind, p, F, cal, xo, phi):
    g0, _ = m["variant"]()
    g = copy.deepcopy(g0); S = g["alltoall"]["per_step"] / 4.0
    g["decomp"] = "y-pencil"; g.pop("alltoall")
    g["pressure"] = {"model": "mg", "solves_per_step": S, "cost_factor": F, "poisson_frac": phi,
                     "iters": MGM["cycles_per_solve"], "iters_per_decade": 0, "halo_planes": MGM["halo_planes"],
                     "reductions_per_cycle": MGM["reductions_per_cycle"], "agglomeration": MGM["agglomeration"]}
    sp = copy.deepcopy(spec); sp["network"] = NET0; sp["codes"]["ours"]["geometry"] = g
    sp["projection"]["ranks"] = [p]
    sp["projection"]["strong_cells"] = 1e9 if kind == "strong" else 4 * p * 40 * 50 * 30
    o = geometry.project(cal, sp, "ours", xo, NET0)[kind][0]; f = geometry.project(calf, sp, "openfoam", xf, NET0)[kind][0]
    return (f["T"] / dt["openfoam"]) / (o["T"] / dt["ours"]), o
cal7 = m["variant"]()[1]; xo7 = m["xo"]
# 'direct': ours calibrated on the multigrid runs themselves (same job, np 4, run.dims auto, 2 fixed V(2,1) cycles), so c_cell already holds
# the multigrid solve and every layout effect (x split, shorter rows, x halos); then cost_factor 1 (no phi/F composition)
calMG = {pr: geometry.calibrate(m["g0"], {s: {k: str(V8 / f"mg{pr}-{s}-{k}" / "record" / "record.json") for k in ("long", "short")}
                                          for s in ("stock", "x4", "x16")}, sizes, lj) for pr in ("mixed", "double")}
L = ["| row | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P)]
out = {"P": P, "rows": {}, "n": {}, "phi8": PHI8, "xo8": xo8, "xo7": xo7,
       "c_cell": {"v7": {c["size"]: c["c_cell"] for c in cal7["cs"]}, "v8": {c["size"]: c["c_cell"] for c in cal8["cs"]}}}
for kind in ("strong", "weak"):
    out["n"][kind] = [run(kind, p, 1.0, cal8, xo7, PHI8)[1]["n_per_rank"] for p in P]
    L.append(f"| cells per rank (ours) | {kind} | " + " | ".join(f"{x:,.0f}" for x in out["n"][kind]) + " |")
for regime in ("shared", "single"):
    for prec in ("mix", "dbl"):
        for kind in ("strong", "weak"):
            vers = [("v7", cal7, xo7, MGM["phi_solve"]), ("v8", cal8, xo7, PHI8)]
            if regime == "shared": vers.append(("v8 (exposure 0.843)", cal8, xo8, PHI8))
            for ver, cal, xo, phi in vers:
                Fs = [pickF(n, prec, regime) for n in out["n"][kind]]
                r = [run(kind, p, F * s, cal, xo, phi) for p, F, s in zip(P, Fs, SPAN[kind])]
                name = f"{ver} {'mixed' if prec == 'mix' else 'FP64'}, F from np {'4/5' if regime == 'shared' else '1'}"
                L.append(f"| {name} | {kind} | " + " | ".join(f"{x:.2f}{o['dominant'][0]}" for x, o in r) + " |")
                out["rows"][f"{ver}-{prec}-{regime}-{kind}"] = [x for x, _ in r]
for prec, pr in (("mix", "mixed"), ("dbl", "double")):
    for kind in ("strong", "weak"):
        r = [run(kind, p, 1.0 * sp_, calMG[pr], xo7, 0.0) for p, sp_ in zip(P, SPAN[kind])]
        L.append(f"| v8 direct {'mixed' if prec == 'mix' else 'FP64'} (multigrid runs as calibration) | {kind} | " + " | ".join(f"{x:.2f}{o['dominant'][0]}" for x, o in r) + " |")
        out["rows"][f"v8direct-{prec}-{kind}"] = [x for x, _ in r]
out["c_cell"]["mg_mixed"] = {c["size"]: c["c_cell"] for c in calMG["mixed"]["cs"]}
out["c_cell"]["mg_double"] = {c["size"]: c["c_cell"] for c in calMG["double"]["cs"]}
L += ["", "(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED, network ASSUMED; suffix: dominant term of ours, c compute, l latency, b bandwidth)",
      f"phi v7 {MGM['phi_solve']:.3f} -> v8 {PHI8:.3f}; latency exposure ours v7 {xo7:.3f} -> v8 {xo8:.3f}",
      "c_cell [ns per cell per step] v7 -> v8: " + ", ".join(f"{s} {out['c_cell']['v7'][s]*1e9:.1f} -> {out['c_cell']['v8'][s]*1e9:.1f}" for s in ("stock", "x4", "x16")),
      "c_cell multigrid runs (direct) mixed / FP64: " + ", ".join(f"{s} {out['c_cell']['mg_mixed'][s]*1e9:.1f} / {out['c_cell']['mg_double'][s]*1e9:.1f}" for s in ("stock", "x4", "x16"))]
print("\n".join(L)); open("results/o017proj-v8/proj.md", "w").write("\n".join(L) + "\n")
json.dump(out, open("results/o017proj-v8/proj.json", "w"), indent=1)
