#!/usr/bin/env python3
"""Project per-step time to large core counts from laptop measurements (T-019).

Inputs are run records from bench/run_scaling.py made with --mpicount, so the per-step MPI traffic
(messages, collectives, all-to-alls, bytes) is MEASURED. The things we cannot measure on a laptop
(network latency/bandwidth at scale, ranks per node) come from bench/eval/spec.json and are labelled
ASSUMED. Model (docs/performance-methodology.md section 5), per rank, n = cells per rank:

  t_comp = c_cell(n) * n                              c_cell measured; picked from the record whose
                                                       cells/rank is closest to n (cache vs DRAM regime)
  t_halo = m0 * a_p2p + b0 * (n/n0)^e * beta_rank     m0, b0 measured msgs/bytes per step; e = halo exponent
  t_coll = k0 * a_coll * ceil(log2 p)                 k0 measured latency-bound collectives per step
  t_a2a  = c0 * (P(p) * a_p2p + d0 * (n/n0) * beta_rank)   P = sqrt(p) (pencils), p-1 (global), 0 (none)
  T      = t_comp + x_lat * (latency parts) + bandwidth parts

x_lat is the "latency exposure" measured with injected latency (1 = fully exposed, the default).
beta_rank = ranks_per_node / node_bandwidth. Everything is deliberately simple and explicit:
the point is to compare designs under the same assumptions, not to predict seconds exactly.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


# ------------------------------------------------------------------ calibration
def calib_from_record(rec: dict, point_np=None) -> dict:
    """Per-step quantities at one measured point (largest np by default) of a run record."""
    pts = [p for p in rec["points"] if p.get("threads", 1) == 1] or rec["points"]
    pt = max(pts, key=lambda p: p["np"]) if point_np is None else next(p for p in pts if p["np"] == point_np)
    mr = pt.get("median_run") or {}
    mpi = mr.get("mpi") or {}
    ps = mpi.get("per_step")
    if not ps:
        raise ValueError(f"record {rec.get('slug')} np={pt['np']}: no per-step MPI profile (re-run with --mpicount)")
    cells = mr.get("cells") or rec.get("cells")
    if not cells:
        raise ValueError(f"record {rec.get('slug')}: problem size unknown (solver 'cells' result or --cells)")
    t_step = pt.get("median_time_per_step_s") or mr.get("time_per_step_s")
    p = pt["np"]
    g = lambda cat, k: ps.get(cat, {}).get(k, 0.0)
    t_mpi = ps.get("mpi_time_s", 0.0) - ps.get("injected_s", 0.0)
    return {"slug": rec.get("slug"), "machine": rec.get("machine"), "np": p, "cells": cells,
            "n0": cells / p, "t_step": t_step, "t_mpi": t_mpi,
            "c_cell": max(t_step - t_mpi, 0.0) / (cells / p),
            "m0": g("p2p_send", "calls"), "b0": g("p2p_send", "bytes"),
            "k0": g("collective", "calls"), "c0": g("alltoall", "calls"), "d0": g("alltoall", "bytes"),
            "dt": mr.get("dt")}


def pick(calibs, n):
    return min(calibs, key=lambda c: abs(math.log(c["n0"] / n)))


# ------------------------------------------------------------------ model
def partners(law: str, p: float) -> float:
    return {"sqrt": math.sqrt(p), "linear": p - 1, "none": 0.0}[law]


def step_time(calibs, p, n, net, code, x_lat=1.0):
    c = pick(calibs, n)
    beta = net["ranks_per_node"] / net["node_bandwidth_Bps"]
    e = code.get("halo_exponent", 2 / 3)
    lg = math.ceil(math.log2(p)) if p > 1 else 0
    t_comp = c["c_cell"] * n
    lat = (c["m0"] * net["alpha_p2p_s"] + c["k0"] * net["alpha_coll_s"] * lg
           + c["c0"] * partners(code.get("alltoall_partners", "none"), p) * net["alpha_p2p_s"])
    bw = c["b0"] * (n / c["n0"]) ** e * beta + c["d0"] * (n / c["n0"]) * beta
    return {"p": p, "n_per_rank": n, "t_comp": t_comp, "t_lat": x_lat * lat, "t_bw": bw,
            "T": t_comp + x_lat * lat + bw, "calib": c["slug"], "c_cell_n0": c["n0"]}


def project(calibs, spec, code_name, x_lat=1.0):
    net, proj = spec["network"], spec["projection"]
    code = spec["codes"].get(code_name, {})
    out = {"strong": [], "weak": []}
    N = proj["strong_cells"]
    for p in proj["ranks"]:
        out["strong"].append(step_time(calibs, p, N / p, net, code, x_lat))
    n_weak = proj.get("weak_cells_per_rank") or max(c["n0"] for c in calibs)
    for p in proj["ranks"]:
        out["weak"].append(step_time(calibs, p, n_weak, net, code, x_lat))
    for kind in out:
        base = out[kind][0]
        for r in out[kind]:
            if kind == "strong":
                r["efficiency"] = base["T"] * base["p"] / (r["T"] * r["p"])
            else:
                r["efficiency"] = base["T"] / r["T"]
            parts = {"compute": r["t_comp"], "latency": r["t_lat"], "bandwidth": r["t_bw"]}
            r["dominant"] = max(parts, key=parts.get)
    return out


def latency_exposure(rec_base: dict, rec_inj: dict, point_np=None) -> dict:
    """Measured extra step time per unit of injected delay. 1 = every injected delay is on the
    critical path; <1 = overlap hides some; >1 = delays amplify (waiting chains, imbalance)."""
    b = calib_from_record(rec_base, point_np)
    i = calib_from_record(rec_inj, point_np)
    pt = max(rec_inj["points"], key=lambda p: p["np"]) if point_np is None else \
        next(p for p in rec_inj["points"] if p["np"] == point_np)
    injected = pt["median_run"]["mpi"]["per_step"].get("injected_s", 0.0)
    extra = i["t_step"] - b["t_step"]
    return {"np": b["np"], "injected_per_step_s": injected, "extra_per_step_s": extra,
            "exposure": extra / injected if injected > 0 else None}


def fmt_table(proj):
    lines = []
    for kind in ("strong", "weak"):
        lines.append(f"  {kind:<6} {'p':>8} {'cells/rank':>11} {'T_step[s]':>11} {'compute':>9} {'latency':>9} "
                     f"{'bandw.':>9} {'eff':>6}  dominant")
        for r in proj[kind]:
            lines.append(f"  {'':<6} {r['p']:>8.0f} {r['n_per_rank']:>11.3g} {r['T']:>11.4g} {r['t_comp']:>9.3g} "
                         f"{r['t_lat']:>9.3g} {r['t_bw']:>9.3g} {r['efficiency']:>6.2f}  {r['dominant']}")
    return "\n".join(lines)


# ------------------------------------------------------------------ self test
def synthetic_record(slug, p, cells, t_step, m0, b0, k0, c0=0, d0=0, steps=100, inj=0.0):
    per_step = {"p2p_send": {"calls": m0, "bytes": b0, "time_s": 0}, "collective": {"calls": k0, "bytes": 8 * k0, "time_s": 0},
                "alltoall": {"calls": c0, "bytes": d0, "time_s": 0}, "mpi_time_s": 0.1 * t_step + inj, "injected_s": inj}
    return {"slug": slug, "machine": "synthetic", "cells": cells,
            "points": [{"np": p, "threads": 1, "median_time_per_step_s": t_step,
                        "median_run": {"cells": cells, "steps": steps, "dt": 0.01, "mpi": {"per_step": per_step}}}]}


def self_test():
    spec = json.loads((ROOT / "bench" / "eval" / "spec.json").read_text())
    # code A: many collectives per step (Krylov-like); code B: few collectives, pencil transposes
    A = [calib_from_record(synthetic_record("A", 8, 6e4, 1e-2, m0=40, b0=4e5, k0=200))]
    B = [calib_from_record(synthetic_record("B", 8, 6e4, 2e-3, m0=4, b0=4e5, k0=3, c0=4, d0=4e5))]
    # the test is about the mechanics (collectives vs halo), so it fixes its own code laws instead of reading the
    # spec's: there, ours has sqrt(p) all-to-all partners, a different question
    spec = {**spec, "codes": {"A": {"halo_exponent": 0.667, "alltoall_partners": "none"},
                              "B": {"halo_exponent": 0.5, "alltoall_partners": "none"}}}
    pa, pb = project(A, spec, "A"), project(B, spec, "B")
    # collective-heavy code must lose weak-scaling efficiency faster than the low-collective one
    assert pa["weak"][-1]["efficiency"] < pb["weak"][-1]["efficiency"]
    assert pa["weak"][-1]["t_lat"] > pa["weak"][0]["t_lat"]
    # ... and strong scaling to 1e5 ranks: the collective-heavy code keeps less efficiency
    assert pa["strong"][-1]["efficiency"] < pb["strong"][-1]["efficiency"]
    # latency exposure: injected 1 ms/step that adds 0.5 ms -> 0.5
    base = synthetic_record("x", 4, 6e4, 1e-2, 1, 1, 1)
    inj = synthetic_record("x", 4, 6e4, 1.05e-2, 1, 1, 1, inj=1e-3)
    inj["points"][0]["median_time_per_step_s"] = 1e-2 + 5e-4
    le = latency_exposure(base, inj)
    assert abs(le["exposure"] - 0.5) < 1e-9, le
    # all-to-all latency grows with the partner law: sqrt(p) partners cost more at 1e5 ranks than none
    spec["codes"]["Bs"] = {"halo_exponent": 0.5, "alltoall_partners": "sqrt"}
    assert project(B, spec, "Bs")["weak"][-1]["t_lat"] > pb["weak"][-1]["t_lat"]
    print(fmt_table(pa))
    print("project.py self-test: passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", default=str(ROOT / "bench" / "eval" / "spec.json"))
    ap.add_argument("--code", help="code name in spec['codes'] (openfoam | ours)")
    ap.add_argument("--record", action="append", default=[], help="record.json made with --mpicount (one per size)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    if not a.record or not a.code:
        ap.error("--code and at least one --record required")
    spec = json.loads(Path(a.spec).read_text())
    calibs = [calib_from_record(json.loads(Path(r).read_text())) for r in a.record]
    print(f"ASSUMED network: {spec['network']}")
    print(fmt_table(project(calibs, spec, a.code)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
