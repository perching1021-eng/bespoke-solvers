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

import functools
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
    a0 = None
    if short is None:
        ps = mpi["per_step"]
        g = lambda cat, k: ps.get(cat, {}).get(k, 0.0)
        t_mpi = ps.get("mpi_time_s", 0.0) - ps.get("injected_s", 0.0)
        fl = mpi.get("functions") or {}
        if "Allreduce" in fl:   # A-072 (D3): a single record too, per step as run_scaling's per_step (totals / steps)
            a0 = fl["Allreduce"]["calls"]["mean"] / L["steps"]
    else:
        S = max(short["points"], key=lambda p: p["np"])["median_run"]
        dn = L["steps"] - S["steps"]
        if dn <= 0:
            raise ValueError("long/short pair: the long run must have more steps")
        bl, bs = L["mpi"]["by_category"], S["mpi"]["by_category"]
        g = lambda cat, k: (bl.get(cat, {}).get(k, 0.0) - bs.get(cat, {}).get(k, 0.0)) / dn
        t_mpi = (L["mpi"]["totals_per_rank"]["mpi_time_s"]["mean"] - S["mpi"]["totals_per_rank"]["mpi_time_s"]["mean"]) / dn
        fl, fs = L["mpi"].get("functions", {}), S["mpi"].get("functions", {})
        if "Allreduce" in fl and "Allreduce" in fs:   # A-055: the all-reduces alone, for pressure.structure.k0 "global"
            a0 = (fl["Allreduce"]["calls"]["mean"] - fs["Allreduce"]["calls"]["mean"]) / dn
    return {"np": pt["np"], "t_step": t_step, "t_mpi": t_mpi, "dt": L.get("dt"), "cells": L.get("cells") or long.get("cells"),
            "m0": g("p2p_send", "calls"), "b0": g("p2p_send", "bytes"), "k0": g("collective", "calls"),
            "c0": g("alltoall", "calls"), "d0": g("alltoall", "bytes"), "a0": a0}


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


# ------------------------------------------------------------------ multigrid structure (A-055, projection v11)
def _smallest_factor(n, mf):
    if n <= 1:
        return 1
    for f in (2, 3, 5, 7):
        if f <= mf and n % f == 0:
            return f
    return 1


def mg_hierarchy(Nx, Nz, px, pz, hx, hz, max_factor=3, aniso=2.0, agg_group=2):
    """PoissonMG's x-z hierarchy (poisson_mg.cpp nextFactors / groupSize / spanRatio), agglomeration included. y is never coarsened.
    Returns [(kind, NxG, NzG, qx, qz, nx, nz, hx, hz)]: kind "fine" | "coarse" | "agg" (an agglomeration: the same grid on fewer ranks,
    not smoothed); qx x qz the ranks holding the level, nx x nz a holding rank's block. The last entry is the coarsest (solved directly)."""
    nx, nz = Nx // px, Nz // pz
    L = [("fine", Nx, Nz, px, pz, nx, nz, hx, hz)]
    while True:
        fx, fz = _smallest_factor(Nx, max_factor), _smallest_factor(Nz, max_factor)
        if fx == 1 and fz == 1 and Nx * Nz > 64:
            fx, fz = _smallest_factor(Nx, 7), _smallest_factor(Nz, 7)
        if fx == 1 and fz == 1:
            return L
        hmin = min(h for f, h in ((fx, hx), (fz, hz)) if f > 1)
        fx = fx if fx > 1 and hx < aniso * hmin * (1 + 1e-12) else 1
        fz = fz if fz > 1 and hz < aniso * hmin * (1 + 1e-12) else 1

        def group(p, n, f):
            for g in range(max(agg_group, 2), p):
                if p % g == 0 and (n * g) % f == 0:
                    return g
            return p
        gx = group(px, nx, fx) if nx % fx else 1
        gz = group(pz, nz, fz) if nz % fz else 1
        if gx > 1 or gz > 1:
            px //= gx; pz //= gz; nx *= gx; nz *= gz
            L.append(("agg", Nx, Nz, px, pz, nx, nz, hx, hz))
            continue
        Nx //= fx; Nz //= fz; nx //= fx; nz //= fz; hx *= fx; hz *= fz
        L.append(("coarse", Nx, Nz, px, pz, nx, nz, hx, hz))


FP32_BYTES = 4.0          # one FP32 value (the mixed-precision multigrid's levels)
MG_EXCHANGES_PER_LEVEL = 6.0   # A-072: a smoothed level's ghost exchanges per V(2,1) cycle (poisson_mg.cpp vcycle: 3 pre-smoothing with
                               # the zero-phi skip, 1 residual, 1 post-smoothing after the interpolation's skip, 1 as the coarse level of a
                               # prolongation); a level directly above an agglomeration makes one more (its post-smoothing cannot skip)
MG_COARSEST_MAX = 4096   # PoissonMG refuses a coarsest grid above this many x-z cells (poisson_mg.cpp, "coarsest grid too large")


@functools.lru_cache(maxsize=None)
def mg_coarsest_cells(Nx, Nz, hx, hz, max_factor=3, aniso=2.0):
    """x-z cells of PoissonMG's coarsest grid for a global Nx x Nz mesh. The hierarchy's grids depend on the global counts only
    (A-015: the 1-rank hierarchy on every layout), so one rank stands for all."""
    H = mg_hierarchy(Nx, Nz, 1, 1, hx, hz, max_factor, aniso)
    return H[-1][1] * H[-1][2]


def _divisors(n):
    n = int(n)
    small = [d for d in range(1, int(math.isqrt(n)) + 1) if n % d == 0]
    return sorted(set(small + [n // d for d in small]))


def reference_tiling(N, P, st):
    """The integer mesh and process grid on which mg_structure evaluates the hierarchy for a projection point (A-055 pre-registration,
    'the nearest integer tiling of each projection point'): returns (px, pz, nx, nz), a px x pz grid of nx x nz blocks.
    - st["reference"]["block"] = [bx, bz] (weak): a fixed block per rank on a square q x q grid, i.e. the mesh (q bx) x (q bz);
      pre-registered as 40s x 50 x 48s on (s/2)^2 (bx, bz = 80, 96). q = round(sqrt(p)) unless that mesh's multigrid is one the
      solver refuses (coarsest grid > MG_COARSEST_MAX x-z cells); then the nearest legal q (A-064 D1).
    - every tiling returned is legal; a strong mesh that is not raises ValueError.
    - st["reference"]["mesh"] = [X, Z] (strong): a fixed global mesh; of the exact tilings (px | X, pz | Z) the one whose px pz is nearest
      p in ratio, then whose block is nearest the box's x:z shape; pre-registered as 5120 x 50 x 6144.
    - no reference: as "mesh", on the point's own (rounded) mesh."""
    p = max(P[0] * P[2], 1.0)
    ref = st.get("reference") or {}
    bx, _, bz = st["box_cells"]
    hx, hz = st["box_len"][0] / bx, st["box_len"][1] / bz
    mf, an = st.get("max_factor", 3), st.get("aniso", 2.0)

    def legal(X, Z):
        return mg_coarsest_cells(X, Z, hx, hz, mf, an) <= MG_COARSEST_MAX

    if "block" in ref:
        # A-064 (D1): the q whose mesh the solver accepts (coarsest grid <= MG_COARSEST_MAX x-z cells), nearest sqrt(p) in
        # |log(q^2/p)|, ties to the smaller q. round(sqrt p) alone gave meshes the solver refuses (q 173, 316, 548: coarsest 29929,
        # 6241, 18769 cells), so the model projected runs that cannot start.
        rb = (int(ref["block"][0]), int(ref["block"][1]))
        q0 = max(1, round(math.sqrt(p)))
        for q in sorted(range(1, 2 * q0 + 2), key=lambda q: (round(abs(math.log(q * q / p)), 12), q)):
            if legal(q * rb[0], q * rb[1]):
                return q, q, rb[0], rb[1]
        raise ValueError(f"reference_tiling: no q x q tiling of {rb[0]} x {rb[1]} blocks near p {p:g} gives a multigrid the solver accepts")
    X, Z = (int(round(v)) for v in (ref["mesh"] if "mesh" in ref else (N[0], N[2])))
    if not legal(X, Z):   # A-064 (D1): the strong mesh is fixed, so it must itself be one the solver accepts
        raise ValueError(f"reference_tiling: the {X} x {Z} mesh's coarsest multigrid grid has "
                         f"{mg_coarsest_cells(X, Z, hx, hz, mf, an)} x-z cells > {MG_COARSEST_MAX}: the solver refuses it")
    px, pz = min(((a, b) for a in _divisors(X) for b in _divisors(Z)),
                 key=lambda t: (round(abs(math.log(t[0] * t[1] / p)), 12),
                                round(abs(math.log((X / t[0]) / (Z / t[1])) - math.log(bx / bz)), 12), t[0]))
    return px, pz, X // px, Z // pz


def mg_structure(N, P, st, ranks_per_node):
    """Ours' multigrid traffic per V-cycle on the solver's real hierarchy (A-055; pressure.structure, see step()).
    The hierarchy needs an integer mesh, so it is evaluated on the point's reference tiling (reference_tiling: weak 80 x 96 blocks on
    q x q, strong 5120 x 6144 tiled exactly), not on the continuous grid being searched; so the grid search cannot exploit hierarchy
    quirks of odd grids. Messages and agglomerations are counted on the busiest rank's chain (a rank holding every level: the critical
    path); face bytes are scaled from the reference blocks to the searched grid's blocks (the point's own cells per rank).
    A-072 (host6 job 021, a072-mg-bytes-residual-desk): a z exchange sends whole planes, the level's 2G x ghost columns included
    (poisson_mg.cpp ghosts(): D x L.sp, L.sp = (nx + 2G) Ny; G = st["ghost_depth"], 1, or 2 with mg_ca_smooth), and a level directly
    above an agglomeration makes one more exchange per cycle (prolongFrom() from an agglomerated level returns 0 fresh rings, so the
    first post-smoothing sweep keeps its exchange): its bytes are charged (MG_EXCHANGES_PER_LEVEL + 1) / MG_EXCHANGES_PER_LEVEL.
    The messages need neither: msgs_per_agg absorbs the extra exchange, and a plane is one message."""
    px, pz, nx, nz = reference_tiling(N, P, st)
    xc, zc = N[0] / P[0], N[2] / P[2]   # the searched grid's blocks, for the bytes
    bx, _, bz = st["box_cells"]
    hx, hz = st["box_len"][0] / bx, st["box_len"][1] / bz
    H = mg_hierarchy(px * nx, pz * nz, px, pz, hx, hz, st.get("max_factor", 3), st.get("aniso", 2.0), st.get("agg_group", 2))
    ny = N[1]
    G = st.get("ghost_depth", 1)
    nbr = aggs = 0
    agg_lat = 0.0
    byts = 0.0
    thr = st.get("fp64_shift_below")
    for i, (kind, _, _, qx, qz, lx, lz, hlx, hlz) in enumerate(H[:-1]):
        if kind == "agg":
            aggs += 1
            continue
        w = 1.0 if st.get("share", "node") == "raw" else max(1.0 / ranks_per_node, qx * qz / (px * pz))
        m = 2.0 if (thr is not None and 2.0 * (1.0 / hlx ** 2 + 1.0 / hlz ** 2) < thr) else 1.0
        if H[i + 1][0] == "agg":   # A-072: one more exchange per cycle above an agglomeration
            m *= (MG_EXCHANGES_PER_LEVEL + 1.0) / MG_EXCHANGES_PER_LEVEL
        if qx > 1:
            nbr += 2; byts += 2 * ny * lz * (zc / nz) * w * m
        if qz > 1:
            nbr += 2; byts += 2 * ny * (lx * (xc / nx) + 2 * G) * w * m
    # A-064 (D2): prolongFrom() exchanges the coarse level's ghosts before interpolating, on every non-agglomerated coarse level,
    # the coarsest included (poisson_mg.cpp prolongFrom). The loop above skips the coarsest (the fitted msgs_per_level_neighbour
    # covers the other levels' exchanges); where the coarsest is spread over ranks it adds one exchange per neighbour per cycle,
    # of FP32 values (x2 for an FP64 level), weighted like the other levels.
    cmsgs = cbyts = 0.0
    kind, _, _, qx, qz, lx, lz, hlx, hlz = H[-1]
    if kind != "agg":
        w = 1.0 if st.get("share", "node") == "raw" else max(1.0 / ranks_per_node, qx * qz / (px * pz))
        m = 2.0 if (thr is not None and 2.0 * (1.0 / hlx ** 2 + 1.0 / hlz ** 2) < thr) else 1.0
        if qx > 1:
            cmsgs += 2; cbyts += 2 * ny * lz * (zc / nz) * w * m
        if qz > 1:
            cmsgs += 2; cbyts += 2 * ny * (lx * (xc / nx) + 2 * G) * w * m
    prev = H[0]
    for e in H[1:]:
        if e[0] == "agg":   # gather onto the group's leader, then scatter back, per cycle
            g = (prev[3] // e[3]) * (prev[4] // e[4])
            agg_lat += 2 * math.ceil(math.log2(g))
        prev = e
    qc = H[-1][3] * H[-1][4]
    return {"msgs": st["msgs_per_level_neighbour"] * nbr + st["msgs_per_agg"] * aggs + cmsgs, "agg_p2p": agg_lat,
            "coarse_coll": math.ceil(math.log2(qc)) if qc > 1 else 0,
            "bytes": st["bytes_per_face_cell"] * byts + FP32_BYTES * cbyts, "coarsest_ghost_msgs": cmsgs,
            "coarsest_ghost_bytes": FP32_BYTES * cbyts,
            "levels": sum(1 for e in H if e[0] != "agg"), "aggs": aggs, "block": (nx, nz), "tiling": (px, pz)}


# ------------------------------------------------------------------ projection
PY_CANDS =list(range(1, 11)) + [12, 14, 16, 20, 25, 30, 35, 40, 45, 50, 60, 80, 100, 128, 160, 200, 256, 320, 400, 512]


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
        red = pr.get("reductions_per_cycle", 2)
        st = pr.get("structure")
        if st:   # A-055 (projection v11): the solver's real hierarchy; absent, the v10 terms below, unchanged
            S = mg_structure(N, P, dict(st, box_cells=geom["box_cells"]), R)
            lat += cyc * ((S["msgs"] + S["agg_p2p"]) * net["alpha_p2p_s"]
                          + (red * math.ceil(math.log2(p)) + S["coarse_coll"]) * net["alpha_coll_s"])
            bw_b += cyc * S["bytes"]
            if st.get("k0") == "global":   # the measured collectives minus the multigrid's own, which are charged above
                if c.get("a0") is None:
                    raise ValueError(f"pressure.structure.k0 'global' needs Allreduce counts in calibration {c.get('slug')}")
                k0g = c["a0"] - pr["solves_per_step"] * pr["iters"] * red
                lat -= (c["k0"] - k0g) * net["alpha_coll_s"] * math.ceil(math.log2(p))
        else:
            levels = math.ceil(math.log2(max(n, 2.0)) / 3) + math.ceil(math.log2(p) / 3)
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


def for_kind(geom, kind):
    """A-072 (D3): pressure.structure.reference may hold one reference per kind, {"strong": {"mesh": ...}, "weak": {"block": ...}} (the
    spec's form); the geometry for that kind carries its own. A single reference (v11's scripts set it per kind) is returned unchanged."""
    st = (geom.get("pressure") or {}).get("structure") or {}
    ref = st.get("reference") or {}
    if kind not in ref:
        return geom
    g = json.loads(json.dumps(geom))
    g["pressure"]["structure"]["reference"] = ref[kind]
    return g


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
    out = {"strong": [best_grid(cal, for_kind(geom, "strong"), p, k_strong, net, x_lat) for p in proj["ranks"]],
           "weak": [best_grid(cal, for_kind(geom, "weak"), p, k_weak_per_rank * p, net, x_lat) for p in proj["ranks"]],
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
def _synthetic(slug, np_, N, t_step, b0, m0, k0, c0=0.0, d0=0.0, a0=None):
    r = {"slug": slug, "cells": N[0] * N[1] * N[2],
         "points": [{"np": np_, "threads": 1, "median_time_per_step_s": t_step,
                     "median_run": {"time_per_step_s": t_step, "steps": 100, "dt": 0.1, "cells": N[0] * N[1] * N[2],
                                    "mpi": {"per_step": {"p2p_send": {"calls": m0, "bytes": b0},
                                                         "collective": {"calls": k0}, "alltoall": {"calls": c0, "bytes": d0},
                                                         "mpi_time_s": 0.05 * t_step, "injected_s": 0.0}}}}]}
    if a0 is not None:   # mpicount's per-function totals (run_scaling keeps them): the all-reduces, for pressure.structure.k0 "global"
        r["points"][0]["median_run"]["mpi"]["functions"] = {"Allreduce": {"calls": {"mean": a0 * 100}}}
    return r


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
    # 15. A-055: the multigrid hierarchy replica gives the solver's own levels (describe() in a055-k0p-m2's run.json, x16 of the
    #     40x50x48 box, Lx 16, Lz 8) on 2x2, 4x4 and 8x8 ranks, agglomerations included
    want = {2: "160x192>160x96>80x48>40x24>20x12>10x6>[2x2->1x1]>5x3>5x1",
            4: "160x192>160x96>80x48>40x24>20x12>[4x4->2x2]>10x6>[2x2->1x1]>5x3>5x1",
            8: "160x192>160x96>80x48>40x24>[8x8->4x4]>20x12>[4x4->2x2]>10x6>[2x2->1x1]>5x3>5x1"}
    for q, w in want.items():
        Hq = mg_hierarchy(160, 192, q, q, 0.1, 2.0 / 48)
        got, prev = [], Hq[0]
        for e in Hq:
            got.append(f"[{prev[3]}x{prev[4]}->{e[3]}x{e[4]}]" if e[0] == "agg" else f"{e[1]}x{e[2]}")
            prev = e
        assert ">".join(got) == w, (q, ">".join(got))
    # 16. the structure's messages reproduce the measured busiest-rank MG sends per step (a055-k0p-m2: Isend max - 40, 6 cycles)
    st16 = {"msgs_per_level_neighbour": 5.89, "msgs_per_agg": 4.0, "bytes_per_face_cell": 25.5, "box_len": [4.0, 2.0],
            "box_cells": [40, 50, 48]}
    for q, meas in ((2, 876), (4, 900), (8, 924)):
        m16 = 6 * mg_structure((160, 50, 192), (q, 1, q), st16, 48)["msgs"]
        assert abs(m16 / meas - 1) < 0.01, (q, m16, meas)
    # 17. pressure.structure in step(): node share never charges more bytes than raw; FP64 levels add bytes; k0 'global' takes the
    #     multigrid's collectives out of k0 and leaves compute alone; a calibration without Allreduce counts is refused for it
    g17 = json.loads(json.dumps(mga)); g17["box_cells"] = [40, 50, 48]
    g17["pressure"]["structure"] = dict(st16, share="node", reference={"mesh": [5120, 6144]})   # A-064: a mesh the solver accepts
    g17["pressure"]["structure"].pop("box_cells")
    cal17 = {"cs": [dict(c, a0=7.0, k0=25.0) for c in cal_o["cs"]]}
    P17 = (40, 1, 25)
    rn = step(cal17, g17, 10 ** 3, 4 * 10 ** 3, net, 1.0, P17)
    g17r = json.loads(json.dumps(g17)); g17r["pressure"]["structure"]["share"] = "raw"
    rr = step(cal17, g17r, 10 ** 3, 4 * 10 ** 3, net, 1.0, P17)
    assert rn["bytes"] <= rr["bytes"] and rn["t_comp"] == rr["t_comp"], (rn, rr)
    g17f = json.loads(json.dumps(g17r)); g17f["pressure"]["structure"]["fp64_shift_below"] = 1e9   # every level FP64
    assert step(cal17, g17f, 10 ** 3, 4 * 10 ** 3, net, 1.0, P17)["bytes"] > rr["bytes"]
    g17k = json.loads(json.dumps(g17)); g17k["pressure"]["structure"]["k0"] = "global"
    rk = step(cal17, g17k, 10 ** 3, 4 * 10 ** 3, net, 1.0, P17)
    k0g = 7.0 - g17["pressure"]["solves_per_step"] * g17["pressure"]["iters"] * 1
    assert abs((rn["t_lat"] - rk["t_lat"]) - (25.0 - k0g) * net["alpha_coll_s"] * math.ceil(math.log2(10 ** 3))) < 1e-15, (rn, rk)
    try:
        step({"cs": [dict(c, a0=None) for c in cal_o["cs"]]}, g17k, 10 ** 3, 4 * 10 ** 3, net, 1.0, P17)
        raise AssertionError("k0 'global' accepted a calibration without Allreduce counts")
    except ValueError:
        pass
    # 18. the reference tiling (A-055 pre-registration): weak keeps 80 x 96 blocks on round(sqrt p)^2 ranks; strong tiles 5120 x 6144
    #     exactly, px pz nearest p, then the block nearest the box's 40:48 shape; the searched grid's own shape does not matter
    s18 = {"box_cells": [40, 50, 48], "box_len": [4.0, 2.0]}
    assert reference_tiling(None, (100.0, 1, 100.0), dict(s18, reference={"block": [80, 96]})) == (100, 100, 80, 96)
    assert reference_tiling(None, (60.0, 1, 50.0), dict(s18, reference={"block": [80, 96]})) == (55, 55, 80, 96)
    sm = dict(s18, reference={"mesh": [5120, 6144]})
    assert reference_tiling(None, (32.0, 1, 32.0), sm) == (32, 32, 160, 192)
    assert reference_tiling(None, (16.0, 1, 64.0), sm) == (32, 32, 160, 192)
    assert reference_tiling(None, (1157.0, 1, 864.0), sm) == (1280, 768, 4, 8)
    # 19. A-064 (D1): every weak tiling is one the solver accepts (coarsest grid <= MG_COARSEST_MAX x-z cells). round(sqrt p) is kept
    #     where legal; at 3e4, 1e5 and 3e5 it was not (coarsest 29929, 6241, 18769 cells) and the nearest legal q is taken (pre-
    #     registered, msg to orch 14 Dec); the strong reference mesh is legal and an illegal one is refused
    sw = dict(s18, reference={"block": [80, 96]})
    hx19, hz19 = 4.0 / 40, 2.0 / 48
    for p19, q19 in ((1e3, 32), (3e3, 55), (1e4, 100), (3e4, 174), (1e5, 315), (3e5, 549), (1e6, 1000)):
        r19 = reference_tiling(None, (math.sqrt(p19), 1, math.sqrt(p19)), sw)
        assert r19 == (q19, q19, 80, 96), (p19, r19)
        assert mg_coarsest_cells(80 * q19, 96 * q19, hx19, hz19) <= MG_COARSEST_MAX
    for q19, c19 in ((173, 29929), (316, 6241), (548, 18769)):
        assert mg_coarsest_cells(80 * q19, 96 * q19, hx19, hz19) == c19, q19
    assert mg_coarsest_cells(5120, 6144, hx19, hz19) <= MG_COARSEST_MAX
    try:
        reference_tiling(None, (32.0, 1, 32.0), dict(s18, reference={"mesh": [80 * 173, 96 * 173]}))
        raise AssertionError("a strong mesh the solver refuses was accepted")
    except ValueError:
        pass
    # 20. A-064 (D2): the coarsest level's prolongation ghost exchange: one message per neighbour per cycle where the coarsest grid
    #     is spread over ranks (weak q 55: 11 x 11 on 11 x 11 ranks), none where it is on one rank (test 16's 2x2..8x8 chains);
    #     FP32 bytes, x2 when the level is FP64
    S20 = mg_structure((80 * 55, 50, 96 * 55), (55, 1, 55), dict(st16, reference={"block": [80, 96]}), 48)
    assert S20["coarsest_ghost_msgs"] == 4, S20
    for q in (2, 4, 8):
        assert mg_structure((160, 50, 192), (q, 1, q), st16, 48)["coarsest_ghost_msgs"] == 0
    st20 = dict(st16, reference={"block": [80, 96]}, share="raw")
    face = 2 * 50 * 1 + 2 * 50 * (1 + 2)   # the coarsest 11 x 11 on 11 x 11 ranks: 1 x 1 blocks, 50 cells in y, both axes, both
                                           # sides; the z planes carry the 2G = 2 x ghost columns (A-072)
    S32 = mg_structure((80 * 55, 50, 96 * 55), (55, 1, 55), st20, 48)
    S64 = mg_structure((80 * 55, 50, 96 * 55), (55, 1, 55), dict(st20, fp64_shift_below=1e9), 48)
    assert S32["coarsest_ghost_bytes"] == FP32_BYTES * face and S64["coarsest_ghost_bytes"] == 2 * FP32_BYTES * face, (S32, S64)
    assert S20["coarsest_ghost_bytes"] > 0
    # 21. A-072 (D3): the spec's per-kind reference {"strong": ..., "weak": ...} gives each kind's geometry its own reference, the
    #     geometry v11's scripts built by setting that reference per kind; a single reference passes through unchanged
    refs21 = {"strong": {"mesh": [5120, 6144]}, "weak": {"block": [80, 96]}}
    g21 = json.loads(json.dumps(g17)); g21["pressure"]["structure"]["reference"] = refs21
    for kind21, ref21 in refs21.items():
        gk = json.loads(json.dumps(g17)); gk["pressure"]["structure"]["reference"] = ref21
        assert for_kind(g21, kind21) == gk, kind21
    assert for_kind(g17, "weak") is g17 and g21["pressure"]["structure"]["reference"] == refs21
    # 22. A-072: the structure's bytes reproduce the measured busiest-rank multigrid bytes per cycle on D1's x16 (host6 job 021,
    #     o017-layout-projection-v11b: Isend bytes max of the 2-cycle runs minus the step's plan, over 6 cycles), within 2 %; without
    #     the z planes' ghost columns and the exchange above each agglomeration the np 64 point is 13.6 % above the model
    st22 = {"msgs_per_level_neighbour": 5.8643, "msgs_per_agg": 3.2857, "bytes_per_face_cell": 23.074, "box_len": [4.0, 2.0],
            "box_cells": [60, 50, 48], "fp64_shift_below": 0.2717783108687206, "share": "raw"}
    for q, meas in ((2, 1019610.0), (4, 589205.0), (8, 392000.0)):
        b22 = mg_structure((240, 50, 192), (q, 1, q), st22, 48)["bytes"]
        assert abs(meas / b22 - 1) < 0.02, (q, b22, meas)
    print(fmt_table(pr))
    print("geometry.py self-test: passed")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        print(__doc__)
