#!/usr/bin/env python3
"""O-017 projection v9 = v8c (o017-layout-projection-v8c) on scorecard v7's box mesh 40x50x48 (spec #120, A-036). PROJECTED, network ASSUMED.
Changed from v8c, nothing else:
 1. ours' box_cells [60,76,90] -> [40,50,48] (the strong problem stays 1e9 pimpleFoam cells = 16 667 boxes, so ours has 1.6e9 cells
    instead of 6.84e9; weak keeps 4 boxes per rank);
 2. ours' compute calibration: v8c's own fit (geometry.calibrate per sized block, mpicount records, long - short) on the SAME block set
    re-measured on the new spacing (Ny 50, dx 4/40, dz 2/48): lab-2 job 354 (results/v9cal-m2, build-a037 = the v7 solver), b8..b96 on
    2x1x2 plus x22 = the v7 x16 mesh 160x50x192 on 2x1x2 as the large anchor (v8c: v8comm's x16 on 2x1x2);
 3. dt.ours 0.174837 -> 0.283915126 (v7's: the confirmation base run's window mean, a036-c1-confirmation-noise029);
 4. multigrid spans ('chosen', v5's rule) recomputed for 40x48 boxes (results/a037/v9_span.py, self-checked against the solver's chooser).
Kept from v8c: the model (results/wt-model, 20bd4ce), pimpleFoam's calibration and dt 0.2, the network (ASSUMED), the multigrid messaging
(mg_measured.json) and ours' latency exposure 1.137 as the primary (v8b's rule: the larger stock value; re-measured on the v7 mesh by
lab-2 job 355 at 1.108, rounds 1.105-1.127, shown as a sensitivity row).
Run from the repo root: python3 results/a037/v9proj.py"""
import copy, io, contextlib, json, runpy, sys, statistics
from pathlib import Path
sys.argv = ["x", "results/wt-model/bench"]
with contextlib.redirect_stdout(io.StringIO()):
    m = runpy.run_path("results/o016proj/project_options.py")
geometry, model, spec, xf, calf, dt, sizes = m["geometry"], m["model"], m["spec"], m["xf"], m["calf"], m["dt"], m["sizes"]
NET0 = dict(spec["network"], intra_node_Bps=1.0e11, alpha_intra_s=5e-7)
V8 = Path("results/v8comm"); CAL = Path("results/v9cal-m2"); OUT = Path("results/a037/v9")
lj = lambda p: json.loads(Path(p).read_text())
MGM = json.load(open("results/o017proj-v8/mg_measured.json"))
BOX = [40, 50, 48]
DT_OURS = 0.283915126
P = [1000, 3000, 10000, 30000, 100000, 300000, 1000000]
SP = json.load(open("results/a037/v9_span.json"))
SPAN = {k: [r["span"] for r in SP[k]] for k in ("strong", "weak")}
assert [r["p"] for r in SP["strong"]] == P
def g_new():
    g0, _ = m["variant"]()
    g = copy.deepcopy(g0); g["box_cells"] = list(BOX); return g
def run(kind, p, F, cal, xo, phi, box=BOX, dto=DT_OURS, net=None, k4=False):
    # net: network (default NET0, the injection-bound one as published); k4: weak only, ours' boxes per rank forced to 4 (orch 12:17
    # item 3: the FULL calibration with b96 kept, bypassing geometry.project's 'largest calibration point' rule)
    net = NET0 if net is None else net
    g0, _ = m["variant"]()
    g = copy.deepcopy(g0); S = g["alltoall"]["per_step"] / 4.0
    g["decomp"] = "y-pencil"; g.pop("alltoall"); g["box_cells"] = list(box)
    g["pressure"] = {"model": "mg", "solves_per_step": S, "cost_factor": F, "poisson_frac": phi,
                     "iters": MGM["cycles_per_solve"], "iters_per_decade": 0, "halo_planes": MGM["halo_planes"],
                     "reductions_per_cycle": MGM["reductions_per_cycle"], "agglomeration": MGM["agglomeration"]}
    sp = copy.deepcopy(spec); sp["network"] = net; sp["codes"]["ours"]["geometry"] = g
    sp["projection"]["ranks"] = [p]
    sp["projection"]["strong_cells"] = 1e9 if kind == "strong" else 4 * p * 40 * 50 * 30
    if k4 and kind == "weak":
        o = dict(geometry.best_grid(cal, g, p, 4 * p, net, xo))
        pr = {"compute": o["t_comp"], "latency": o["t_lat"], "bandwidth": o["t_bw"]}; o["dominant"] = max(pr, key=pr.get)
    else:
        o = geometry.project(cal, sp, "ours", xo, net)[kind][0]
    f = geometry.project(calf, sp, "openfoam", xf, net)[kind][0]
    return (f["T"] / dt["openfoam"]) / (o["T"] / dto), o, f
calMG = geometry.calibrate(m["g0"], {s: {k: str(V8 / f"mgmixed-{s}-{k}" / "record" / "record.json") for k in ("long", "short")}
                                     for s in ("stock", "x4", "x16")}, sizes, lj)
def med_long(d, n):
    recs = [(lj(Path(d) / f"{n}-long-r{r}" / "record" / "record.json"), Path(d) / f"{n}-long-r{r}" / "record" / "record.json") for r in (1, 2, 3)]
    ts = sorted(recs, key=lambda x: x[0]["points"][0]["median_time_per_step_s"])
    return str(ts[1][1])
PTS = {"b8": (16, 16), "b12": (24, 24), "b16": (32, 32), "b32": (64, 64), "b36": (72, 72), "b48": (96, 96), "b64": (128, 128),
       "b96": (192, 192), "x22": (160, 192)}
def cal_point(name, nx, nz):
    g = g_new(); g["box_cells"] = [nx, BOX[1], nz]
    e = {name: {"long": med_long(CAL, name), "short": str(CAL / f"{name}-short-r1" / "record" / "record.json")}}
    return geometry.calibrate(g, e, {name: (1, 1)}, lj)["cs"][0]
cs9 = [cal_point(n, *v) for n, v in PTS.items()]
cal9 = dict(calMG); cal9["cs"] = cs9
# WEAK problem = 4 boxes per rank (as v8c). The model takes the weak boxes per rank from the LARGEST calibration point (geometry.project:
# big = max n0). In v8c that was x16 (4 boxes per rank); here b96 (460,800 per rank = 4.8 boxes) is larger than x22 (384,000 = 4 boxes),
# which made ours' weak problem 4.8 boxes per rank against pimpleFoam's 4 (bug in the first v9 draft, found 2026-12-13 about 12:10 UTC, before
# it was sent or registered). Fix: the weak projection uses the calibration without b96, so its largest point is x22 = the v7 x16 mesh
# on 4 ranks, i.e. exactly 4 boxes per rank; the strong projection keeps every point.
cs9w = [c for c in cs9 if c["n0"] <= 4 * BOX[0] * BOX[1] * BOX[2]]
cal9w = dict(calMG); cal9w["cs"] = cs9w
CAL = {"strong": (cal9, cs9), "weak": (cal9w, cs9w)}
XO = 1.137
OUT.mkdir(parents=True, exist_ok=True)
v8c = json.load(open(".collab/coord/runs/2026-12-13-aniruddh-o017-layout-projection-v8c/proj.json"))
key = "v8c direct mixed, sized blocks (A-027)"
L = ["| row | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P)]
out = {"_doc": __doc__, "P": P, "xo": XO, "dt_ours": DT_OURS, "box": BOX, "span": SPAN, "rows": {}, "picked": {}, "abs": {},
       "c_cell": {c["size"]: c["c_cell"] for c in cs9}, "n0": {c["size"]: c["n0"] for c in cs9}}
for kind in ("strong", "weak"):
    calk, csk = CAL[kind]
    res = [run(kind, p, 1.0 * s_, calk, XO, 0.0) for p, s_ in zip(P, SPAN[kind])]
    if kind == "weak":
        assert all(abs(o["n_per_rank"] - 4 * BOX[0] * BOX[1] * BOX[2]) < 1 for _, o, _ in res), [o["n_per_rank"] for _, o, _ in res]
    L.append(f"| cells per rank (ours) | {kind} | " + " | ".join(f"{o['n_per_rank']:,.0f}" for _, o, _ in res) + " |")
    out["picked"][kind] = [model.pick(csk, o["n_per_rank"])["size"] for _, o, _ in res]
    L.append(f"| v9 calibration point used | {kind} | " + " | ".join(out["picked"][kind]) + " |")
    L.append(f"| **v9: 40x50x48, Ny-50 blocks, dt {DT_OURS:.4f}** | {kind} | " + " | ".join(f"**{x:.2f}{o['dominant'][0]}**" for x, o, _ in res) + " |")
    L.append(f"| v8c as published (60x76x90) | {kind} | " + " | ".join(f"{x:.2f}" for x in v8c["rows"][f"{key}|{kind}"]) + " |")
    out["rows"][kind] = [x for x, _, _ in res]
    out["abs"][kind] = [{"p": p, "ours_T_step": o["T"], "ours_parts": {k: o.get(k) for k in ("t_comp", "t_lat", "t_bw")},
                         "ours_n_per_rank": o["n_per_rank"], "of_T_step": f["T"], "of_n_per_rank": f.get("n_per_rank"),
                         "ours_T_per_t": o["T"] / DT_OURS, "of_T_per_t": f["T"] / dt["openfoam"]} for p, (_, o, f) in zip(P, res)]
    # sensitivity: the exposure measured on the v7 mesh (lab-2 job 355, results/v9expo-m2, stock 'mgs', 5 interleaved rounds)
    XN = json.load(open("results/v9expo-m2/exposure.json"))["mgs"]["exposure"]
    rn = [run(kind, p, 1.0 * s_, calk, XN, 0.0)[0] for p, s_ in zip(P, SPAN[kind])]
    L.append(f"| sens.: exposure {XN:.3f} (measured on 40x50x48, lab-2 job 355) | {kind} | " + " | ".join(f"{x:.2f}" for x in rn) + " |")
    out["rows"][kind + "|xo_v7mesh"] = rn; out["xo_v7mesh"] = XN
    # v8b/v8c's sensitivity rows (orch 10:38 UTC): the other machine's stock exposure and the largest single stock round (60x76x90)
    EXv = {mm: json.load(open(f"results/{dd}/exposure.json")) for mm, dd in (("lab-4", "mgexpo-m4"), ("d1", "mgexpo-d1"))}
    for lab, xv in (("other machine's stock value", min(EXv["lab-4"]["mgs"]["exposure"], EXv["d1"]["mgs"]["exposure"])),
                    ("largest single stock round", max(max(EXv[mm]["mgs"]["exposure_rounds"]) for mm in EXv))):
        rv = [run(kind, p, 1.0 * s_, calk, xv, 0.0)[0] for p, s_ in zip(P, SPAN[kind])]
        L.append(f"| sens.: exposure {xv:.3f} ({lab}, v8b) | {kind} | " + " | ".join(f"{x:.2f}" for x in rv) + " |")
        out["rows"][f"{kind}|xo{xv:.3f}"] = rv
    # sensitivity: latency exposure 2.0 (stress), as v8b/v8c
    rs = [run(kind, p, 1.0 * s_, calk, 2.0, 0.0)[0] for p, s_ in zip(P, SPAN[kind])]
    L.append(f"| sens.: exposure 2.0 (stress) | {kind} | " + " | ".join(f"{x:.2f}" for x in rs) + " |")
    out["rows"][kind + "|xo2"] = rs
# orch 12:17 item 3: the full calibration (b96 kept) with the weak k forced to 4 boxes per rank: dropping b96 must change only the box count
rk = [run("weak", p, 1.0 * s_, cal9, XO, 0.0, k4=True) for p, s_ in zip(P, SPAN["weak"])]
assert all(abs(o["n_per_rank"] - 4 * BOX[0] * BOX[1] * BOX[2]) < 1 for _, o, _ in rk)
dk = max(abs(a[0] / b - 1) for a, b in zip(rk, out["rows"]["weak"]))
L.append("| sens.: FULL calibration (b96 kept), weak k forced to 4 boxes per rank | weak | " + " | ".join(f"{x:.2f}" for x, _, _ in rk) + " |")
out["rows"]["weak|full_cal_k4"] = [x for x, _, _ in rk]; out["full_cal_k4_max_rel_diff"] = dk
# orch 12:17 item 4: decision B (ADR-0009 amendment 3), all 8 cells: injection and bisection networks x weak and strong x
# (1) R(1e6) >= 1 and (2) R(1e6)/R(1e5) >= 0.85; the bisection network as o017-v8c-decisionb-networks (m0 16 nodes, exp 1/3)
NETS = {"injection": NET0, "bisection": dict(NET0, bisection={"m0_nodes": 16, "exp": 1 / 3})}
DB = ["", "Decision B (Aniruddh, 13 Dec; ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85, on both networks, weak and strong.", "",
      "| network | kind | " + " | ".join(f"{p:.0e}" for p in P) + " | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |",
      "|---|---|" + "---|" * len(P) + "---|---|---|---|---|"]
out["decisionB"] = {}
for nn, net in NETS.items():
    for kind in ("strong", "weak"):
        calk, _ = CAL[kind]
        rr = [run(kind, p, 1.0 * s_, calk, XO, 0.0, net=net)[0] for p, s_ in zip(P, SPAN[kind])]
        r6, q = rr[-1], rr[-1] / rr[P.index(100000)]
        c1, c2 = r6 >= 1, q >= 0.85
        out["decisionB"][f"{nn}|{kind}"] = {"rows": rr, "R1e6": r6, "q": q, "c1": c1, "c2": c2}
        DB.append(f"| {nn} | {kind} | " + " | ".join(f"{x:.2f}" for x in rr) + f" | {r6:.2f} | {'PASS' if c1 else 'FAIL'} | {q:.2f} | "
                  f"{'PASS' if c2 else 'FAIL'} | {'PASS' if c1 and c2 else 'FAIL'} |")
same = all(abs(a - b) < 1e-12 for kd in ("strong", "weak")
           for a, b in zip(out["decisionB"][f"injection|{kd}"]["rows"], out["decisionB"][f"bisection|{kd}"]["rows"]))
out["decisionB_bisection_equals_injection"] = same
DB += ["", f"Bisection rows identical to injection rows: {same}. ADR-0009 amendment 3's caveat: the bisection model charges only "
       "all-to-all traffic, so for a halo-only code (ours on the multigrid route, and pimpleFoam) it is not independent evidence.",
       "For information only (outside the rule): under the exposure-2.0 stress row, R(1e6)/R(1e5) = strong "
       f"{out['rows']['strong|xo2'][-1] / out['rows']['strong|xo2'][P.index(100000)]:.2f}, weak "
       f"{out['rows']['weak|xo2'][-1] / out['rows']['weak|xo2'][P.index(100000)]:.2f}."]
L += DB
L += ["", "(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED, network ASSUMED; suffix: dominant term of ours, c compute, "
      "l latency, b bandwidth)",
      "c_cell [ns per cell per step, compute only], v9 blocks (Ny 50): " + ", ".join(f"{c['size']} ({c['n0']:,.0f}/rank) {c['c_cell']*1e9:.1f}" for c in cs9),
      "spans (chosen, v9_span.py): strong " + ", ".join(f"{x:.3f}" for x in SPAN["strong"]) + "; weak " + ", ".join(f"{x:.3f}" for x in SPAN["weak"]),
      f"ours latency exposure {XO} primary (v8b, 60x76x90; the larger stock value); measured on 40x50x48: see the sensitivity row; pimpleFoam unchanged (calibration, dt 0.2)"]
print(f"full-cal k4 vs primary, max relative difference: {dk:.4f}")
print("\n".join(L)); (OUT / "proj.md").write_text("\n".join(L) + "\n"); json.dump(out, open(OUT / "proj.json", "w"), indent=1)
