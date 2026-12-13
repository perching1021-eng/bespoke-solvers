#!/usr/bin/env python3
"""O-017 projection v8c on both network models (decision B, orch 04:09 UTC): v8c's rows (mixed, sized blocks) and v8b's FP64 rows,
each on the injection-bound network (NET0, as published) and on the bisection-bound one (NET0 + bisection m0 16 nodes, exp 1/3, as
geometry.py self-test 8), then decision B's pass/fail table: R(1e6) >= 1 and R(1e6)/R(1e5) >= 0.85, weak and strong, per precision.
v8c's text follows.
O-017 projection v8c = v8b with ours' mixed calibration taken on the block shapes a sized run has (A-027, lab-4 jobs 172-174).
Base text of v8b follows.
O-017 projection v8b = v8 direct with the MULTIGRID's measured latency exposure (orch 01:26Z item 2). Base text of v8 follows.
O-017 projection v8 (orch 00:21 UTC): v7 with ours' compute recalibrated for A-005 (vectorised Channel::rhs, #90, momentum -43..-48 %).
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
def run(kind, p, F, cal, xo, phi, net=None):
    net = NET0 if net is None else net
    g0, _ = m["variant"]()
    g = copy.deepcopy(g0); S = g["alltoall"]["per_step"] / 4.0
    g["decomp"] = "y-pencil"; g.pop("alltoall")
    g["pressure"] = {"model": "mg", "solves_per_step": S, "cost_factor": F, "poisson_frac": phi,
                     "iters": MGM["cycles_per_solve"], "iters_per_decade": 0, "halo_planes": MGM["halo_planes"],
                     "reductions_per_cycle": MGM["reductions_per_cycle"], "agglomeration": MGM["agglomeration"]}
    sp = copy.deepcopy(spec); sp["network"] = net; sp["codes"]["ours"]["geometry"] = g
    sp["projection"]["ranks"] = [p]
    sp["projection"]["strong_cells"] = 1e9 if kind == "strong" else 4 * p * 40 * 50 * 30
    o = geometry.project(cal, sp, "ours", xo, net)[kind][0]; f = geometry.project(calf, sp, "openfoam", xf, net)[kind][0]
    return (f["T"] / dt["openfoam"]) / (o["T"] / dt["ours"]), o
cal7 = m["variant"]()[1]; xo7 = m["xo"]
# 'direct': ours calibrated on the multigrid runs themselves (same job, np 4, run.dims auto, 2 fixed V(2,1) cycles), so c_cell already holds
# the multigrid solve and every layout effect (x split, shorter rows, x halos); then cost_factor 1 (no phi/F composition)
calMG = {pr: geometry.calibrate(m["g0"], {s: {k: str(V8 / f"mg{pr}-{s}-{k}" / "record" / "record.json") for k in ("long", "short")}
                                          for s in ("stock", "x4", "x16")}, sizes, lj) for pr in ("mixed", "double")}

# v8b: ours' latency exposure for the multigrid from interleaved base/inj20 long pairs (5 rounds each), np 4, mg mixed 2 fixed V(2,1):
#   lab-4 job 170 (results/mgexpo-m4) and d1 job 330 (results/mgexpo-d1); stock is the primary point (as v2 and v8 took the FFT exposure
#   from the stock pair, and the strong points >= 1e5 sit at 68k-6.8k cells per rank, below stock's 102k).
EX = {m: json.load(open(f"results/{d}/exposure.json")) for m, d in (("lab-4", "mgexpo-m4"), ("d1", "mgexpo-d1"))}
xo_mg = {"lab-4 stock": EX["lab-4"]["mgs"]["exposure"], "d1 stock": EX["d1"]["mgs"]["exposure"], "d1 x16": EX["d1"]["mgx"]["exposure"]}
E100 = json.load(open("results/mgexpo100-m4/exposure.json"))   # lab-4 job 171: 100 us per message (linearity, and x16 above the noise)
xo_mg.update({"lab-4 stock 100us": E100["mgs100"]["exposure"], "lab-4 x16 100us": E100["mgx100"]["exposure"]})
XO = max(xo_mg["lab-4 stock"], xo_mg["d1 stock"])      # primary: the larger stock value (conservative for ours)
XO_HI = max(max(EX[m]["mgs"]["exposure_rounds"]) for m in EX)   # sensitivity: the largest single stock round
rows = [("v8b direct, mg exposure %.3f (primary: larger stock value)" % XO, XO),
        ("sens.: mg exposure %.3f (other machine)" % min(xo_mg["lab-4 stock"], xo_mg["d1 stock"]), min(xo_mg["lab-4 stock"], xo_mg["d1 stock"])),
        ("sens.: mg exposure %.3f (largest single round)" % XO_HI, XO_HI),
        ("sens.: mg exposure 2.0 (stress)", 2.0),
        ("v8 direct as published, FFT exposure %.3f" % xo7, xo7)]

# v8c: replace the 4x1x1 calibration points (stock 15x76x90, x4 30x76x180) by box-spacing blocks of the shape a sized run has
# (2x1x2, hierarchy-sized): b8 8x76x8 (4.9k/rank), b12 (10.9k), b16 (19.5k), b32 (77.8k), b36 (98.5k), b48 (175k), b64 (311k),
# b96 (700k: the sized block at 1e4 ranks, 684k), x4 on 2x1x2
# (60x76x90, 410k), and x16 on 2x1x2 (120x76x180, 1.64M; v8's own point). Long record = the median of 3 interleaved rounds, short = r1.
import statistics as _st
def med_long(d, n):
    recs = [(lj(Path(d) / f"{n}-long-r{r}" / "record" / "record.json"), Path(d) / f"{n}-long-r{r}" / "record" / "record.json") for r in (1, 2, 3)]
    ts = sorted(recs, key=lambda x: x[0]["points"][0]["median_time_per_step_s"])
    return str(ts[1][1])
PTS = {  # name: (dir, Nx, Nz)
    "b8": ("results/blockshape3-m4", 16, 16), "b12": ("results/blockshape3-m4", 24, 24), "b16": ("results/blockshape3-m4", 32, 32),
    "b32": ("results/blockshape2-m4", 64, 64), "b36": ("results/blockshape2-m4", 72, 72), "b48": ("results/blockshape2-m4", 96, 96),
    "b64": ("results/blockshape4-m4", 128, 128), "b96": ("results/blockshape4-m4", 192, 192),
    "x22": ("results/blockshape-m4", 120, 180)}
def cal_point(name, d, nx, nz):
    g = copy.deepcopy(m["g0"]); g["box_cells"] = [nx, g["box_cells"][1], nz]
    e = {name: {"long": med_long(d, name), "short": str(Path(d) / f"{name}-short-r1" / "record" / "record.json")}}
    return geometry.calibrate(g, e, {name: (1, 1)}, lj)["cs"][0]
cs_sized = [cal_point(n, *v) for n, v in PTS.items()]
cs_sized.append(next(c for c in calMG["mixed"]["cs"] if c["size"] == "x16"))
calS = dict(calMG["mixed"]); calS["cs"] = cs_sized
cal441 = dict(calMG["mixed"])   # v8b's: stock 4x1x1, x4 4x1x1, x16 2x1x2
XO = 1.137   # v8b's ours latency exposure (o017-mg-exposure-lab-12900k{,-4})
NETS = {"injection": NET0, "bisection": dict(NET0, bisection={"m0_nodes": 16, "exp": 1 / 3})}
CALS = {"mixed (v8c, sized blocks)": calS, "FP64 (v8b calibration, 4x1x1 stock/x4)": calMG["double"]}
L = ["| precision | network | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|---|" + "---|" * len(P)]
out = {"P": P, "xo": XO, "rows": {}, "verdict": {},
       "openfoam_has_alltoall": bool(spec["codes"]["openfoam"]["geometry"].get("alltoall"))}
for pname, cal in CALS.items():
    for nname, net in NETS.items():
        for kind in ("strong", "weak"):
            r = [run(kind, p, 1.0 * sp_, cal, XO, 0.0, net) for p, sp_ in zip(P, SPAN[kind])]
            L.append(f"| {pname} | {nname} | {kind} | " + " | ".join(f"{x:.2f}{o['dominant'][0]}" for x, o in r) + " |")
            R = [x for x, _ in r]
            out["rows"][f"{pname}|{nname}|{kind}"] = R
            r6, r5 = R[P.index(1000000)], R[P.index(100000)]
            out["verdict"][f"{pname}|{nname}|{kind}"] = {"R1e6": r6, "R1e6_over_R1e5": r6 / r5, "c1": r6 >= 1.0, "c2": r6 / r5 >= 0.85}
L += ["", "(ratio R = pimpleFoam / ours cost per unit simulated time, PROJECTED, networks ASSUMED; suffix: dominant term of ours, c compute, l latency, b bandwidth)", "",
      "Decision B (Aniruddh, 13 Dec): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85, on both networks, weak and strong.", "",
      "| precision | network | kind | R(1e6) | (1) R(1e6) >= 1 | R(1e6)/R(1e5) | (2) >= 0.85 | verdict |", "|---|---|---|---|---|---|---|---|"]
for k, v in out["verdict"].items():
    pname, nname, kind = k.split("|")
    L.append(f"| {pname} | {nname} | {kind} | {v['R1e6']:.2f} | {'PASS' if v['c1'] else 'FAIL'} | {v['R1e6_over_R1e5']:.2f} | {'PASS' if v['c2'] else 'FAIL'} | {'PASS' if v['c1'] and v['c2'] else 'FAIL'} |")
same = all(abs(a - b) < 1e-12 for pn in CALS for kd in ("strong", "weak")
           for a, b in zip(out["rows"][f"{pn}|injection|{kd}"], out["rows"][f"{pn}|bisection|{kd}"]))
out["bisection_equals_injection"] = same
L += ["", f"bisection rows identical to injection rows: {same} (the bisection factor charges all-to-all bytes only; the multigrid route has no all-to-all, and pimpleFoam's geometry has none: {not out['openfoam_has_alltoall']})"]
# control: the same networks on the FFT layout of v7/v8 (all-to-all transposes), so the bisection network is seen to act where it can
def run_fft(kind, p, net):
    g0, cal = m["variant"]()
    sp = copy.deepcopy(spec); sp["network"] = net; sp["codes"]["ours"]["geometry"] = copy.deepcopy(g0)
    sp["projection"]["ranks"] = [p]
    sp["projection"]["strong_cells"] = 1e9 if kind == "strong" else 4 * p * 40 * 50 * 30
    try:
        o = geometry.project(cal, sp, "ours", m["xo"], net)[kind][0]
    except ValueError:   # the FFT pencils' rank cap (N_y-tied): no valid grid
        return float("nan")
    f = geometry.project(calf, sp, "openfoam", xf, net)[kind][0]
    return (f["T"] / dt["openfoam"]) / (o["T"] / dt["ours"])
for kind in ("strong", "weak"):
    ri = [run_fft(kind, p, NETS["injection"]) for p in P]; rb = [run_fft(kind, p, NETS["bisection"]) for p in P]
    out["rows"][f"control FFT v7 layout|injection|{kind}"] = ri; out["rows"][f"control FFT v7 layout|bisection|{kind}"] = rb
    L.append(f"control (FFT layout of v7, all-to-all transposes), {kind}: injection " + " / ".join(f"{x:.2f}" for x in ri) + "; bisection " + " / ".join(f"{x:.2f}" for x in rb))
print("\n".join(L)); open("results/o017proj-v8c-bis/proj.md", "w").write("\n".join(L) + "\n")
json.dump(out, open("results/o017proj-v8c-bis/proj.json", "w"), indent=1)
