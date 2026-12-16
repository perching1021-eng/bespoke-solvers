#!/usr/bin/env python3
"""v11b (A-072) input (4): the multigrid structure constants against host6 job 021's counts (results/v11bcnt-h6; pre-registration
results/v11b/prereg-v11b.md §1.4 + addendum 07:26 UTC; orch's review of #215, 07:52 UTC). Ours D1 x16 240x50x192 (Lx 16, Lz 8) on forced
q x q (np 4/16/64), main f2e2835a + the v9 keys + the three A-071 keys; per rank per step = (22-step run - 12-step run)/10; runs with
poisson.mg_max_cycles 2 (the setting) and 1 (the discriminator).
The step's non-multigrid plan is the code's (channel.cpp step(): 3 exchangeAll(U) + 1 exchangeAll(nu) + 3 x [exchange(U) +
exchange(phi)] = 10 calls, 10 edge + 12 face field-planes; geometry.halo with spec codes.ours.geometry.halo; the same plan
solver_comm_plan pins on the FFT build). Multigrid = busiest rank's Isend minus the plan, per cycle over 3 solves x 2 cycles (v11.1's
method, "Isend - 40"). The 1-cycle runs check the split: MG(2 cycles) - 2 MG(1 cycle) = 3 x the multigrid's inter-cycle exchange
(one per solve, only when a second cycle runs; the first cycle starts from a zero guess), which a linear 2 c1 - c2 split had put into
the step (the 7 exchanges of the first version of this script). Model: geometry.mg_structure on the same mesh and grid, raw bytes
(mpicount counts every byte), A-054's FP64 levels (THR as v11.1), 48 ranks per node as test 16. Rule: keep 5.89 / 4.0 / 25.5 if the
model's messages and bytes per cycle are within 5 % of the measured at every np; otherwise refit the same form by least squares
(messages: a nbr + b aggs + coarsest ghosts; bytes: c face cells + the coarsest's FP32 ghosts) and report both. Writes
results/v11b/out/structure_constants.json (read by v11bproj.py) and prints the table.
Run from the repo root: python3 results/v11b/v11b_counts.py [counts dir]"""
import json, sys
from pathlib import Path
sys.path.insert(0, "results/wt-model-bytes/bench/model")   # v11b.1: the PR's model (A-072 MG bytes)
import geometry  # noqa: E402

D = Path(sys.argv[1] if len(sys.argv) > 1 else "results/v11bcnt-h6")
OUT = Path("results/v11b1/out"); OUT.mkdir(parents=True, exist_ok=True)
THR = 2.0 ** -16 * 17811.263381092474   # as v11bproj.py / v11.1 (A-054)
ST0 = {"msgs_per_level_neighbour": 5.89, "msgs_per_agg": 4.0, "bytes_per_face_cell": 25.5}
N = (240, 50, 192); BOXC = [60, 50, 48]; BOXL = [4.0, 2.0]; R = 48
NP = {4: 2, 16: 4, 64: 8}
HALO = {"model": "planes", "edges": 10, "faces": 12, "exchanges": 10}   # spec codes.ours.geometry.halo (v11.1's)


def fn(d):
    return {k.replace("MPI_", ""): v for k, v in json.loads((d / "mpicount.json").read_text())["functions"].items()}


def per(c, np_, key, stat, what="calls"):
    a, b = fn(D / f"ours-c{c}-np{np_}-s12"), fn(D / f"ours-c{c}-np{np_}-s22")
    g = lambda f: f.get(key, {}).get(what, {}).get(stat, 0.0)
    return (g(b) - g(a)) / 10


def model(q, consts):
    st = dict(consts, box_cells=BOXC, box_len=BOXL, fp64_shift_below=THR, share="raw")
    return geometry.mg_structure(N, (q, 1, q), st, R)


rows, pts = [], []
for np_, q in NP.items():
    m = {s: {c: per(c, np_, "Isend", s) for c in (2, 1)} for s in ("max", "mean")}
    b = {s: {c: per(c, np_, "Isend", s, "bytes") for c in (2, 1)} for s in ("max", "mean")}
    S = model(q, ST0)
    nb_, sb_, nm_, sm_ = geometry.halo(N, (q, 1, q), HALO)   # the step's plan (the code's 10 exchanges)
    mg_s = {s: (m[s][2] - (nm_ + sm_)) / 6 for s in m}        # per cycle: 3 solves x 2 cycles
    mg_b = {s: (b[s][2] - (nb_ + sb_)) / 6 for s in b}
    # the discriminator: per solve, MG(2 cycles) - 2 MG(1 cycle) = the inter-cycle exchange (messages, bytes)
    ic_s = {s: ((m[s][2] - nm_ - sm_) - 2 * (m[s][1] - nm_ - sm_)) / 3 for s in m}
    ic_b = {s: ((b[s][2] - nb_ - sb_) - 2 * (b[s][1] - nb_ - sb_)) / 3 for s in b}
    non_s = {s: 2 * m[s][1] - m[s][2] for s in m}            # the linear split's "step" (superseded), for the record
    non_b = {s: 2 * b[s][1] - b[s][2] for s in b}
    # the form's pieces: messages = a nbr + b aggs + cmsgs; bytes = c byts + 4 cbyts
    u_n = model(q, {"msgs_per_level_neighbour": 1.0, "msgs_per_agg": 0.0, "bytes_per_face_cell": 1.0})
    u_a = model(q, {"msgs_per_level_neighbour": 0.0, "msgs_per_agg": 1.0, "bytes_per_face_cell": 0.0})
    cm, cb = u_n["coarsest_ghost_msgs"], u_n["coarsest_ghost_bytes"]
    pts.append({"np": np_, "q": q, "nbr": u_n["msgs"] - cm, "aggs": u_a["msgs"] - cm, "cmsgs": cm, "byts": u_n["bytes"] - cb, "cbytes": cb,
                "meas_msgs": mg_s["max"], "meas_bytes": mg_b["max"]})
    coll = {k: per(2, np_, k, "max") for k in ("Allreduce", "Gather", "Scatter")}
    rows.append({"np": np_, "grid": f"{q}x1x{q}", "levels": S["levels"], "aggs": S["aggs"],
                 "mg_sends_per_cycle": mg_s, "mg_bytes_per_cycle": mg_b, "model_msgs": S["msgs"], "model_bytes": S["bytes"],
                 "msgs_ratio": S["msgs"] / mg_s["max"], "bytes_ratio": S["bytes"] / mg_b["max"],
                 "intercycle_sends_per_solve": ic_s, "intercycle_bytes_per_solve": ic_b,
                 "linear_split_step_sends": non_s, "linear_split_step_bytes": non_b, "halo_model_sends": nm_ + sm_, "halo_model_bytes": nb_ + sb_,
                 "collectives_max_c2": coll, "isend_c2": {s: m[s][2] for s in m}, "isend_c1": {s: m[s][1] for s in m}})
keep = all(abs(r["msgs_ratio"] - 1) <= 0.05 and abs(r["bytes_ratio"] - 1) <= 0.05 for r in rows)
consts = dict(ST0)
if not keep:   # least squares, same form (2 unknowns on 3 points for the messages, 1 for the bytes)
    A = [[p["nbr"], p["aggs"]] for p in pts]; y = [p["meas_msgs"] - p["cmsgs"] for p in pts]
    s11 = sum(a[0] * a[0] for a in A); s12 = sum(a[0] * a[1] for a in A); s22 = sum(a[1] * a[1] for a in A)
    t1 = sum(a[0] * v for a, v in zip(A, y)); t2 = sum(a[1] * v for a, v in zip(A, y))
    det = s11 * s22 - s12 * s12
    if abs(det) > 1e-9:
        consts["msgs_per_level_neighbour"] = (t1 * s22 - t2 * s12) / det; consts["msgs_per_agg"] = (s11 * t2 - s12 * t1) / det
    else:   # aggs collinear with nbr on these points: refit the neighbour term alone, the agglomeration term kept
        consts["msgs_per_level_neighbour"] = sum(a[0] * (v - 4.0 * a[1]) for a, v in zip(A, y)) / s11
    consts["bytes_per_face_cell"] = sum(p["byts"] * (p["meas_bytes"] - p["cbytes"]) for p in pts) / sum(p["byts"] ** 2 for p in pts)
    for r, q in zip(rows, NP.values()):
        S2 = model(q, consts); r["refit_msgs"] = S2["msgs"]; r["refit_bytes"] = S2["bytes"]
verdict = "kept (within 5 % at every np)" if keep else "refitted (outside 5 % at some np)"
# the values the spec carries (D3 PR) and v11bproj.py uses: messages to 4 decimals, bytes and halo planes to 3
fit = dict(consts)
consts = {"msgs_per_level_neighbour": round(fit["msgs_per_level_neighbour"], 4), "msgs_per_agg": round(fit["msgs_per_agg"], 4),
          "bytes_per_face_cell": round(fit["bytes_per_face_cell"], 3)} if not keep else dict(ST0)
res = {"_doc": __doc__, "verdict": verdict, "constants": consts, "constants_fit": fit, "v111_constants": ST0, "source": f"host6 job 021 counts, {D}",
       "halo": HALO, "rows": rows}
(OUT / "structure_constants.json").write_text(json.dumps(res, indent=1))
print(f"structure constants: {verdict}: {consts}")
for r in rows:
    print(f"  np {r['np']}: inter-cycle exchange per solve (busiest; mean): {r['intercycle_sends_per_solve']['max']:.2f} msgs, "
          f"{r['intercycle_bytes_per_solve']['max']:.0f} B; {r['intercycle_sends_per_solve']['mean']:.2f} msgs, "
          f"{r['intercycle_bytes_per_solve']['mean']:.0f} B | linear split's step: {r['linear_split_step_sends']['max']:.0f} msgs (plan "
          f"{r['halo_model_sends']:.0f})" + (f" | refit MG msgs {r['refit_msgs']:.1f} bytes {r['refit_bytes']:.0f}" if "refit_msgs" in r else ""))
print("| np | grid | levels | aggs | MG sends/cycle busiest (mean) | model msgs | ratio | MG bytes/cycle busiest (mean) | model bytes | ratio "
      "| step plan sends | Allreduce / Gather / Scatter per step (max) |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    c = r["collectives_max_c2"]
    print(f"| {r['np']} | {r['grid']} | {r['levels']} | {r['aggs']} | {r['mg_sends_per_cycle']['max']:.1f} ({r['mg_sends_per_cycle']['mean']:.1f}) "
          f"| {r['model_msgs']:.1f} | {r['msgs_ratio']:.3f} | {r['mg_bytes_per_cycle']['max']:.0f} ({r['mg_bytes_per_cycle']['mean']:.0f}) "
          f"| {r['model_bytes']:.0f} | {r['bytes_ratio']:.3f} | {r['halo_model_sends']:.0f} | {c['Allreduce']:.2f} / {c['Gather']:.2f} / {c['Scatter']:.2f} |")
