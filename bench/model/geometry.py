#!/usr/bin/env python3
"""Geometry-aware projection to 1e3-1e5 ranks (T-019; docs/reports/scaling-model.md). PROJECTED, network ASSUMED.

project.py scales halo bytes as n^e and all-to-all partners as sqrt(p). At 1e3-1e5 ranks that misses three effects:
  1. Pencils that span the whole x length get thin when the domain grows while N_y stays fixed, so halo bytes per cell grow.
  2. The off-rank share of a transpose is (P-1)/P, not the 1/2 of the laptop's 2 x 2 grid.
  3. A rank that is its own periodic neighbour sends through MPI: mpicount counts those bytes, the network never sees them.
This module models the subdomain geometry instead, calibrated on mpicount records. It also projects strong scaling for the
same PHYSICAL problem: each code gets the cells that its own validated mesh needs.

Problem family (ADR-0007 C.7):
  - the stock box is replicated kx x kz times in x and z (kx = kz), with the box mesh per code in spec
    codes.<code>.geometry.box_cells;
  - strong: spec projection.strong_cells counts cells of the baseline mesh (codes.openfoam);
  - weak: spec projection.weak_boxes_per_rank stock boxes per rank, the same for every code (the calibration must cover the
    resulting cells per rank); if absent, the boxes per rank of the largest calibration record (x16 on 4 ranks = 4 boxes per rank),
    which must then be a whole kx x kz tiling of the box with kx = kz (otherwise ValueError: O-017 v9 found that a larger sized
    block made the inferred weak problem 4.8 boxes per rank for one code against 4 for the other).

Per rank and step, with n = N / p:
  T = c_cell(n) n
      + x_lat * (msgs a_p2p + k0 a_coll ceil(log2 p) + sum over all-to-alls (P-1) a_p2p)
      + beta_rank * (halo bytes + sum over all-to-alls 8 n f (P-1)/P)
  - c_cell: from the calibration record whose cells per rank is closest to n (project.pick);
  - k0, msgs: per step, measured;
  - f: all-to-all bytes factor, calibrated;
  - beta_rank = ranks_per_node / node_bandwidth.

spec codes.<code>.geometry:
  box_cells  [nx, ny, nz] of one stock box
  decomp     "x-pencil": 1 x py x pz, with py <= Ny and pz <= min(Nx, Nz) (FFT pencils)
             "blocks": px x py x pz, compact (any grid)
  halo       {"model": "planes", "edges": E, "faces": F, "exchanges": X}
                 the code's exact exchange plan per step: E field-planes that include edges (direction by direction),
                 F face-only field-planes, X exchange calls (one message per neighbour each)
             {"model": "per_face"}
                 bytes per face cell per step and messages per neighbour, least-squares fitted on the records
  alltoall   {"per_step": 12, "comms": ["z", "y"]}: calls split evenly over the pencil sub-communicators; omit if none
             optional "calls_per_step": {"x": 12, "z": 6}: explicit calls per sub-communicator (overrides the even split)
  O-017 options (all optional; absent = the as-built model, unchanged):
  decomp     "y-pencil": px x 1 x pz (wall-normal lines local), px <= Nx, pz <= Nz; sub-communicators x (size px), z (size pz).
             With all-to-alls, the transpose plan also needs px <= min(Ny, Nz) and pz <= Nx (the same N_y-tied cap as x-pencils)
  node_local "x" | "y" | "z": that sub-communicator is placed inside a node when its size <= ranks_per_node; its all-to-all bytes are
             charged at network.intra_node_Bps shared by the node's ranks, its latency at network.alpha_intra_s (both ASSUMED)
  pressure   {"model": "mg", "solves_per_step": S, "cost_factor": F, "poisson_frac": phi, "iters": I, "iters_per_decade": d,
              "halo_planes": H}: halo-only multigrid pressure solve instead of FFT transposes (use with no alltoall). Compute
             c_cell n (1 + phi (F - 1)); per solve I_eff = I + d max(0, log10(p / 1e3)) V-cycles, each H one-scalar plane exchanges
             on every level (bytes x 4/3 over levels), levels = ceil(log2(n)/3) local + ceil(log2(p)/3) global, R reductions per cycle
             at ceil(log2 p) alpha_coll each (optional "reductions_per_cycle": R, default 2).
             Optional "halo_msgs": Hm (A-041, O-017 v10): the exchanges' MESSAGES per cycle and level, when they differ from the
             planes they carry (a 2-deep exchange is one message of two planes); latency counts Hm, bytes count H. Absent: Hm = H.
             Optional "agglomeration": {"group": g, "coarse_ranks": c} (A-015, as built): the hierarchy is the 1-rank one, and
             where a rank's block no longer divides, groups of g ranks merge onto a leader. Per cycle: A = ceil(log(p / c) / log g)
             agglomerations (0 if p <= c), each a gather and a scatter of ceil(log2 g) alpha_p2p; plus the coarsest grid's
             all-gather over min(p, c) ranks, ceil(log2 min(p, c)) alpha_coll. Absent: neither term (the earlier model)
  network.bisection {"m0_nodes": m0, "exp": e}: an all-to-all over a communicator spanning m = min(P, p / ranks_per_node) nodes gets
             its bytes charged x max(1, (m / m0)^e) (bisection-limited; ASSUMED). Halos and node-local comms are not affected.
Calibration records come from the manifest 'comm' entry as {size: path | {"long": path, "short": path}}. A long/short pair
cancels start-up: (long - short) / (steps_long - steps_short). Each record was made on the default grid for its np: our
solver uses MPI_Dims_create with x = 1, and run_baseline.sh uses simple 1 x py x pz. Both give 1 x (np/pz) x pz, where pz is
the largest divisor of np that is at most sqrt(np).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import project as law  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


# ------------------------------------------------------------------ geometry
def default_dims(np_: int):
    pz = max(d for d in range(1, math.isqrt(np_) + 1) if np_ % d == 0)
    return (1, np_ // pz, pz)


def faces(N, P):
    """Per rank: face cells by direction (one cell deep), with periodic x and z and walls in y.
    Values are averages over the y positions; selfdir marks the directions in which a rank is its own neighbour."""
    (Nx, Ny, Nz), (px, py, pz) = N, P
    sx, sy, sz = Nx / px, Ny / py, Nz / pz
    nbr = {"x": 2.0, "y": 2.0 * (py - 1) / py, "z": 2.0}
    face = {"x": nbr["x"] * sy * sz, "y": nbr["y"] * sx * sz, "z": nbr["z"] * sx * sy}
    edges = {"x": nbr["x"] * sy * sz, "y": nbr["y"] * (sx + 2) * sz, "z": nbr["z"] * (sx + 2) * (sy + 2)}
    selfdir = {"x": px == 1, "y": False, "z": pz == 1}
    return face, edges, nbr, selfdir


def halo(N, P, h, cal=None):
    """(network bytes, self bytes, network messages, self messages) per rank and step."""
    face, edges, nbr, selfdir = faces(N, P)
    net_b = self_b = net_m = self_m = 0.0
    for d in "xyz":
        if h["model"] == "planes":
            b = 8.0 * (h["edges"] * edges[d] + h["faces"] * face[d])
            m = h["exchanges"] * nbr[d]
        else:
            b = cal["bytes_per_face_cell"] * face[d]
            m = cal["msgs_per_neighbour"] * nbr[d]
        if selfdir[d]:
            self_b += b
            self_m += m
        else:
            net_b += b
            net_m += m
    if h["model"] == "per_face":   # OpenFOAM's cyclic patches on one rank are not MPI messages: nothing to self
        self_b = self_m = 0.0
    return net_b, self_b, net_m, self_m


def a2a_partners(geom, P):
    """Sub-communicator sizes of the all-to-alls for process grid P = (px, py, pz)."""
    px, py, pz = P
    return [{"x": px, "z": pz * px if geom["decomp"] == "x-pencil" else pz, "y": py}[c] for c in geom["alltoall"]["comms"]]


def a2a_calls(geom):
    """All-to-all calls per step and sub-communicator: explicit calls_per_step, or per_step split evenly over comms."""
    a = geom["alltoall"]
    if "calls_per_step" in a:
        return {c: float(a["calls_per_step"][c]) for c in a["comms"]}
    return {c: a["per_step"] / len(a["comms"]) for c in a["comms"]}


# ------------------------------------------------------------------ calibration
def _run(rec):
    return rec["points"][0]["median_run"] if len(rec["points"]) == 1 else \
        max(rec["points"], key=lambda p: p["np"])["median_run"]


def per_step(long, short=None):
    """Per-step MPI quantities per rank of one record (or of a long/short pair, start-up cancelled)."""
    pt = max(long["points"], key=lambda p: p["np"])
    L = pt["median_run"]
    t_step = pt.get("median_time_per_step_s") or L["time_per_step_s"]
    mpi = L.get("mpi") or {}
    if not mpi:
        raise ValueError(f"record {long.get('slug')}: no mpicount profile")
    if short is None:
        ps = mpi["per_step"]
        g = lambda cat, k: ps.get(cat, {}).get(k, 0.0)
        t_mpi = ps.get("mpi_time_s", 0.0) - ps.get("injected_s", 0.0)
    else:
        S = max(short["points"], key=lambda p: p["np"])["median_run"]
        dn = L["steps"] - S["steps"]
        if dn <= 0:
            raise ValueError("long/short pair: the long run must have more steps")
        bl, bs = L["mpi"]["by_category"], S["mpi"]["by_category"]
        g = lambda cat, k: (bl.get(cat, {}).get(k, 0.0) - bs.get(cat, {}).get(k, 0.0)) / dn
        t_mpi = (L["mpi"]["totals_per_rank"]["mpi_time_s"]["mean"] - S["mpi"]["totals_per_rank"]["mpi_time_s"]["mean"]) / dn
    return {"np": pt["np"], "t_step": t_step, "t_mpi": t_mpi, "dt": L.get("dt"), "cells": L.get("cells") or long.get("cells"),
            "m0": g("p2p_send", "calls"), "b0": g("p2p_send", "bytes"), "k0": g("collective", "calls"),
            "c0": g("alltoall", "calls"), "d0": g("alltoall", "bytes")}


def calibrate(geom, entries, sizes, load):
    """entries: {size: path | {"long": p, "short": p}}; sizes: spec performance.sizes; load: path -> record dict."""
    cs = []
    for size, e in entries.items():
        long, short = (load(e["long"]), load(e["short"])) if (isinstance(e, dict) and "long" in e) else (load(e), None)
        q = per_step(long, short)
        ax, az = sizes[size]
        bx, by, bz = geom["box_cells"]
        N = (bx * ax, by, bz * az)
        cells = N[0] * N[1] * N[2]
        if q["cells"] and abs(q["cells"] / cells - 1) > 1e-6:
            raise ValueError(f"size {size}: record has {q['cells']} cells, box_cells x {ax} x {az} gives {cells}")
        q.update(size=size, slug=long.get("slug"), N=N, P=default_dims(q["np"]), cells=cells, n0=cells / q["np"])
        q["c_cell"] = max(q["t_step"] - q["t_mpi"], 0.0) / q["n0"]
        cs.append(q)
    if not cs:
        raise ValueError("no calibration records")
    cal = {"cs": cs}
    h = geom["halo"]
    if h["model"] == "per_face":
        F = [sum(faces(c["N"], c["P"])[0][d] for d in "xyz" if not faces(c["N"], c["P"])[3][d]) for c in cs]
        Nb = [sum(faces(c["N"], c["P"])[2][d] for d in "xyz" if not faces(c["N"], c["P"])[3][d]) for c in cs]
        cal["bytes_per_face_cell"] = sum(c["b0"] * f for c, f in zip(cs, F)) / sum(f * f for f in F)
        cal["msgs_per_neighbour"] = sum(c["m0"] for c in cs) / sum(Nb)
    if geom.get("alltoall"):
        num = den = 0.0
        for c in cs:
            parts = a2a_partners(geom, c["P"])
            calls = c["c0"] / len(parts)
            num += c["d0"]
            den += sum(calls * 8.0 * c["n0"] * (P - 1) / P for P in parts)
        cal["a2a_f"] = num / den if den > 0 else 0.0
    # check: model vs measured MPI bytes and messages at every calibration size (mpicount counts self messages)
    cal["check"] = []
    for c in cs:
        nb, sb, nm, sm = halo(c["N"], c["P"], h, cal)
        cal["check"].append({"size": c["size"], "bytes_measured": c["b0"], "bytes_model": nb + sb,
                             "msgs_measured": c["m0"], "msgs_model": nm + sm})
    return cal


# ------------------------------------------------------------------ projection
PY_CANDS = list(range(1, 11)) + [12, 14, 16, 20, 25, 30, 35, 40, 45, 50, 60, 80, 100, 128, 160, 200, 256, 320, 400, 512]


def step(cal, geom, p, k, net, x_lat, P):
    bx, by, bz = geom["box_cells"]
    N = (bx * math.sqrt(k), by, bz * math.sqrt(k))
    n = N[0] * N[1] * N[2] / p
    c = law.pick(cal["cs"], n)
    R = net["ranks_per_node"]
    beta = R / net["node_bandwidth_Bps"]
    hb, _, hm, _ = halo(N, P, geom["halo"], cal)
    lat = hm * net["alpha_p2p_s"] + c["k0"] * net["alpha_coll_s"] * math.ceil(math.log2(p))
    bw_b = hb
    t_intra = 0.0
    bw_net_eff = 0.0
    if geom.get("alltoall"):
        parts = a2a_partners(geom, P)
        calls = a2a_calls(geom)
        for comm, Pa in zip(geom["alltoall"]["comms"], parts):
            if Pa <= 1:
                continue
            b = calls[comm] * 8.0 * n * cal["a2a_f"] * (Pa - 1) / Pa
            if geom.get("node_local") == comm and Pa <= R:
                t_intra += calls[comm] * (Pa - 1) * net["alpha_intra_s"] + b * R / net["intra_node_Bps"]
            else:
                lat += calls[comm] * (Pa - 1) * net["alpha_p2p_s"]
                bis = net.get("bisection")
                fac = max(1.0, (min(Pa, p / R) / bis["m0_nodes"]) ** bis["exp"]) if bis else 1.0
                bw_net_eff += b * (fac - 1.0)
            bw_b += b if not (geom.get("node_local") == comm and Pa <= R) else 0.0
    comp = c["c_cell"] * n
    pr = geom.get("pressure")
    if pr and pr["model"] == "mg":
        comp *= 1.0 + pr["poisson_frac"] * (pr["cost_factor"] - 1.0)
        face, _, nbr, selfdir = faces(N, P)
        fb = sum(face[d] for d in "xyz" if not selfdir[d])
        nn = sum(nbr[d] for d in "xyz" if not selfdir[d])
        cyc = pr["solves_per_step"] * (pr["iters"] + pr.get("iters_per_decade", 0.0) * max(0.0, math.log10(p / 1e3)))
        levels = math.ceil(math.log2(max(n, 2.0)) / 3) + math.ceil(math.log2(p) / 3)
        red = pr.get("reductions_per_cycle", 2)
        hm_mg = pr.get("halo_msgs", pr["halo_planes"])   # messages; the bytes below count planes (A-041)
        lat += cyc * (hm_mg * nn * levels * net["alpha_p2p_s"] + red * net["alpha_coll_s"] * math.ceil(math.log2(p)))
        ag = pr.get("agglomeration")
        if ag:   # A-015: gather + scatter per agglomeration, then the coarsest all-gather over the ranks still holding it
            grp, nco = ag["group"], ag["coarse_ranks"]
            nag = math.ceil(math.log(p / nco) / math.log(grp)) if p > nco else 0
            lat += cyc * (2 * nag * math.ceil(math.log2(grp)) * net["alpha_p2p_s"]
                          + net["alpha_coll_s"] * math.ceil(math.log2(max(min(p, nco), 2))))
        bw_b += cyc * pr["halo_planes"] * 8.0 * fb * 4.0 / 3.0
    T = comp + x_lat * lat + (bw_b + bw_net_eff) * beta + t_intra
    return {"p": p, "n_per_rank": n, "N": N, "grid": P, "T": T, "t_comp": comp, "t_lat": x_lat * lat,
            "t_bw": (bw_b + bw_net_eff) * beta + t_intra, "t_intra": t_intra,
            "bytes": bw_b, "halo_bytes": hb, "halo_over_n": sum(v for d, v in faces(N, P)[0].items() if not faces(N, P)[3][d]) / n,
            "calib": c["slug"]}


def best_grid(cal, geom, p, k, net, x_lat):
    bx, by, bz = geom["box_cells"]
    Nx, Ny, Nz = bx * math.sqrt(k), by, bz * math.sqrt(k)
    out = []
    if geom["decomp"] == "y-pencil":
        R = net["ranks_per_node"]
        pxs = sorted({c for c in PY_CANDS + [R // 2, R, 2 * R, 4 * R] + [round(Nx ** (i / 40)) for i in range(41)] if 1 <= c <= Nx})
        for px in pxs:
            pz = p / px
            if not 1 <= pz <= Nz:
                continue
            # the transpose plan (y -> x-pencils splits y by px, x -> z-pencils splits x by pz, z -> y-pencils splits z by px) needs
            # px <= min(Ny, Nz) and pz <= Nx; a halo-only pressure solve (no alltoall) has only the home-grid limits
            if geom.get("alltoall") and (px > min(Ny, Nz) or pz > Nx):
                continue
            out.append(step(cal, geom, p, k, net, x_lat, (px, 1, pz)))
        if not out:
            raise ValueError(f"no valid process grid for p={p} on {Nx:.0f} x {Ny} x {Nz:.0f}")
        return min(out, key=lambda r: r["T"])
    pxs = [1] if geom["decomp"] == "x-pencil" else sorted({max(1, round(Nx ** (i / 40))) for i in range(41)})
    for px in pxs:
        for py in PY_CANDS:
            pz = p / (px * py)
            if py > Ny or pz < 1 or pz > Nz:
                continue
            if geom["decomp"] == "x-pencil" and pz > min(Nx, Nz):
                continue
            out.append(step(cal, geom, p, k, net, x_lat, (px, py, pz)))
    if not out:
        raise ValueError(f"no valid process grid for p={p} on {Nx:.0f} x {Ny} x {Nz:.0f}")
    return min(out, key=lambda r: r["T"])


def project(cal, spec, code, x_lat=1.0, net=None):
    geom = spec["codes"][code]["geometry"]
    net = net or spec["network"]
    proj = spec["projection"]
    base = spec["codes"]["openfoam"]["geometry"]["box_cells"]
    k_strong = proj["strong_cells"] / (base[0] * base[1] * base[2])
    big = max(cal["cs"], key=lambda c: c["n0"])
    k_spec = proj.get("weak_boxes_per_rank")
    if k_spec:
        k_weak_per_rank = float(k_spec)
        n_w = k_weak_per_rank * geom["box_cells"][0] * geom["box_cells"][1] * geom["box_cells"][2]
        lo = min(c["n0"] for c in cal["cs"])
        if not lo * (1 - 1e-9) <= n_w <= big["n0"] * (1 + 1e-9):
            raise ValueError(f"{code}: weak problem {k_weak_per_rank:g} boxes per rank = {n_w:.0f} cells per rank, outside the "
                             f"calibration's {lo:.0f}-{big['n0']:.0f} cells per rank")
    else:
        ax, az = big["N"][0] / geom["box_cells"][0], big["N"][2] / geom["box_cells"][2]
        if abs(ax - round(ax)) > 1e-9 or abs(az - round(az)) > 1e-9 or round(ax) != round(az):
            raise ValueError(f"{code}: the largest calibration point {big['N']} is not a kx x kz tiling of the box "
                             f"{geom['box_cells']} with kx = kz ({ax:g} x {az:g}), so it cannot define the weak problem; "
                             "set spec projection.weak_boxes_per_rank")
        k_weak_per_rank = ax * az / big["np"]
    out = {"strong": [best_grid(cal, geom, p, k_strong, net, x_lat) for p in proj["ranks"]],
           "weak": [best_grid(cal, geom, p, k_weak_per_rank * p, net, x_lat) for p in proj["ranks"]],
           "boxes": {"strong": k_strong, "weak_per_rank": k_weak_per_rank}}
    for kind in ("strong", "weak"):
        b = out[kind][0]
        for r in out[kind]:
            r["efficiency"] = (b["T"] * b["p"] / (r["T"] * r["p"])) if kind == "strong" else b["T"] / r["T"]
            parts = {"compute": r["t_comp"], "latency": r["t_lat"], "bandwidth": r["t_bw"]}
            r["dominant"] = max(parts, key=parts.get)
    return out


def fmt_table(pr):
    lines = []
    for kind in ("strong", "weak"):
        lines.append(f"  {kind:<6} {'p':>8} {'cells/rank':>11} {'grid':>16} {'halo/n':>7} {'T_step[s]':>10} {'compute':>9} "
                     f"{'latency':>9} {'bandw.':>9} {'eff':>6}  dominant")
        for r in pr[kind]:
            g = r["grid"]
            lines.append(f"  {'':<6} {r['p']:>8.0f} {r['n_per_rank']:>11.3g} {g[0]:>4.0f}x{g[1]:>3.0f}x{g[2]:>7.0f} "
                         f"{r['halo_over_n']:>7.2f} {r['T']:>10.4g} {r['t_comp']:>9.3g} {r['t_lat']:>9.3g} {r['t_bw']:>9.3g} "
                         f"{r['efficiency']:>6.2f}  {r['dominant']}")
    return "\n".join(lines)


# ------------------------------------------------------------------ self test
def _synthetic(slug, np_, N, t_step, b0, m0, k0, c0=0.0, d0=0.0):
    return {"slug": slug, "cells": N[0] * N[1] * N[2],
            "points": [{"np": np_, "threads": 1, "median_time_per_step_s": t_step,
                        "median_run": {"time_per_step_s": t_step, "steps": 100, "dt": 0.1, "cells": N[0] * N[1] * N[2],
                                       "mpi": {"per_step": {"p2p_send": {"calls": m0, "bytes": b0},
                                                            "collective": {"calls": k0}, "alltoall": {"calls": c0, "bytes": d0},
                                                            "mpi_time_s": 0.05 * t_step, "injected_s": 0.0}}}}]}


def self_test():
    spec = json.loads((ROOT / "bench" / "eval" / "spec.json").read_text())
    sizes = {"stock": [1, 1], "x4": [2, 2], "x16": [4, 4]}
    # 1. our exchange plan reproduces the measured O-004 bytes and messages exactly (numbers from o004-mpi-profile)
    ours = {"box_cells": [40, 50, 60], "decomp": "x-pencil", "halo": {"model": "planes", "edges": 10, "faces": 12, "exchanges": 10},
            "alltoall": {"per_step": 12, "comms": ["z", "y"]}}
    measured = {"stock": 853.0e3, "x4": 2121.0e3, "x16": 5922.0e3}
    for s, (ax, az) in sizes.items():
        N = (40 * ax, 50, 60 * az)
        nb, sb, nm, sm = halo(N, (1, 2, 2), ours["halo"])
        assert abs((nb + sb) / measured[s] - 1) < 2e-3, (s, nb + sb)
        assert nm + sm == 50 and sm == 20, (nm, sm)
    # 2. calibration recovers a per-face constant and the all-to-all factor from synthetic records
    of = {"box_cells": [40, 50, 30], "decomp": "blocks", "halo": {"model": "per_face"}}
    recs = {}
    for s, (ax, az) in sizes.items():
        N = (40 * ax, 50, 30 * az)
        f, _, nbr, sd = faces(N, (1, 2, 2))
        F = sum(f[d] for d in "xyz" if not sd[d])
        recs[s] = _synthetic(f"of-{s}", 4, N, 1e-3 * ax * az, 1800.0 * F, 700.0 * 3, 400)
    cal = calibrate(of, recs, sizes, lambda r: r)
    assert abs(cal["bytes_per_face_cell"] - 1800) < 1e-6 and abs(cal["msgs_per_neighbour"] - 700) < 1e-6, cal
    recs_o = {s: _synthetic(f"ours-{s}", 4, (40 * a, 50, 60 * b), 2e-4 * a * b, 1.0, 50, 4, 12,
                            12 * 8 * 0.5 * 40 * a * 50 * 60 * b / 4) for s, (a, b) in sizes.items()}
    cal_o = calibrate(ours, recs_o, sizes, lambda r: r)
    assert abs(cal_o["a2a_f"] - 1.0) < 1e-9, cal_o["a2a_f"]
    # 3. a record whose cells do not match box_cells is refused
    bad = {"x16": _synthetic("bad", 4, (160, 50, 120), 1.0, 1, 1, 1)}
    try:
        calibrate(ours, bad, sizes, lambda r: r)
        raise AssertionError("mismatched box_cells accepted")
    except ValueError:
        pass
    # 4. x-pencils: p_y <= N_y forces many z partners at 1e5 ranks, and the halo per cell grows in weak scaling
    sp = json.loads(json.dumps(spec))
    sp["codes"] = {"openfoam": {"geometry": of}, "ours": {"geometry": ours}}
    sp["projection"]["ranks"] = [1000, 100000]
    pr = project(cal_o, sp, "ours")
    assert pr["weak"][-1]["grid"][1] <= 50 and pr["weak"][-1]["halo_over_n"] > 2 * pr["weak"][0]["halo_over_n"], pr["weak"]
    # 5. strong scaling solves the same physical problem: ours (twice the cells per box) gets twice the cells
    assert abs(pr["strong"][0]["n_per_rank"] * 1000 / sp["projection"]["strong_cells"] - 2.0) < 1e-9
    pf = project(cal, sp, "openfoam")
    assert abs(pf["strong"][0]["n_per_rank"] * 1000 / sp["projection"]["strong_cells"] - 1.0) < 1e-9
    # 6. O-017 y-pencils (px x 1 x pz), 6 calls per solve split 4 (x) / 2 (z). The transpose plan needs px <= min(Ny, Nz) and
    #    pz <= Nx: every chosen grid obeys it; 1e6 ranks on 1e9 cells has no valid grid (the same N_y-tied cap as x-pencils); in weak
    #    scaling px stops at N_y, so the subdomains thin in z and the halo per cell grows. Without all-to-alls (multigrid) the cap is Nx*Nz.
    yp = dict(ours, decomp="y-pencil", alltoall={"per_step": 18, "comms": ["x", "z"], "calls_per_step": {"x": 12, "z": 6}})
    sp6 = json.loads(json.dumps(sp))
    sp6["codes"]["ours"]["geometry"] = yp
    sp6["projection"]["ranks"] = [1000, 10 ** 5, 10 ** 6]
    sp6["projection"]["strong_cells"] = 4 * 10 ** 6 * 40 * 50 * 30      # strong problem as big as the weak one: grid checks pass
    py6 = project(cal_o, sp6, "ours")
    for r in py6["weak"] + py6["strong"]:
        (gx, gy, gz), (Nx6, Ny6, Nz6) = r["grid"], r["N"]
        assert gy == 1 and gx <= min(Ny6, Nz6) and gz <= Nx6 + 1e-9, (r["grid"], r["N"])
    assert py6["weak"][-1]["halo_over_n"] > 2 * py6["weak"][0]["halo_over_n"], [r["halo_over_n"] for r in py6["weak"]]
    sp6["projection"]["ranks"] = [10 ** 6]
    sp6["projection"]["strong_cells"] = 1e9
    for g6 in (yp, ours):
        sp6["codes"]["ours"]["geometry"] = g6
        try:
            project(cal_o, sp6, "ours")
            raise AssertionError(f"{g6['decomp']} accepted 1e6 ranks on 1e9 cells")
        except ValueError:
            pass
    sp6["codes"]["ours"]["geometry"] = {k: v for k, v in yp.items() if k != "alltoall"}
    assert project(cal_o, sp6, "ours")["strong"][0]["grid"][1] == 1
    # 7. node-local x-comm: a fast on-node copy makes the best grid keep px <= ranks per node, and that comm leaves the network bytes
    net7 = dict(spec["network"], intra_node_Bps=1e12, alpha_intra_s=1e-7)
    g7 = dict(yp, node_local="x")
    r7 = best_grid(cal_o, g7, 10 ** 5, 4 * 10 ** 5, net7, 1.0)
    assert r7["grid"][0] <= net7["ranks_per_node"] and r7["t_intra"] > 0, r7
    r7b = step(cal_o, yp, 10 ** 5, 4 * 10 ** 5, net7, 1.0, r7["grid"])
    assert r7b["bytes"] > r7["bytes"] and r7["T"] < r7b["T"], (r7, r7b)
    # 8. bisection-limited all-to-all: charges more beyond m0 nodes, never less; no effect when every comm is node-local or absent
    net8 = dict(spec["network"], bisection={"m0_nodes": 16, "exp": 1 / 3})
    g8 = dict(ours)
    a, b = step(cal_o, g8, 10 ** 5, 4 * 10 ** 5, spec["network"], 1.0, (1, 50, 2000)), step(cal_o, g8, 10 ** 5, 4 * 10 ** 5, net8, 1.0, (1, 50, 2000))
    assert b["T"] > a["T"] and abs(b["bytes"] - a["bytes"]) < 1e-9, (a, b)
    # 9. halo-only multigrid (no all-to-all): compute x (1 + phi (F - 1)); weak cost grows only through log p latency
    mg = {k: v for k, v in yp.items() if k != "alltoall"}
    mg["pressure"] = {"model": "mg", "solves_per_step": 1, "cost_factor": 5.0, "poisson_frac": 0.2, "iters": 4, "halo_planes": 6}
    r9 = step(cal_o, mg, 10 ** 3, 4 * 10 ** 3, spec["network"], 1.0, (10, 1, 100))
    c9 = law.pick(cal_o["cs"], r9["n_per_rank"])["c_cell"] * r9["n_per_rank"]
    assert abs(r9["t_comp"] / c9 - 1.8) < 1e-9, r9
    sp9 = json.loads(json.dumps(sp))
    sp9["projection"].pop("weak_boxes_per_rank", None)   # 9-12 exercise the inferred weak problem; 11 and 13 set the key themselves
    sp9["codes"]["ours"]["geometry"] = mg
    sp9["projection"]["ranks"] = [1000, 10 ** 6]
    w9 = project(cal_o, sp9, "ours")["weak"]
    assert w9[1]["T"] < 1.5 * w9[0]["T"], [r["T"] for r in w9]
    # 10. multigrid as built (A-015): 1 reduction per cycle, agglomeration in groups of 4 down to 25 ranks; the latency differs
    # from 9 by exactly the formula, compute and bytes are unchanged
    mga = json.loads(json.dumps(mg))
    mga["pressure"].update({"reductions_per_cycle": 1, "agglomeration": {"group": 4, "coarse_ranks": 25}})
    r10 = step(cal_o, mga, 10 ** 3, 4 * 10 ** 3, spec["network"], 1.0, (10, 1, 100))
    net = spec["network"]
    A = math.ceil(math.log(1000 / 25) / math.log(4))
    dl = 4 * (-1 * net["alpha_coll_s"] * math.ceil(math.log2(1000)) + 2 * A * 2 * net["alpha_p2p_s"] + net["alpha_coll_s"] * 5)
    assert abs((r10["t_lat"] - r9["t_lat"]) - dl) < 1e-15 and r10["t_comp"] == r9["t_comp"] and r10["bytes"] == r9["bytes"], (r9, r10)
    # 14. halo_msgs (A-041): messages apart from planes. Equal to halo_planes: the same step exactly; fewer messages: the latency
    #     drops by exactly cyc * (H - Hm) * nn * levels * alpha_p2p, compute and bytes are unchanged
    m14 = json.loads(json.dumps(mga)); m14["pressure"]["halo_msgs"] = m14["pressure"]["halo_planes"]
    assert step(cal_o, m14, 10 ** 3, 4 * 10 ** 3, net, 1.0, (10, 1, 100)) == r10
    m14["pressure"]["halo_msgs"] = 4
    r14 = step(cal_o, m14, 10 ** 3, 4 * 10 ** 3, net, 1.0, (10, 1, 100))
    _, _, nbr14, self14 = faces(r10["N"], (10, 1, 100))
    nn14 = sum(nbr14[d] for d in "xyz" if not self14[d])
    lev14 = math.ceil(math.log2(max(r10["n_per_rank"], 2.0)) / 3) + math.ceil(math.log2(10 ** 3) / 3)
    d14 = 1 * 4 * (6 - 4) * nn14 * lev14 * net["alpha_p2p_s"]
    assert abs((r10["t_lat"] - r14["t_lat"]) - d14) < 1e-15 and r14["t_comp"] == r10["t_comp"] and r14["bytes"] == r10["bytes"], (r10, r14)
    # 11. weak problem from the spec (projection.weak_boxes_per_rank): 4, as the x16-on-4-ranks records imply, gives the same rows
    sp11 = json.loads(json.dumps(sp9)); sp11["projection"]["weak_boxes_per_rank"] = 4
    w11 = project(cal_o, sp11, "ours")["weak"]
    assert [r["T"] for r in w11] == [r["T"] for r in w9] and abs(w11[0]["n_per_rank"] - 4 * 40 * 50 * 60) < 1e-6, (w11, w9)
    # 12. inferred weak problem: a largest calibration point that is not a kx = kz tiling of the box is refused (O-017 v9: 192 x 50 x
    #     192 on boxes 40 x 50 x 48 gave 4.8 boxes per rank); the spec key makes the same calibration usable
    cal12 = dict(cal_o); cal12["cs"] = cal_o["cs"] + [dict(cal_o["cs"][-1], N=(192, 50, 240), n0=192 * 50 * 240 / 4)]
    try:
        project(cal12, sp9, "ours")
        raise AssertionError("a non-tiling largest calibration point was accepted for the weak problem")
    except ValueError:
        pass
    assert abs(project(cal12, sp11, "ours")["weak"][0]["n_per_rank"] - 4 * 40 * 50 * 60) < 1e-6
    # 13. a spec weak problem outside the calibrated cells per rank is refused
    sp13 = json.loads(json.dumps(sp11)); sp13["projection"]["weak_boxes_per_rank"] = 100
    try:
        project(cal_o, sp13, "ours")
        raise AssertionError("a weak problem outside the calibration was accepted")
    except ValueError:
        pass
    print(fmt_table(pr))
    print("geometry.py self-test: passed")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        print(__doc__)
