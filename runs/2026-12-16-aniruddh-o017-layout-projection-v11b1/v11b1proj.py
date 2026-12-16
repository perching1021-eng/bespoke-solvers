#!/usr/bin/env python3
"""O-017 projection v11b.1 (A-072 follow-up; orch's decision (a), 09:36 UTC 16 Dec) = v11b with ours' multigrid bytes corrected in
bench/model (PR #218: z planes carry the 2G x ghost columns; one more exchange per cycle on a level directly above an agglomeration;
bytes constant refitted 24.641 -> 23.074 on host6 job 021, results/v11b1/v11b1_counts.py). Everything else is v11b's (calibration,
dt, geometry, spans, pimpleFoam, rows). The x1.136 sensitivity row is dropped: its reason (the np 64 bytes residual) is fixed, the
busiest-rank bytes are now 0.997 / 1.003 / 1.011 of the measured at np 4 / 16 / 64. Not pre-registered: computed desk-side
(a072-mg-bytes-residual-desk) after v11b was verified and before the model change was proposed. The primary row is asserted equal to
that desk check's. Model: V11B1_MODEL (default bench/model, main after #218). Run from the repo root: python3 results/v11b1/v11b1proj.py
--- v11b's docstring follows ---
O-017 projection v11b (A-072; Aniruddh's HUMAN DECISION 2 of 16 Dec, relayed by orch 07:06/07:16 UTC) = v11.1 recalibrated on v9:
pre-registration results/v11b/prereg-v11b.md (to orch 07:22 UTC + addendum 07:26, OK 07:28, before any run). Changes from v11.1, nothing
else: (1) ours' compute calibration on D1 blocks, lab-4 job 543 (results/v11bcal-m4; job 542 was stopped, its long runs < 10 s; main f2e2835a + the v9 keys + the three A-071 keys
= the new defaults' path), each block's median over its 5 rounds (re-timed blocks: the re-time's 5); (2) ours' dt 0.229784532
(a063-regate-v9keys); (3) D1 geometry: box 60x50x48, weak reference block 120x96 (2x2 boxes) with the legal-q rule, strong reference mesh
7680x6144 (128x128 boxes), spans from results/v11b/v11b_span.py; (4) the multigrid structure constants kept or refitted on host6 job 021's
counts (results/v11b/v11b_counts.py); (5) the primary row is node share vs fair-timing pimpleFoam (0.954, item1-ofhyg-retime-d1).
PROJECTED, network ASSUMED (O-002 open). Run from the repo root: python3 results/v11b/v11bproj.py; V11B_MODE=v111 reruns v11.1's inputs
through this script and asserts results/v111/out/proj.json's rows bit for bit (out: results/v11b/out-v111repro).
--- v11.1's docstring follows ---
O-017 projection v11.1 (A-064, batch D of the external re-audit) = v11 with the model's D1 and D2 fixes only (branch
aniruddh/A-064-batch-d-model): D1 the weak reference tiling takes the nearest q whose multigrid the solver accepts (coarsest grid
<= 4096 x-z cells; q 174, 315, 549 at 3e4, 1e5, 3e5 instead of 173, 316, 548), strong reference meshes asserted legal; D2 the
coarsest level's prolongation ghost exchange (one message per neighbour per cycle where the coarsest grid is spread over ranks,
FP32 bytes). Same calibration, inputs and rows as v11; pre-registered in the msg to orch of 14 Dec (A-064). The v11 table is
compared point by point at the end. Run from the repo root: python3 results/v111/v111proj.py
--- v11's docstring follows ---
O-017 projection v11 (A-055) = v10's inputs (results/v10/v10proj.py: calibration lab-2 job 385, main d5b3e50; pimpleFoam, dt, networks,
spans, exposure 1.137) with the model's multigrid and collective terms from bench/model/geometry.py's pressure.structure (branch
aniruddh/A-055-model-v11): the solver's real x-z hierarchy on the busiest rank's chain (5.89 msgs per cycle x level x neighbour + 4.0
per agglomeration stage; 25.5 B per cycle x level face cell; A-054's FP64 levels x2), node share (primary) or raw bytes, and k0 'global'
(Allreduce minus the solves' reductions; the multigrid's gathers/scatters charged once). Pre-registration results/a055/prereg-v11.md.
PROJECTED, network ASSUMED (O-002 open). Run from the repo root: python3 results/v11/v11proj.py
--- v10's docstring follows ---
O-017 projection v10 = v9 (o017-layout-projection-v9) with the network-stack items of 13 Dec. PROJECTED, network ASSUMED (O-002 open).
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
import copy, io, contextlib, json, os, runpy, sys, statistics
MODE = os.environ.get("V11B_MODE", "v11b")
assert MODE in ("v11b", "v111"), MODE
V11B = MODE == "v11b"
from pathlib import Path
sys.argv = ["x", "results/v111/bench"]   # model -> results/wt-v11/bench/model (v11); eval/spec.json = the spec v10 ran with (wt-model 20bd4ce)
with contextlib.redirect_stdout(io.StringIO()):
    m = runpy.run_path("results/o016proj/project_options.py")
geometry, model, spec, xf, calf, dt, sizes = m["geometry"], m["model"], m["spec"], m["xf"], m["calf"], m["dt"], m["sizes"]
NET0 = dict(spec["network"], intra_node_Bps=1.0e11, alpha_intra_s=5e-7)
V8 = Path("results/v8comm"); CAL9 = Path("results/v9cal-m2"); CAL10 = Path("results/v10cal-m2"); OUT = Path("results/v11b1/out" if V11B else "results/v11b1/out-v111repro")
lj = lambda p: json.loads(Path(p).read_text())
MGM = json.load(open("results/o017proj-v8/mg_measured.json"))
BOX11 = [40, 50, 48]
BOX = [60, 50, 48] if V11B else BOX11
DT_OURS = 0.229784532 if V11B else 0.283915126
P = [1000, 3000, 10000, 30000, 100000, 300000, 1000000]
SP = json.load(open("results/v11b/v11b_span.json" if V11B else "results/a037/v9_span.json"))
SPAN = {k: [r["span"] for r in SP[k]] for k in ("strong", "weak")}
assert [r["p"] for r in SP["strong"]] == P
XO = 1.137
PTS11 = {"b8": (16, 16), "b12": (24, 24), "b16": (32, 32), "b32": (64, 64), "b36": (72, 72), "b48": (96, 96), "b64": (128, 128),
         "b96": (192, 192), "x22": (160, 192)}
PTSB = {k: v for k, v in PTS11.items() if k != "x22"}; PTSB["d1x16"] = (240, 192)
CALB = Path("results/v11bcal-m4")
def rounds_of(name):   # v11b: the long rounds that stand for a block (the re-time's when it was re-timed); None = excluded
    if not V11B:
        return (1, 2, 3)
    rt = CALB / "spread-retime.txt"
    if rt.exists():
        for ln in rt.read_text().split("\n"):
            f = ln.split()
            if f and f[0] == name:
                return None if float(f[1]) > 5.0 else (6, 7, 8, 9, 10)
    return (1, 2, 3, 4, 5)
PTS = {k: v for k, v in (PTSB if V11B else PTS11).items() if rounds_of(k)}
EXCLUDED = [k for k in (PTSB if V11B else PTS11) if k not in PTS]
assert len(PTS) >= 7, f"v11b not calibrated: {len(PTS)} of 9 blocks within the spread rule (excluded {EXCLUDED})"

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
    g = copy.deepcopy(g0); g["box_cells"] = list(BOX)
    if V11B:
        g["halo"] = dict(json.load(open("results/v11b/out/structure_constants.json"))["halo"])
    return g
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
def med_long(d, n, rounds=(1, 2, 3)):   # the block's median round (odd count: the median is one round's record)
    recs = [(lj(Path(d) / f"{n}-long-r{r}" / "record" / "record.json"), Path(d) / f"{n}-long-r{r}" / "record" / "record.json") for r in rounds]
    return str(sorted(recs, key=lambda x: x[0]["points"][0]["median_time_per_step_s"])[len(recs) // 2][1])
def cal_point(d, name, nx, nz):
    g = g_new(); g["box_cells"] = [nx, BOX[1], nz]
    e = {name: {"long": med_long(d, name, rounds_of(name)), "short": str(Path(d) / f"{name}-short-r1" / "record" / "record.json")}}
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
    for name, (nx, nz) in PTS11.items():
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
    rm = [c[b]["mg_sends"] / v9c[b]["mg_sends"] for b in PTS11]; rb = [c[b]["mg_bytes"] / v9c[b]["mg_bytes"] for b in PTS11]   # v10's blocks (v11b: PTS has d1x16)
    RAT[v] = {"sends": statistics.median(rm), "bytes": statistics.median(rb), "sends_range": (min(rm), max(rm)), "bytes_range": (min(rb), max(rb))}
H9 = MGM["halo_planes"]


OUT.mkdir(parents=True, exist_ok=True)
v10 = json.load(open(".collab/coord/runs/2026-12-13-aniruddh-o017-layout-projection-v10/proj.json"))
CALS = {"base": cal_set(CALB / "main" if V11B else CAL10 / "main")}
rb = RAT["base: main d5b3e50"]
HM10, HB10 = H9 * rb["sends"], H9 * rb["bytes"]
THR = 2.0 ** -16 * 17811.263381092474   # A-054: FP64 where 2(1/hx^2 + 1/hz^2) < 2^-16 max_j |b_j| (Ny 50, ratio 10.7028; results/item3/shift_loss.py)
ST = {"msgs_per_level_neighbour": 5.89, "msgs_per_agg": 4.0, "bytes_per_face_cell": 25.5, "box_len": [4.0, 2.0],
      "fp64_shift_below": THR, "k0": "global"}
if V11B:   # (4): v11b_counts.py writes the verdict (kept within 5 % at every np, else the refit on host6 job 021's counts)
    SC = json.load(open("results/v11b1/out/structure_constants.json"))   # v11b.1: refitted with the corrected form (23.074)
    ST.update(SC["constants"])
    # orch 07:52 UTC (before any v11b number): a sensitivity row with ours' multigrid bytes x the np 64 residual (measured / refit
    # model, busiest rank) at every p >= 64, Decision B on it; the residual grows with np, so the true under-count at 1e5-1e6 may
    # be larger. Script-local wrapper of geometry.mg_structure (step() looks it up in the module at call time); the model is unchanged.
    R64 = [r for r in SC["rows"] if r["np"] == 64][0]
    BYTES_FAC = R64["mg_bytes_per_cycle"]["max"] / R64.get("refit_bytes", R64["model_bytes"])
    _mgs0 = geometry.mg_structure
    def _mgs_bytes(N, P_, st, R):
        S = _mgs0(N, P_, st, R)
        f = st.get("mg_bytes_factor")
        if f and P_[0] * P_[1] * P_[2] >= 64:
            S = dict(S, bytes=S["bytes"] * f)
        return S
    geometry.mg_structure = _mgs_bytes
    # v11b.1: ours' multigrid bytes from the corrected model (PR #218); step() looks mg_structure up in this module at call time
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location("geometry_v11b1", os.path.join(os.environ.get("V11B1_MODEL", "bench/model"), "geometry.py"))
    GEO1 = _ilu.module_from_spec(_spec); _spec.loader.exec_module(GEO1)
    assert hasattr(GEO1, "MG_EXCHANGES_PER_LEVEL"), "V11B1_MODEL is not the corrected model (PR #218)"
    geometry.mg_structure = GEO1.mg_structure
REF = {"strong": {"mesh": [5120, 6144]}, "weak": {"block": [80, 96]}}   # prereg: strong 5120 x 50 x 6144; weak 40s x 50 x 48s on (s/2)^2
if V11B:   # (3): the same boxes in D1 cells: strong 128 x 128 boxes, weak 2 x 2 boxes per rank
    REF = {"strong": {"mesh": [7680, 6144]}, "weak": {"block": [120, 96]}}
FAIR = 0.954   # item1-ofhyg-retime-d1: paired x16 np 4 fair / stock pimpleFoam step
def of_cal(fac_k0=None, fair=False):
    c = copy.deepcopy(calf)
    for q in c["cs"]:
        if fair:   # the saving is all in compute: the calibration point's total becomes FAIR x
            q["c_cell"] = max(q["t_step"] * FAIR - q["t_mpi"], 0.0) / q["n0"]
    return c
def k0fac(form, p):   # a055-k0p-m2: stock Allreduce/step 417 (np 4) -> 878 (np 64)
    return 1.0 if form is None else (1 + 0.276 * math.log2(p / 4)) if form == "loglin" else (p / 4) ** 0.268
import math
def run11(kind, p, s_, calk, st=None, ofk0=None, fair=False, net=None):
    net = NET0 if net is None else net
    g0_, _ = m["variant"]()
    g = copy.deepcopy(g0_); S_ = g["alltoall"]["per_step"] / 4.0
    g["decomp"] = "y-pencil"; g.pop("alltoall"); g["box_cells"] = list(BOX)
    if V11B:   # (4): v9's non-multigrid halo plan, measured (host6 job 021: 7 exchanges per neighbour per step, v7's code had 10)
        g["halo"] = dict(SC["halo"])
    g["pressure"] = {"model": "mg", "solves_per_step": S_, "cost_factor": 1.0 * s_, "poisson_frac": 0.0,
                     "iters": MGM["cycles_per_solve"], "iters_per_decade": 0, "halo_planes": HB10,
                     "reductions_per_cycle": MGM["reductions_per_cycle"], "agglomeration": MGM["agglomeration"]}
    if HM10 != HB10:
        g["pressure"]["halo_msgs"] = HM10
    if st:
        g["pressure"]["structure"] = dict(copy.deepcopy(st), reference=copy.deepcopy(REF[kind]))
    sp = copy.deepcopy(spec); sp["network"] = net; sp["codes"]["ours"]["geometry"] = g
    sp["projection"]["ranks"] = [p]
    sp["projection"]["strong_cells"] = 1e9 if kind == "strong" else 4 * p * 40 * 50 * 30
    o = geometry.project(calk, sp, "ours", XO, net)[kind][0]
    cf = of_cal(fair=fair)
    if ofk0:
        for q in cf["cs"]:
            q["k0"] *= k0fac(ofk0, p)
    f = geometry.project(cf, sp, "openfoam", xf, net)[kind][0]
    return (f["T"] / dt["openfoam"]) / (o["T"] / DT_OURS), o, f
ROWS11 = [("v10 base (reproduced; structure absent)", None, None, False),
        ("**v11 node share (primary)**", dict(ST, share="node"), None, False),
        ("v11 raw bytes (sensitivity)", dict(ST, share="raw"), None, False),
        ("v11 node share, vs fair-timing pimpleFoam", dict(ST, share="node"), None, True),
        ("v11 node share, pimpleFoam k0(p) log-linear", dict(ST, share="node"), "loglin", False),
        ("v11 node share, pimpleFoam k0(p) power law", dict(ST, share="node"), "power", False),
        ("v11 node share, k0 as v10 (item 2 off)", {k: v for k, v in dict(ST, share="node").items() if k != "k0"}, None, False),
        ("v11 node share, no FP64 levels (A-054 off)", {k: v for k, v in dict(ST, share="node").items() if k != "fp64_shift_below"}, None, False)]
ROWSB = [("**v11b node share, vs fair-timing pimpleFoam (primary)**", dict(ST, share="node"), None, True),
         ("v11b raw bytes, vs fair-timing pimpleFoam (sensitivity)", dict(ST, share="raw"), None, True),
         ("v11b node share, vs stock tutorial timing", dict(ST, share="node"), None, False),
         ("v11b node share, fair, pimpleFoam k0(p) log-linear", dict(ST, share="node"), "loglin", True),
         ("v11b node share, fair, pimpleFoam k0(p) power law", dict(ST, share="node"), "power", True)]
# v11b.1: the x1.136 sensitivity row is dropped (its reason, the np 64 bytes residual, is fixed in the model)
ROWSB = [(n.replace("v11b ", "v11b.1 "), *r) for n, *r in ROWSB]
ROWS = ROWSB if V11B else ROWS11
PRIM = ROWS[0][0] if V11B else ROWS[1][0]
V111ROW = {ROWSB[0][0]: "v11 node share, vs fair-timing pimpleFoam", ROWSB[1][0]: None, ROWSB[2][0]: "**v11 node share (primary)**",
           ROWSB[3][0]: None, ROWSB[4][0]: None}   # the v11.1 row each v11b row is compared with (None: v11.1 had no such row)
L = [f"## Projection {'v11b.1' if V11B else 'v11 (v11.1 inputs)'}: pimpleFoam / ours cost per unit simulated time (PROJECTED, network ASSUMED; "
     f"{'vs fair-timing pimpleFoam unless the row says' if V11B else 'vs stock tutorial timing unless the row says'})", "",
     "| row | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P)]
out = {"_doc": __doc__, "mode": MODE, "P": P, "xo": XO, "dt_ours": DT_OURS, "box": BOX, "structure": ST, "reference": REF, "fair": FAIR,
       "span": SPAN, "blocks": PTS, "excluded_blocks": EXCLUDED, "rows": {}, "abs": {}, "struct": {}}
for kind in ("strong", "weak"):
    calk, _ = CALS["base"][kind]
    for name, st, ofk0, fair in ROWS:
        res = [run11(kind, p, s_, calk, st, ofk0, fair) for p, s_ in zip(P, SPAN[kind])]
        bold = name.startswith("**")
        L.append(f"| {name} | {kind} | " + " | ".join((f"**{x:.2f}{o['dominant'][0]}**" if bold else f"{x:.2f}{o['dominant'][0]}") for x, o, _ in res) + " |")
        out["rows"][f"{name}|{kind}"] = [x for x, _, _ in res]
        out["abs"][f"{name}|{kind}"] = [{"p": p, "grid": o["grid"], "ours_T_step": o["T"], "ours_parts": {k: o.get(k) for k in ("t_comp", "t_lat", "t_bw")},
                                         "of_T_step": f["T"], "of_parts": {k: f.get(k) for k in ("t_comp", "t_lat", "t_bw")}} for p, (_, o, f) in zip(P, res)]
        if st and name.startswith("**"):
            out["struct"][kind] = [dict(geometry.mg_structure(o["N"], o["grid"], dict(st, box_cells=BOX, reference=REF[kind]), NET0["ranks_per_node"]), p=p) for p, (_, o, _) in zip(P, res)]
    if not V11B:
        L.append(f"| v10 published (check) | {kind} | " + " | ".join(f"{x:.2f}" for x in v10["rows"][f"**v10 base** (main: A-039 s1, exact split)|{kind}"]) + " |")
d10 = 0.0 if V11B else max(abs(a / b - 1) for kd in ("strong", "weak") for a, b in zip(out["rows"][f"v10 base (reproduced; structure absent)|{kd}"],
                                                                       v10["rows"][f"**v10 base** (main: A-039 s1, exact split)|{kd}"]))
out["v10_reproduced_max_rel_diff"] = d10
assert d10 < 1e-9, d10
DB = ["", "## Decision B (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85; injection network (the bisection row is not an",
      "independent check: in v10 it equalled injection by construction, so it is not reported)", "",
      "| row | kind | R(1e5) | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |", "|---|---|---|---|---|---|---|---|"]
out["decisionB"] = {}
for name, *_ in ROWS[:3]:   # v11.1: v10 base, primary (stock), raw; v11b.1: primary, raw, stock (v11b's x1.136 row dropped)
    for kind in ("strong", "weak"):
        rr = out["rows"][f"{name}|{kind}"]; r5, r6 = rr[P.index(100000)], rr[-1]; q = r6 / r5
        c1, c2 = r6 >= 1, q >= 0.85
        out["decisionB"][f"{name}|{kind}"] = {"R1e5": r5, "R1e6": r6, "q": q, "c1": c1, "c2": c2}
        DB.append(f"| {name} | {kind} | {r5:.2f} | {r6:.2f} | {'PASS' if c1 else 'FAIL'} | {q:.2f} | {'PASS' if c2 else 'FAIL'} | {'PASS' if c1 and c2 else 'FAIL'} |")
L += DB
L += ["", "## The primary's multigrid structure at each point (busiest rank, per V-cycle)", "", "| kind | p | searched grid (continuous) | reference tiling | reference block | levels | agglomerations | messages | agg p2p rounds | coarsest all-gather rounds | bytes |",
      "|---|---|---|---|---|---|---|---|---|---|---|"]
for kind in ("strong", "weak"):
    for sx, a in zip(out["struct"][kind], out["abs"][f"{PRIM}|{kind}"]):
        L.append(f"| {kind} | {sx['p']:.0e} | {a['grid'][0]:.0f}x{a['grid'][1]:.0f}x{a['grid'][2]:.0f} | {sx['tiling'][0]}x{sx['tiling'][1]} | {sx['block'][0]}x{sx['block'][1]} | {sx['levels']} | {sx['aggs']} | {sx['msgs']:.0f} | {sx['agg_p2p']} | {sx['coarse_coll']} | {sx['bytes']/1e3:.1f} kB |")
L += [""] + ([] if V11B else [f"v10 reproduced by this script with pressure.structure absent: max relative difference {d10:.1e}."]) + [
      "(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 as v9/v10)"]
if not V11B:   # v11.1's own sections, unchanged (indented)
    # Sensitivity (pre-registered, reported, not gated): the weak reference q = the 3-smooth number (2^a 3^b) nearest sqrt(p) in
    # |log(q^2/p)| (ties to the smaller), each checked legal. Script-local wrapper of geometry.reference_tiling (mg_structure looks it up
    # in the module at call time); the model file is unchanged.
    _rt0 = geometry.reference_tiling
    def _rt_smooth(N, P_, st):
        ref = st.get("reference") or {}
        if "block" not in ref:
            return _rt0(N, P_, st)
        p_ = max(P_[0] * P_[2], 1.0)
        cands = sorted({2 ** a * 3 ** b for a in range(0, 12) for b in range(0, 8)}, key=lambda q: (round(abs(math.log(q * q / p_)), 12), q))
        q = cands[0]
        bx_, _, bz_ = st["box_cells"]
        c = geometry.mg_coarsest_cells(q * int(ref["block"][0]), q * int(ref["block"][1]), st["box_len"][0] / bx_, st["box_len"][1] / bz_)
        assert c <= geometry.MG_COARSEST_MAX, (p_, q, c)
        return q, q, int(ref["block"][0]), int(ref["block"][1])
    geometry.reference_tiling = _rt_smooth
    calw, _ = CALS["base"]["weak"]
    res_s = [run11("weak", p, s_, calw, dict(ST, share="node")) for p, s_ in zip(P, SPAN["weak"])]
    geometry.reference_tiling = _rt0
    prim = out["rows"]["**v11 node share (primary)**|weak"]
    out["sensitivity_3smooth_weak"] = {"R": [x for x, _, _ in res_s], "rel_to_primary": [x / y - 1 for (x, _, _), y in zip(res_s, prim)]}
    L += ["", "## Sensitivity (not gated): weak reference q 3-smooth nearest sqrt(p), node share", "",
          "| row | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P),
          "| v11.1 node share, weak q 3-smooth | weak | " + " | ".join(f"{x:.2f}{o['dominant'][0]}" for x, o, _ in res_s) + " |",
          "| relative to the primary | weak | " + " | ".join(f"{100 * d:+.2f}%" for d in out["sensitivity_3smooth_weak"]["rel_to_primary"]) + " |"]
    v11 = json.load(open("results/v11/out/proj.json"))
    L += ["", "## v11.1 against v11 (relative change of R; pre-registered: weak 3e4-3e5 0 to -3 %, other weak points and strong < 1 %)", "",
          "| row | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P)]
    out["vs_v11"] = {}
    for key, new in out["rows"].items():
        old = v11["rows"].get(key.replace("v11.1", "v11"))
        if old is None:
            continue
        d = [a / b - 1 for a, b in zip(new, old)]
        out["vs_v11"][key] = d
        L.append(f"| {key.split('|')[0]} | {key.split('|')[1]} | " + " | ".join(f"{100 * x:+.2f}%" for x in d) + " |")
    v111 = json.load(open("results/v111/out/proj.json"))   # the reproduction check (V11B_MODE=v111): every row bit for bit
    bad = [k for k in v111["rows"] if out["rows"].get(k) != v111["rows"][k]]
    assert not bad and set(out["rows"]) == set(v111["rows"]), ("v11.1 not reproduced", bad)
    L += ["", f"v11.1 reproduced bit for bit: {len(v111['rows'])} rows x {len(P)} points equal to results/v111/out/proj.json."]
else:   # v11b next to v11.1, labelled PROJECTED
    v111 = json.load(open("results/v111/out/proj.json"))
    L += ["", "## v11b against v11.1 (PROJECTED; R and relative change, v11b / v11.1 - 1)", "",
          "| v11b row | v11.1 row | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|---|" + "---|" * len(P)]
    out["vs_v111"] = {}
    for name, *_ in ROWS:
        old_name = V111ROW[name]
        for kind in ("strong", "weak"):
            new = out["rows"][f"{name}|{kind}"]
            if old_name is None:
                continue
            old = v111["rows"][f"{old_name}|{kind}"]
            d = [a / b - 1 for a, b in zip(new, old)]
            out["vs_v111"][f"{name}|{kind}"] = {"v111_row": old_name, "v111": old, "v11b": new, "rel": d}
            L.append(f"| {name} | {old_name} | {kind} | " + " | ".join(f"{a:.2f} vs {b:.2f} ({100 * x:+.1f}%)" for a, b, x in zip(new, old, d)) + " |")
    # v11b.1 next to v11b (the same rows, renamed), and the desk check's primary (a072-mg-bytes-residual-desk) reproduced
    v11b = json.load(open("results/v11b/out/proj.json"))
    L += ["", "## v11b.1 against v11b (PROJECTED; R and relative change, v11b.1 / v11b - 1)", "",
          "| row | kind | " + " | ".join(f"{p:.0e}" for p in P) + " |", "|---|---|" + "---|" * len(P)]
    out["vs_v11b"] = {}
    for name, *_ in ROWS:
        for kind in ("strong", "weak"):
            new = out["rows"][f"{name}|{kind}"]; old = v11b["rows"][f"{name.replace('v11b.1 ', 'v11b ')}|{kind}"]
            d = [a / b - 1 for a, b in zip(new, old)]
            out["vs_v11b"][f"{name}|{kind}"] = {"v11b": old, "v11b1": new, "rel": d}
            L.append(f"| {name} | {kind} | " + " | ".join(f"{a:.2f} vs {b:.2f} ({100 * x:+.1f}%)" for a, b, x in zip(new, old, d)) + " |")
    desk = json.load(open("results/v11b/zface-rec/out/proj.json"))["rows"]
    DK = "v11b node share, fair, MG bytes with z ghost columns + 1 exchange above an agglomeration (desk check)"
    for kind in ("strong", "weak"):
        a_, b_ = out["rows"][f"{PRIM}|{kind}"], desk[f"{DK}|{kind}"]
        assert max(abs(x / y - 1) for x, y in zip(a_, b_)) < 1e-9, ("desk check not reproduced", kind, a_, b_)
    L += ["", "The primary equals the desk check's corrected row (a072-mg-bytes-residual-desk) to 1e-9 at every point.", "",
          "## Ours' busiest-rank multigrid bytes per cycle vs the model (host6 job 021; results/v11b1/out/structure_constants.json)", "",
          "| np | measured (max) | v11b model (24.641, z faces nx) | ratio | v11b.1 model (23.074) | ratio |", "|---|---|---|---|---|---|"]
    SC0 = json.load(open("results/v11b/out/structure_constants.json"))
    for r0, r1 in zip(SC0["rows"], SC["rows"]):
        mb = r1["mg_bytes_per_cycle"]["max"]
        L.append(f"| {r1['np']} | {mb:.0f} | {r0['refit_bytes']:.0f} | {mb / r0['refit_bytes']:.3f} | {r1['refit_bytes']:.0f} | {mb / r1['refit_bytes']:.3f} |")
    out["bytes_check"] = [{"np": r1["np"], "measured": r1["mg_bytes_per_cycle"]["max"], "v11b_model": r0["refit_bytes"],
                           "v11b1_model": r1["refit_bytes"]} for r0, r1 in zip(SC0["rows"], SC["rows"])]
    L += ["", f"Blocks in the calibration: {', '.join(PTS)}; excluded by the spread rule: {', '.join(EXCLUDED) or 'none'}. "
          f"Structure constants: {SC['verdict']} ({SC['source']})."]
OUT.mkdir(parents=True, exist_ok=True)
print("\n".join(L)); (OUT / "proj.md").write_text("\n".join(L) + "\n"); json.dump(out, open(OUT / "proj.json", "w"), indent=1, default=str)
