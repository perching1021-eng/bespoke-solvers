#!/usr/bin/env python3
"""O-017 projection v10 = v9 (o017-layout-projection-v9) with the network-stack items of 13 Dec. PROJECTED, network ASSUMED (O-002 open).
Changed from v9, nothing else (model results/wt-model 20bd4ce, v9's run(), spans, exposure 1.137, pimpleFoam, dt, networks, decision B):
 1. ours' compute calibration re-measured with v9's recipe (job 354) on the current code, lab-2 job 385 (results/v10cal-m2), three
    binaries interleaved: main d5b3e50 = v10 BASE (A-039 stage 1 merged, default on; A-038 node blocks default on, the identity on one
    node), A-042 (6a9a057, reductions_fused=true) and A-041 (993d54b, mg_ca_smooth=true) as OPTION rows;
 2. the multigrid messaging H (mg_measured.json halo_planes 8, v9) scaled per variant by the measured multigrid sends and bytes per
    rank per step relative to v9's records (job 354), median over the 9 blocks (counts.py: measured p2p sends/bytes minus the non-MG
    halo plan). The model charges one H for both messages (latency) and bytes (bandwidth); v10 shows (a) the model as is, bracketing
    with H from the sends ratio and H from the bytes ratio, and (b) the exact split: latency at the sends H, bandwidth at the bytes H
    (a script-local wrapper of geometry.step; the model file is unchanged; the same as the optional 'halo_msgs' input proposed to orch);
 3. A-042's 3 fewer all-reduces per step come in through its calibration's measured collectives (k0), as every collective does in v9.
Run from the repo root: python3 results/v10/v10proj.py"""
import copy, io, contextlib, json, runpy, sys, statistics
from pathlib import Path
sys.argv = ["x", "results/wt-model/bench"]
with contextlib.redirect_stdout(io.StringIO()):
    m = runpy.run_path("results/o016proj/project_options.py")
geometry, model, spec, xf, calf, dt, sizes = m["geometry"], m["model"], m["spec"], m["xf"], m["calf"], m["dt"], m["sizes"]
# ---- A-055 audit sensitivity (NOT v11): the multigrid level count of geometry.step replaced by the solver's rule for x-z-only
# coarsening, Ls = round(1 + log2(Nz / 1.5)) (exact for the 40x50x48 box tilings; see results/a055/levels_audit.py), as a latency delta.
import math as _m
_orig_step = geometry.step
def _lev_step(cal, geom, p, k, net, x_lat, Pg):
    o = _orig_step(cal, geom, p, k, net, x_lat, Pg)
    if not FIX_LEV_G[0]: return o
    pr = geom.get("pressure")
    if not pr or pr.get("model") != "mg":
        return o
    bx, by, bz = geom["box_cells"]
    N = (bx * _m.sqrt(k), by, bz * _m.sqrt(k)); n = N[0] * N[1] * N[2] / p
    Lm = _m.ceil(_m.log2(max(n, 2.0)) / 3) + _m.ceil(_m.log2(p) / 3)
    Ls = round(1 + _m.log2(N[2] / 1.5))
    face, _, nbr, selfdir = geometry.faces(N, Pg)
    nn = sum(nbr[d] for d in "xyz" if not selfdir[d])
    cyc = pr["solves_per_step"] * (pr["iters"] + pr.get("iters_per_decade", 0.0) * max(0.0, _m.log10(p / 1e3)))
    hm = pr.get("halo_msgs", pr["halo_planes"])
    d = x_lat * cyc * hm * nn * (Ls - Lm) * net["alpha_p2p_s"]
    LEVLOG.append((p, round(k), Lm, Ls))
    o = dict(o); o["t_lat"] += d; o["T"] += d
    return o
LEVLOG = []
geometry.step = _lev_step
import os as _os0
FIX_LEV_G = [_os0.environ.get('FIX_LEV', '1') == '1']

# ---- A-055 audit sensitivity 2 (NOT v11): the step-collective term k0 alpha_coll ceil(log2 p) counts ALL measured collectives at np 4,
# which include the multigrid's own per-solve reduction (3 per step) and its agglomeration Gather + Scatter (12-18 per step). The MG
# branch charges both again (red x cyc at ceil(log2 p) alpha_coll; the agglomeration term). Here k0 is replaced by the non-MG count,
# Allreduce per step - solves per step, measured per calibration block (records results/v10cal-m2/<variant>/<block>-{long,short}-r1).
import os as _os
FIX_K0 = _os.environ.get("FIX_K0", "1") == "1"; FIX_LEV = _os.environ.get("FIX_LEV", "1") == "1"
def _nonmg(var):
    out = {}
    for b in ("b8", "b12", "b16", "b32", "b36", "b48", "b64", "b96", "x22"):
        ld = lambda s: json.load(open(f"results/v10cal-m2/{var}/{b}-{s}/record/record.json"))["points"][0]["median_run"]["mpi"]
        Lr, Sr = ld("long-r1"), ld("short-r1")
        nst = (Lr["by_category"]["collective"]["calls"] - Sr["by_category"]["collective"]["calls"]) / Lr["per_step"]["collective"]["calls"]
        ar = (Lr["functions"]["Allreduce"]["calls"]["mean"] - Sr["functions"]["Allreduce"]["calls"]["mean"]) / nst
        out[b] = ar - 3.0
    return out
NONMG = _nonmg("main")
K0LOG = []
_k0_inner = geometry.step
def _k0_step(cal, geom, p, k, net, x_lat, Pg):
    o = _k0_inner(cal, geom, p, k, net, x_lat, Pg)
    pr = geom.get("pressure")
    if not FIX_K0 or not pr or pr.get("model") != "mg": return o
    bx, by, bz = geom["box_cells"]; n = bx * _m.sqrt(k) * by * bz * _m.sqrt(k) / p
    c = geometry.law.pick(cal["cs"], n)
    if c["size"] not in NONMG: return o   # v9 calibration rows etc.: unchanged
    d = -x_lat * (c["k0"] - NONMG[c["size"]]) * net["alpha_coll_s"] * _m.ceil(_m.log2(p))
    K0LOG.append((p, c["size"], c["k0"], NONMG[c["size"]])); o = dict(o); o["t_lat"] += d; o["T"] += d; return o
geometry.step = _k0_step

# ---- A-055 audit sensitivity 3 (NOT v11): ours' MG halo messages and bytes on the solver's REAL hierarchy (agglomeration included),
# fitted at np 4 (fit_np4.py: 5.89 msgs per cycle x level x neighbour, 25.5 B per cycle x level face cell) and evaluated on integer
# meshes (scale_struct.py); applied here as real/model ratios of the MG latency and MG bytes terms, log-p interpolated.
FIX_STRUCT = _os.environ.get("FIX_STRUCT", "0") == "1"
BKEY = "bytes_eff" if _os.environ.get("STRUCT_BYTES", "raw") == "node" else "bytes"
import io as _io, contextlib as _cl
with _cl.redirect_stdout(_io.StringIO()):
    sys.path.insert(0, "results/a055"); import scale_struct as _ss
def _tab(kind):
    pts = []
    if kind == "weak":
        for j in range(5, 11):
            s = 2 ** j; px = pz = s // 2; Nx, Nz = 40 * s, 48 * s
            r, mm = _ss.real(Nx, Nz, px, pz, 4.0 * s, 2.0 * s), _ss.model(Nx, Nz, px, pz)
            pts.append((px * pz, r["msgs"] / mm["msgs"], r[BKEY] / mm["bytes"]))
    else:
        for px, pz in ((32, 32), (64, 96), (128, 96), (256, 256), (512, 192), (512, 512), (1024, 768), (1024, 1024)):
            r, mm = _ss.real(5120, 6144, px, pz, 512.0, 256.0), _ss.model(5120, 6144, px, pz)
            pts.append((px * pz, r["msgs"] / mm["msgs"], r[BKEY] / mm["bytes"]))
    return sorted(pts)
TAB = {"weak": _tab("weak"), "strong": _tab("strong")}
def _interp(kind, p, i):
    t = TAB[kind]; x = _m.log(p)
    if p <= t[0][0]: return t[0][i]
    if p >= t[-1][0]:   # linear in log p from the last two points
        (p1, *a), (p2, *b) = t[-2], t[-1]
        return b[i - 1] + (b[i - 1] - a[i - 1]) * (x - _m.log(p2)) / (_m.log(p2) - _m.log(p1))
    for (p1, *a), (p2, *b) in zip(t, t[1:]):
        if p1 <= p <= p2:
            w = (x - _m.log(p1)) / (_m.log(p2) - _m.log(p1)); return a[i - 1] + w * (b[i - 1] - a[i - 1])
STLOG = []
_st_inner = geometry.step
def _st_step(cal, geom, p, k, net, x_lat, Pg):
    o = _st_inner(cal, geom, p, k, net, x_lat, Pg)
    pr = geom.get("pressure")
    if not FIX_STRUCT or not pr or pr.get("model") != "mg": return o
    bx, by, bz = geom["box_cells"]; N = (bx * _m.sqrt(k), by, bz * _m.sqrt(k)); n = N[0] * N[1] * N[2] / p
    kind = "weak" if abs(n - 4 * bx * by * bz) < 1 else "strong"
    face, _, nbr, selfdir = geometry.faces(N, Pg)
    fb = sum(face[d] for d in "xyz" if not selfdir[d]); nn = sum(nbr[d] for d in "xyz" if not selfdir[d])
    cyc = pr["solves_per_step"] * (pr["iters"] + pr.get("iters_per_decade", 0.0) * max(0.0, _m.log10(p / 1e3)))
    levels = _m.ceil(_m.log2(max(n, 2.0)) / 3) + _m.ceil(_m.log2(p) / 3)
    hm = pr.get("halo_msgs", pr["halo_planes"])
    lat_mg = x_lat * cyc * hm * nn * levels * net["alpha_p2p_s"]
    beta = net["ranks_per_node"] / net["node_bandwidth_Bps"]
    bw_mg = cyc * pr["halo_planes"] * 8.0 * fb * 4.0 / 3.0 * beta
    rm, rb = _interp(kind, p, 1), _interp(kind, p, 2)
    dl, db = (rm - 1) * lat_mg, (rb - 1) * bw_mg
    STLOG.append((kind, p, rm, rb, lat_mg, bw_mg))
    o = dict(o); o["t_lat"] += dl; o["t_bw"] += db; o["T"] += dl + db; return o
geometry.step = _st_step
NET0 = dict(spec["network"], intra_node_Bps=1.0e11, alpha_intra_s=5e-7)
V8 = Path("results/v8comm"); CAL9 = Path("results/v9cal-m2"); CAL10 = Path("results/v10cal-m2"); OUT = Path("results/a055/out-struct")
lj = lambda p: json.loads(Path(p).read_text())
MGM = json.load(open("results/o017proj-v8/mg_measured.json"))
BOX = [40, 50, 48]
DT_OURS = 0.283915126
P = [1000, 3000, 10000, 30000, 100000, 300000, 1000000]
SP = json.load(open("results/a037/v9_span.json"))
SPAN = {k: [r["span"] for r in SP[k]] for k in ("strong", "weak")}
assert [r["p"] for r in SP["strong"]] == P
XO = 1.137
PTS = {"b8": (16, 16), "b12": (24, 24), "b16": (32, 32), "b32": (64, 64), "b36": (72, 72), "b48": (96, 96), "b64": (128, 128),
       "b96": (192, 192), "x22": (160, 192)}

# ---- the exact split (2b): geometry.step with latency at H_msgs and bandwidth at H_bytes (pressure keys 'halo_msgs'/'halo_planes')
_step0 = geometry.step
def _step_split(cal, geom, p, k, net, x_lat, Pg):
    pr = geom.get("pressure") or {}
    if "halo_msgs" not in pr:
        return _step0(cal, geom, p, k, net, x_lat, Pg)
    gm = copy.deepcopy(geom); gm["pressure"]["halo_planes"] = pr["halo_msgs"]; gm["pressure"].pop("halo_msgs")
    gb = copy.deepcopy(geom); gb["pressure"].pop("halo_msgs")
    om, ob = _step0(cal, gm, p, k, net, x_lat, Pg), _step0(cal, gb, p, k, net, x_lat, Pg)
    assert abs(om["t_comp"] - ob["t_comp"]) < 1e-15 and abs(om["t_intra"] - ob["t_intra"]) < 1e-15
    o = dict(ob); o["t_lat"] = om["t_lat"]; o["T"] = ob["t_comp"] + om["t_lat"] + ob["t_bw"]
    return o
geometry.step = _step_split   # best_grid looks step up in the module, so it optimises the split cost

def g_new():
    g0, _ = m["variant"]()
    g = copy.deepcopy(g0); g["box_cells"] = list(BOX); return g
def run(kind, p, F, cal, xo, phi, Hm, Hb, box=BOX, dto=DT_OURS, net=None):
    # v9's run() unchanged but for the multigrid H: halo_planes = Hb (bytes); halo_msgs = Hm (messages) when it differs
    net = NET0 if net is None else net
    g0, _ = m["variant"]()
    g = copy.deepcopy(g0); S = g["alltoall"]["per_step"] / 4.0
    g["decomp"] = "y-pencil"; g.pop("alltoall"); g["box_cells"] = list(box)
    g["pressure"] = {"model": "mg", "solves_per_step": S, "cost_factor": F, "poisson_frac": phi,
                     "iters": MGM["cycles_per_solve"], "iters_per_decade": 0, "halo_planes": Hb,
                     "reductions_per_cycle": MGM["reductions_per_cycle"], "agglomeration": MGM["agglomeration"]}
    if Hm != Hb:
        g["pressure"]["halo_msgs"] = Hm
    sp = copy.deepcopy(spec); sp["network"] = net; sp["codes"]["ours"]["geometry"] = g
    sp["projection"]["ranks"] = [p]
    sp["projection"]["strong_cells"] = 1e9 if kind == "strong" else 4 * p * 40 * 50 * 30
    o = geometry.project(cal, sp, "ours", xo, net)[kind][0]
    f = geometry.project(calf, sp, "openfoam", xf, net)[kind][0]
    return (f["T"] / dt["openfoam"]) / (o["T"] / dto), o, f
calMG = geometry.calibrate(m["g0"], {s: {k: str(V8 / f"mgmixed-{s}-{k}" / "record" / "record.json") for k in ("long", "short")}
                                     for s in ("stock", "x4", "x16")}, sizes, lj)
def med_long(d, n):
    recs = [(lj(Path(d) / f"{n}-long-r{r}" / "record" / "record.json"), Path(d) / f"{n}-long-r{r}" / "record" / "record.json") for r in (1, 2, 3)]
    return str(sorted(recs, key=lambda x: x[0]["points"][0]["median_time_per_step_s"])[1][1])
def cal_point(d, name, nx, nz):
    g = g_new(); g["box_cells"] = [nx, BOX[1], nz]
    e = {name: {"long": med_long(d, name), "short": str(Path(d) / f"{name}-short-r1" / "record" / "record.json")}}
    return geometry.calibrate(g, e, {name: (1, 1)}, lj)["cs"][0]
def cal_set(d):   # v9's construction: strong keeps every block; weak drops b96 so its largest point is x22 = 4 boxes per rank
    cs = [cal_point(d, n, *v) for n, v in PTS.items()]
    cw = [c for c in cs if c["n0"] <= 4 * BOX[0] * BOX[1] * BOX[2]]
    a = dict(calMG); a["cs"] = cs; b = dict(calMG); b["cs"] = cw
    return {"strong": (a, cs), "weak": (b, cw)}

# ---- counts vs mpicount: multigrid sends and bytes per rank per step (np 4, 2x1x2) = measured p2p minus the non-MG halo plan
g0, _ = m["variant"](); S = g0["alltoall"]["per_step"] / 4.0
def mg_counts(d):
    out = {}
    for name, (nx, nz) in PTS.items():
        q = geometry.per_step(lj(med_long(d, name)), lj(Path(d) / f"{name}-short-r1" / "record" / "record.json"))
        nb, sb, nm, sm = geometry.halo((nx, 50, nz), (2, 1, 2), g0["halo"])
        out[name] = {"mg_sends": q["m0"] - (nm + sm), "mg_bytes": q["b0"] - (nb + sb), "sends": q["m0"], "bytes": q["b0"], "k0": q["k0"],
                     "c_cell": None}
    return out
VARS = {"v9 (job 354, v7 binary)": CAL9, "base: main d5b3e50": CAL10 / "main", "option A-042": CAL10 / "a042", "option A-041": CAL10 / "a041"}
CNT = {v: mg_counts(d) for v, d in VARS.items()}
v9c = CNT["v9 (job 354, v7 binary)"]
RAT = {}
for v, c in CNT.items():
    rm = [c[b]["mg_sends"] / v9c[b]["mg_sends"] for b in PTS]; rb = [c[b]["mg_bytes"] / v9c[b]["mg_bytes"] for b in PTS]
    RAT[v] = {"sends": statistics.median(rm), "bytes": statistics.median(rb), "sends_range": (min(rm), max(rm)), "bytes_range": (min(rb), max(rb))}
H9 = MGM["halo_planes"]

OUT.mkdir(parents=True, exist_ok=True)
v9 = json.load(open(".collab/coord/runs/2026-12-13-aniruddh-o017-layout-projection-v9/proj.json"))
L = ["## Counts vs mpicount (np 4, 2x1x2, per rank per step; long - short; multigrid = measured p2p minus the non-MG halo plan)", "",
     "| variant | block | sends | MG sends | MG bytes | collectives | MG sends / v9 | MG bytes / v9 |", "|---|---|---|---|---|---|---|---|"]
for v, c in CNT.items():
    for b in ("b8", "b32", "b64", "x22"):
        L.append(f"| {v} | {b} | {c[b]['sends']:.1f} | {c[b]['mg_sends']:.1f} | {c[b]['mg_bytes']/1e6:.3f} MB | {c[b]['k0']:.2f} | "
                 f"{c[b]['mg_sends']/v9c[b]['mg_sends']:.3f} | {c[b]['mg_bytes']/v9c[b]['mg_bytes']:.3f} |")
L += ["", "| variant | MG sends / v9 (median, range over 9 blocks) | MG bytes / v9 (median, range) | H msgs | H bytes |", "|---|---|---|---|---|"]
for v, r in RAT.items():
    L.append(f"| {v} | {r['sends']:.3f} ({r['sends_range'][0]:.3f}-{r['sends_range'][1]:.3f}) | {r['bytes']:.3f} "
             f"({r['bytes_range'][0]:.3f}-{r['bytes_range'][1]:.3f}) | {H9 * r['sends']:.2f} | {H9 * r['bytes']:.2f} |")
L += ["", "## Projection: pimpleFoam / ours cost per unit simulated time (PROJECTED, network ASSUMED)", "",
      "| row | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P)]
out = {"_doc": __doc__, "P": P, "xo": XO, "dt_ours": DT_OURS, "box": BOX, "counts": CNT, "ratios": RAT, "rows": {}, "abs": {}, "c_cell": {}}
CALS = {"base": cal_set(CAL10 / "main"), "a042": cal_set(CAL10 / "a042"), "a041": cal_set(CAL10 / "a041"), "v9": cal_set(CAL9)}
for nm, cc in CALS.items():
    out["c_cell"][nm] = {c["size"]: c["c_cell"] for c in cc["strong"][1]}
    out.setdefault("k0", {})[nm] = {c["size"]: c["k0"] for c in cc["strong"][1]}
rb, ra42, ra41 = RAT["base: main d5b3e50"], RAT["option A-042"], RAT["option A-041"]
ROWS = [  # name, calibration, H msgs, H bytes, exact split?
    ("v9 (as published)", "v9", H9, H9),
    ("v10 base: recalibrated, H as v9 (8)", "base", H9, H9),
    ("**v10 base** (main: A-039 s1, exact split)", "base", H9 * rb["sends"], H9 * rb["bytes"]),
    ("base, model as is: H from sends", "base", H9 * rb["sends"], H9 * rb["sends"]),
    ("base, model as is: H from bytes", "base", H9 * rb["bytes"], H9 * rb["bytes"]),
    ("option A-042 (exact split)", "a042", H9 * ra42["sends"], H9 * ra42["bytes"]),
    ("option A-041 (exact split)", "a041", H9 * ra41["sends"], H9 * ra41["bytes"]),
    ("option A-041, model as is: H from sends", "a041", H9 * ra41["sends"], H9 * ra41["sends"]),
    ("option A-041, model as is: H from bytes", "a041", H9 * ra41["bytes"], H9 * ra41["bytes"]),
]
for kind in ("strong", "weak"):
    for name, cn, Hm, Hb in ROWS:
        calk, _ = CALS[cn][kind]
        res = [run(kind, p, 1.0 * s_, calk, XO, 0.0, Hm, Hb) for p, s_ in zip(P, SPAN[kind])]
        if kind == "weak":
            assert all(abs(o["n_per_rank"] - 4 * BOX[0] * BOX[1] * BOX[2]) < 1 for _, o, _ in res)
        bold = name.startswith("**")
        L.append(f"| {name} | {kind} | " + " | ".join((f"**{x:.2f}{o['dominant'][0]}**" if bold else f"{x:.2f}{o['dominant'][0]}") for x, o, _ in res) + " |")
        out["rows"][f"{name}|{kind}"] = [x for x, _, _ in res]
        out["abs"][f"{name}|{kind}"] = [{"p": p, "ours_T_step": o["T"], "ours_parts": {k: o.get(k) for k in ("t_comp", "t_lat", "t_bw")},
                                         "of_T_step": f["T"], "of_parts": {k: f.get(k) for k in ("t_comp", "t_lat", "t_bw")}} for p, (_, o, f) in zip(P, res)]
    L.append(f"| v9 published (check) | {kind} | " + " | ".join(f"{x:.2f}" for x in v9["rows"][kind]) + " |")
# v9 reproduced by this script (same calibration, H 8): must equal v9's published rows
d9 = max(abs(a / b - 1) for kd in ("strong", "weak") for a, b in zip(out["rows"][f"v9 (as published)|{kd}"], v9["rows"][kd]))
pass  # sensitivity copy: v9 reproduction is not expected (d9 printed below)
out["v9_reproduced_max_rel_diff"] = d9
BASE = "**v10 base** (main: A-039 s1, exact split)"
# sensitivity rows for the base, as v9: exposure measured on the v7 mesh (job 355), v8b's other-machine and largest-round values, stress 2.0
XN = json.load(open("results/v9expo-m2/exposure.json"))["mgs"]["exposure"]
EXv = {mm: json.load(open(f"results/{dd}/exposure.json")) for mm, dd in (("lab-4", "mgexpo-m4"), ("d1", "mgexpo-d1"))}
SENS = [(f"sens.: exposure {XN:.3f} (measured on 40x50x48, lab-2 job 355)", XN),
        (None, min(EXv["lab-4"]["mgs"]["exposure"], EXv["d1"]["mgs"]["exposure"])),
        (None, max(max(EXv[mm]["mgs"]["exposure_rounds"]) for mm in EXv)), ("sens.: exposure 2.0 (stress)", 2.0)]
SENS[1] = (f"sens.: exposure {SENS[1][1]:.3f} (other machine's stock value, v8b)", SENS[1][1])
SENS[2] = (f"sens.: exposure {SENS[2][1]:.3f} (largest single stock round, v8b)", SENS[2][1])
L += ["", "## Sensitivity of the v10 base (as v9)", "", "| row | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P)]
for kind in ("strong", "weak"):
    calk, _ = CALS["base"][kind]
    for lab, xv in SENS:
        rr = [run(kind, p, 1.0 * s_, calk, xv, 0.0, H9 * rb["sends"], H9 * rb["bytes"])[0] for p, s_ in zip(P, SPAN[kind])]
        L.append(f"| {lab} | {kind} | " + " | ".join(f"{x:.2f}" for x in rr) + " |")
        out["rows"][f"base|{kind}|xo{xv:.3f}"] = rr
q2s = out["rows"]["base|strong|xo2.000"][-1] / out["rows"]["base|strong|xo2.000"][P.index(100000)]
q2w = out["rows"]["base|weak|xo2.000"][-1] / out["rows"]["base|weak|xo2.000"][P.index(100000)]
L.append(f"For information (outside decision B's rule): under the exposure-2.0 stress row, R(1e6)/R(1e5) = strong {q2s:.2f}, weak {q2w:.2f}; "
         f"strong R(1e6) = {out['rows']['base|strong|xo2.000'][-1]:.2f}.")
# decision B, as v9: (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85, injection and bisection networks, strong and weak, for the base
NETS = {"injection": NET0, "bisection": dict(NET0, bisection={"m0_nodes": 16, "exp": 1 / 3})}
DB = ["", "## Decision B for the v10 base (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85", "",
      "| network | kind | " + " | ".join(f"{p:.0e}" for p in P) + " | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |",
      "|---|---|" + "---|" * len(P) + "---|---|---|---|---|"]
out["decisionB"] = {}
for nn, net in NETS.items():
    for kind in ("strong", "weak"):
        calk, _ = CALS["base"][kind]
        rr = [run(kind, p, 1.0 * s_, calk, XO, 0.0, H9 * rb["sends"], H9 * rb["bytes"], net=net)[0] for p, s_ in zip(P, SPAN[kind])]
        r6, q = rr[-1], rr[-1] / rr[P.index(100000)]
        c1, c2 = r6 >= 1, q >= 0.85
        out["decisionB"][f"{nn}|{kind}"] = {"rows": rr, "R1e6": r6, "q": q, "c1": c1, "c2": c2}
        DB.append(f"| {nn} | {kind} | " + " | ".join(f"{x:.2f}" for x in rr) + f" | {r6:.2f} | {'PASS' if c1 else 'FAIL'} | {q:.2f} | "
                  f"{'PASS' if c2 else 'FAIL'} | {'PASS' if c1 and c2 else 'FAIL'} |")
L += DB
# compute-only ratio (v9's definition): weak p = 1e3, (pimpleFoam compute / dt_of) / (ours compute / dt_ours)
a = out["abs"][f"{BASE}|weak"][0]
co = (a["of_parts"]["t_comp"] / dt["openfoam"]) / (a["ours_parts"]["t_comp"] / DT_OURS)
out["compute_only_ratio_weak_1e3"] = co
a9 = out["abs"]["v9 (as published)|weak"][0]
co9 = (a9["of_parts"]["t_comp"] / dt["openfoam"]) / (a9["ours_parts"]["t_comp"] / DT_OURS)
L += ["", "## Weak p = 1e3, parts per step (ms)", "", "| | ours v9 | ours v10 base | pimpleFoam |", "|---|---|---|---|"]
for k, lab in (("t_comp", "compute"), ("t_lat", "latency"), ("t_bw", "bandwidth (network ASSUMED)")):
    L.append(f"| {lab} | {a9['ours_parts'][k]*1e3:.1f} | {a['ours_parts'][k]*1e3:.1f} | {a['of_parts'][k]*1e3:.1f} |")
L.append(f"| total | {a9['ours_T_step']*1e3:.1f} | {a['ours_T_step']*1e3:.1f} | {a['of_T_step']*1e3:.1f} |")
L += ["", f"Compute-only ratio (weak, 1e3): v10 base {co:.2f}; v9 {co9:.2f}.",
      "c_cell [ns per cell per step], strong set: " + "; ".join(f"{nm}: " + ", ".join(f"{s} {v*1e9:.1f}" for s, v in d.items()) for nm, d in out["c_cell"].items()),
      "collectives per step (k0, mpicount): " + "; ".join(f"{nm}: " + ", ".join(f"{s} {v:.1f}" for s, v in d.items()) for nm, d in out["k0"].items()),
      f"v9 reproduced by this script with v9's calibration and H 8: max relative difference {d9:.1e}.",
      "(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 primary as v9; pimpleFoam unchanged)"]
print("\n".join(L)); (OUT / "proj.md").write_text("\n".join(L) + "\n"); json.dump(out, open(OUT / "proj.json", "w"), indent=1, default=str)

if FIX_STRUCT:
    seen = {}
    for kind, p, rm, rb, lm, bm in STLOG: seen[(kind, p)] = (rm, rb, lm, bm)
    print("STRUCT ratios real/model (msgs, bytes) and the model's MG latency / MG bandwidth terms (us):")
    for (kind, p), (rm, rb, lm, bm) in sorted(seen.items()):
        if p in P: print(f"  {kind} {p:.0e}: msgs x{rm:.2f}, bytes x{rb:.2f} ({BKEY})")
