#!/usr/bin/env python3
"""T-019: geometry-aware projection of both codes to 1e3-1e5 ranks (PROJECTED; network ASSUMED).

bench/model/project.py (what score.py prints) scales halo bytes with a power law of cells per rank and all-to-all
latency with sqrt(p). This script replaces those two laws with the exact subdomain geometry, calibrated on the O-004
mpicount records (np 4, 1 x 2 x 2 pencils, start-up cancelled by long minus short runs):

  problem   the SAME physical problem for both codes: k stock boxes (4d x 2d x 2d) replicated in x and z, kx = kz.
            Strong: k = 1e9 / 60000 (OpenFOAM 1e9 cells, ours 2e9). Weak: 4 boxes per rank (= the x16 size on 4 ranks).
  compute   c_cell from the calibration size whose cells per rank is closest (spec rule; includes laptop cache effects)
  halo      bytes = sum over faces of (face cells x bytes per face cell per step); coefficients fitted per direction
            (ours: y and z faces differ; OpenFOAM: one constant). Messages = per-neighbour count x neighbours.
  all-to-all (ours) 12 per step, half on the z and half on the y sub-communicator; bytes per call 8 n f (P-1)/P;
            time pairwise (P-1) a + B b, or Bruck ceil(log2 P) a + B b log2(P)/2; 'auto' = the cheaper (MPI picks by size)
  reductions k0 a_coll ceil(log2 p); OpenFOAM k0 flat (as measured) or growing with log2 N (fit over the 3 sizes)
  grid      ours: x-pencils 1 x py x pz as built (py <= Ny = 50), py autotuned (run.dims); what-if: 3D blocks for the
            explicit part + 2 extra transposes per Poisson solve; OpenFOAM: compact 3D blocks (best simple/scotch)
Latency terms are multiplied by the measured latency exposure (O-004). Writes tables.md and projection.json here.
"""
import copy
import itertools
import json
import math
import sys
from pathlib import Path

ROOT = Path("/home/bespoke/bespoke-solvers")
sys.path.insert(0, str(ROOT / "bench" / "model"))
import project as M  # noqa: E402

O = ROOT / "results/wt-t018/results/o004"
OUT = Path(__file__).resolve().parent
SPEC = json.loads((ROOT / "bench/eval/spec.json").read_text())
BOX = {"openfoam": (40, 50, 30), "ours": (40, 50, 60)}
CAL = (("stock", 1), ("x4", 2), ("x16", 4))
TAG = {"openfoam": ("of", "-v2"), "ours": ("ours", "")}
DT = {"openfoam": 0.2, "ours": 0.272524753}     # scorecard manifest (A-009; t017-z2-cfl10 mean adaptive step)
UT_D = 395 * 2e-5                                # nominal u_tau / delta
RANKS = SPEC["projection"]["ranks"]
PY_CANDS = list(range(1, 11)) + [12, 14, 16, 20, 25, 30, 35, 40, 45, 50]


def rec(tag):
    return json.loads((O / tag / "record" / "record.json").read_text())


def faces(N, P):
    """Average face cells per rank by direction (one cell deep), and neighbour count. x, z periodic; y walls."""
    (Nx, Ny, Nz), (px, py, pz) = N, P
    sx, sy, sz = Nx / px, Ny / py, Nz / pz
    fx = 2.0 if px >= 2 else 0.0
    fy = 2.0 * (py - 1) / py
    fz = 2.0 if pz >= 2 else 0.0
    return {"x": fx * sy * sz, "y": fy * sx * sz, "z": fz * sx * sy}, fx + fy + fz


# Our solver's halo traffic per step, from its code (channel.cpp, comm.cpp): 3 RK stages x (fillGhosts: exchangeAll of
# u, v, w; project: exchange of u, v, w and of phi) + 1 exchangeAll of nu_eff = 10 field-planes with edges (exchangeAll goes
# direction by direction, later directions carry the earlier ghosts) and 12 face-only field-planes. A rank that is its own
# neighbour (one rank across periodic x) still sends through MPI: mpicount counts it, the network never sees it.
OURS_ALL, OURS_FACE, OURS_EXCH = 10, 12, 10


def ours_halo(N, P):
    """(bytes to other ranks, bytes to self, messages to other ranks) per step and rank, average over y positions."""
    (Nx, Ny, Nz), (px, py, pz) = N, P
    sx, sy, sz = Nx / px, Ny / py, Nz / pz
    ny = 2.0 * (py - 1) / py                 # y neighbours (walls at the ends)
    nzn = 2.0                                # z neighbours (periodic); pz = 1 means itself
    nxn = 2.0
    all_ = {"x": nxn * sy * sz, "y": ny * (sx + 2) * sz, "z": nzn * (sx + 2) * (sy + 2)}
    face = {"x": nxn * sy * sz, "y": ny * sx * sz, "z": nzn * sx * sy}
    self_dirs = {"x": px == 1, "y": False, "z": pz == 1}
    net = slf = 0.0
    msgs = 0.0
    for d_ in "xyz":
        b = 8.0 * (OURS_ALL * all_[d_] + OURS_FACE * face[d_])
        if self_dirs[d_]:
            slf += b
        else:
            net += b
            msgs += OURS_EXCH * {"x": nxn, "y": ny, "z": nzn}[d_]
    return net, slf, msgs


def lsq2(rows):
    """Least squares b = a1 x1 + a2 x2 (no intercept)."""
    s11 = sum(r[0] * r[0] for r in rows); s12 = sum(r[0] * r[1] for r in rows); s22 = sum(r[1] * r[1] for r in rows)
    t1 = sum(r[0] * r[2] for r in rows); t2 = sum(r[1] * r[2] for r in rows)
    det = s11 * s22 - s12 * s12
    return (t1 * s22 - t2 * s12) / det, (s11 * t2 - s12 * t1) / det


def calibrate(code):
    pre, suf = TAG[code]
    cs = []
    for s, k in CAL:
        L, S = rec(f"{pre}-{s}-long{suf}"), rec(f"{pre}-{s}-short")
        c = M.calib_from_record(L)
        Lm, Sm = L["points"][0]["median_run"], S["points"][0]["median_run"]
        dn = Lm["steps"] - Sm["steps"]
        g = lambda cat, key: (Lm["mpi"]["by_category"].get(cat, {}).get(key, 0.0)
                              - Sm["mpi"]["by_category"].get(cat, {}).get(key, 0.0)) / dn
        t_mpi = (Lm["mpi"]["totals_per_rank"]["mpi_time_s"]["mean"] - Sm["mpi"]["totals_per_rank"]["mpi_time_s"]["mean"]) / dn
        N = (BOX[code][0] * k, BOX[code][1], BOX[code][2] * k)
        F, nb = faces(N, (1, 2, 2))
        c.update(size=s, N=N, m0=g("p2p_send", "calls"), b0=g("p2p_send", "bytes"), k0=g("collective", "calls"),
                 c0=g("alltoall", "calls"), d0=g("alltoall", "bytes"), t_mpi=t_mpi, faces=F, nbr0=nb,
                 c_cell=max(c["t_step"] - t_mpi, 0.0) / c["n0"])
        cs.append(c)
    # halo bytes per face cell per step, by direction (x faces: none on the laptop; assume like z, the other periodic one)
    if code == "ours":
        ay = az = None                        # exact model, see ours_halo(); checked below
    else:
        a = sum(c["b0"] for c in cs) / sum(c["faces"]["y"] + c["faces"]["z"] for c in cs)
        ay = az = a
    msg_per_nbr = sum(c["m0"] / c["nbr0"] for c in cs) / len(cs)
    k0s = [c["k0"] for c in cs]
    xs = [math.log2(c["cells"]) for c in cs]
    xm, ym = sum(xs) / 3, sum(k0s) / 3
    kb = sum((x - xm) * (y - ym) for x, y in zip(xs, k0s)) / sum((x - xm) ** 2 for x in xs)
    a2a = None
    if code == "ours":  # 12 all-to-alls, P = 2 on both sub-communicators at np 4: off-rank fraction 1/2
        a2a = sum(c["d0"] / (8 * c["n0"] * c["c0"] * 0.5) for c in cs) / len(cs)
    return {"cs": cs, "ay": ay, "az": az, "ax": az, "msg_per_nbr": msg_per_nbr if code == "openfoam" else OURS_EXCH, "k0_fit": (ym - kb * xm, kb),
            "c0": round(sum(c["c0"] for c in cs) / 3), "a2a_f": a2a}


def a2a_time(P, n, f, net, algo, beta):
    if P <= 1:
        return 0.0, 0.0
    B = 8.0 * n * f * (P - 1) / P
    pw = ((P - 1) * net["alpha_p2p_s"], B * beta)
    lg = math.ceil(math.log2(P))
    br = (lg * net["alpha_p2p_s"], 8.0 * n * f * max(1.0, math.log2(P) / 2) * beta)
    if algo == "pairwise":
        return pw
    if algo == "bruck":
        return br
    return min(pw, br, key=lambda t: t[0] + t[1])


def step(cal, code, p, k, net, v, x_lat, grid):
    """Step time on p ranks for k boxes with process grid (px, py, pz)."""
    Nx, Ny, Nz = BOX[code][0] * math.sqrt(k), BOX[code][1], BOX[code][2] * math.sqrt(k)
    N = Nx * Ny * Nz
    n = N / p
    c = M.pick(cal["cs"], n)
    beta = net["ranks_per_node"] / net["node_bandwidth_Bps"]
    F, nb = faces((Nx, Ny, Nz), grid)
    nb *= v.get("nbr_factor", {}).get(code, 1.0)
    if code == "ours":
        halo_b, _, msgs = ours_halo((Nx, Ny, Nz), grid)
    else:
        halo_b = cal["ax"] * F["x"] + cal["ay"] * F["y"] + cal["az"] * F["z"]
        msgs = cal["msg_per_nbr"] * nb
    k0 = c["k0"]
    if code == "openfoam" and v.get("k0_growth"):
        a, b = cal["k0_fit"]
        k0 = max(k0, a + b * math.log2(N))
    lat = msgs * net["alpha_p2p_s"] + k0 * net["alpha_coll_s"] * math.ceil(math.log2(p))
    bw = halo_b * beta
    nbytes = halo_b
    if code == "ours":
        px, py, pz = grid
        calls = [(cal["c0"] / 2, pz * px), (cal["c0"] / 2, py)]       # Poisson pencils 1 x py x (px pz)
        if px > 1:
            calls.append((cal["c0"] / 4 * 2, px))                       # block <-> x-pencil: 2 per Poisson solve (4 a2a each)
        for ncall, P in calls:
            tl, tb = a2a_time(P, n, cal["a2a_f"], net, v.get("a2a", "pairwise"), beta)
            lat += ncall * tl
            bw += ncall * tb
            nbytes += ncall * tb / beta
    comp = c["c_cell"] * n
    T = comp + x_lat * lat + bw
    return {"p": p, "n": n, "N": N, "grid": grid, "T": T, "comp": comp, "lat": x_lat * lat, "bw": bw,
            "halo_over_n": sum(F.values()) / n, "bytes": nbytes, "halo_bytes": halo_b}


def best(cal, code, p, k, net, v, x_lat):
    Nx, Ny, Nz = BOX[code][0] * math.sqrt(k), BOX[code][1], BOX[code][2] * math.sqrt(k)
    cands = []
    if code == "ours" and not v.get("blocks"):
        pxs = [1]
    else:  # log-spaced candidates; the optimum is flat, so a coarse scan is enough
        pxs = sorted({max(1, round(Nx ** (i / 40))) for i in range(41)} | {1})
    for px in pxs:
        for py in PY_CANDS:
            if py > Ny:
                continue
            pz = p / (px * py)
            if pz < 1 or pz > Nz or (code == "ours" and pz * px > min(Nx, Nz)):
                continue
            cands.append(step(cal, code, p, k, net, v, x_lat, (px, py, pz)))
    return min(cands, key=lambda r: r["T"])


def run(cal, code, v, net, x_lat):
    k_strong = SPEC["projection"]["strong_cells"] / math.prod(BOX["openfoam"])
    out = {"strong": [best(cal, code, p, k_strong, net, v, x_lat) for p in RANKS],
           "weak": [best(cal, code, p, 4 * p, net, v, x_lat) for p in RANKS]}
    for r in out["strong"]:
        r["eff"] = out["strong"][0]["T"] * out["strong"][0]["p"] / (r["T"] * r["p"])
    for r in out["weak"]:
        r["eff"] = out["weak"][0]["T"] / r["T"]
    for kind in out:
        for r in out[kind]:
            r["cost"] = r["p"] * r["T"] / (DT[code] * UT_D)                      # core-s per eddy turnover
            r["cost_per_box"] = r["cost"] / (k_strong if kind == "strong" else 4 * r["p"])
            r["dom"] = max((("compute", r["comp"]), ("latency", r["lat"]), ("bandwidth", r["bw"])), key=lambda t: t[1])[0]
    return out


def main():
    net0 = SPEC["network"]
    X = {c: M.latency_exposure(rec(f"{TAG[c][0]}-stock-long{TAG[c][1]}"), rec(f"{TAG[c][0]}-stock-inj20-long{TAG[c][1]}"))["exposure"]
         for c in BOX}
    CAL_ = {c: calibrate(c) for c in BOX}
    V = {
        "B central": {},
        "C + Bruck/auto a2a": {"a2a": "auto"},
        "D + OF growth": {"a2a": "auto", "k0_growth": True, "nbr_factor": {"openfoam": 2.0}},
        "E what-if: ours on 3D blocks": {"a2a": "auto", "blocks": True},
    }
    L = ["# T-019 projection tables (PROJECTED; network ASSUMED = spec.json unless stated)\n"]
    L.append(f"Latency exposure (measured, O-004, stock np 4, 20 us injected): OpenFOAM {X['openfoam']:.2f}, ours {X['ours']:.2f}.\n")
    L.append("## Calibration (np 4, 1 x 2 x 2, per step and rank, start-up cancelled)\n")
    L.append("| code | size | cells | t_step ms | t_mpi ms | c_cell ns | p2p msgs | p2p kB | face cells y / z | collectives | all-to-alls | a2a kB |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for code, cal in CAL_.items():
        for c in cal["cs"]:
            L.append(f"| {code} | {c['size']} | {c['cells']:.3g} | {1e3 * c['t_step']:.2f} | {1e3 * c['t_mpi']:.2f} | "
                     f"{1e9 * c['c_cell']:.0f} | {c['m0']:.0f} | {c['b0'] / 1e3:.0f} | {c['faces']['y']:.0f} / {c['faces']['z']:.0f} | "
                     f"{c['k0']:.1f} | {c['c0']:.1f} | {c['d0'] / 1e3:.0f} |")
    for code, cal in CAL_.items():
        L.append(f"\n{code}: " + (f"bytes per face cell per step {cal['ay']:.0f}" if cal['ay'] else "halo bytes and messages from the code (ours_halo)")
                 + f"; messages per neighbour per step {cal['msg_per_nbr']:.0f}; collectives fit k0 = {cal['k0_fit'][0]:.0f} + {cal['k0_fit'][1]:.2f} log2 N"
                 + (f"; all-to-all bytes factor f = {cal['a2a_f']:.3f}" if cal["a2a_f"] else ""))
        for c in cal["cs"]:
            if cal["ay"]:
                pred = cal["ay"] * c["faces"]["y"] + cal["az"] * c["faces"]["z"]
            else:
                nb_, sb_, mm_ = ours_halo(c["N"], (1, 2, 2))
                pred = nb_ + sb_
                L.append(f"  - {c['size']}: messages measured {c['m0']:.1f}, model {mm_ + OURS_EXCH * 2:.1f} (incl. 20 to itself); "
                         f"bytes to itself {sb_ / 1e3:.0f} kB of {pred / 1e3:.0f} kB")
            L.append(f"  - {c['size']}: halo bytes measured {c['b0'] / 1e3:.0f} kB, geometric model {pred / 1e3:.0f} kB "
                     f"({100 * (pred / c['b0'] - 1):+.1f} %)")
    L.append("\n## Projection (spec network). Efficiency relative to 1e3 ranks. Cost = core-s per eddy turnover per stock box.\n")
    L.append("| variant | code | kind | p | cells/rank | grid px x py x pz | halo/n | T_step ms | compute | latency | bandwidth | eff | dominant | cost/box |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    res = {}
    for name, v in V.items():
        res[name] = {}
        for code in BOX:
            if name.startswith("E") and code == "openfoam":
                continue
            pr = run(CAL_[code], code, v, net0, X[code])
            res[name][code] = pr
            for kind in ("strong", "weak"):
                for r in pr[kind]:
                    g = r["grid"]
                    L.append(f"| {name} | {code} | {kind} | {r['p']:.0e} | {r['n']:.3g} | {g[0]} x {g[1]} x {g[2]:.0f} | "
                             f"{r['halo_over_n']:.2f} | {1e3 * r['T']:.3g} | {1e3 * r['comp']:.3g} | {1e3 * r['lat']:.3g} | "
                             f"{1e3 * r['bw']:.3g} | {r['eff']:.2f} | {r['dom']} | {r['cost_per_box']:.3g} |")
    L.append("\n## Network balance (no network assumption): bytes sent per rank per step vs compute time\n")
    L.append("Required bandwidth per rank = bytes per step / compute time per step: the injection bandwidth at which communication time "
             "equals compute time (no overlap). Spec network: " f"{net0['node_bandwidth_Bps'] / net0['ranks_per_node'] / 1e6:.0f} MB/s per rank.\n")
    L.append("| variant | code | kind | p | bytes/cell/step (halo + a2a) | compute ns/cell/step | required MB/s per rank |")
    L.append("|---|---|---|---|---|---|---|")
    for name in ("B central", "E what-if: ours on 3D blocks"):
        for code, pr in res[name].items():
            for kind in ("strong", "weak"):
                for r in pr[kind]:
                    L.append(f"| {name} | {code} | {kind} | {r['p']:.0e} | {r['halo_bytes'] / r['n']:.0f} + {(r['bytes'] - r['halo_bytes']) / r['n']:.0f} | "
                             f"{1e9 * r['comp'] / r['n']:.0f} | {r['bytes'] / r['comp'] / 1e6:.0f} |")
    L.append("\n## Sensitivity at 1e5 ranks: efficiency (relative to 1e3) over the network range\n")
    L.append("alpha_p2p 1/2/5 us, alpha_coll 3/10/30 us per log2 stage, node bandwidth 12.5/25 GB/s, ranks per node 48/128.\n")
    L.append("| variant | code | kind | min eff | max eff | at spec | min T_step ms | max T_step ms | dominant (spec) |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    grid = {"alpha_p2p_s": [1e-6, 2e-6, 5e-6], "alpha_coll_s": [3e-6, 10e-6, 30e-6],
            "node_bandwidth_Bps": [12.5e9, 25e9], "ranks_per_node": [48, 128]}
    sens = {}
    for name, v in V.items():
        for code in BOX:
            if name.startswith("E") and code == "openfoam":
                continue
            out = []
            for vals in itertools.product(*grid.values()):
                net = copy.deepcopy(net0)
                net.update(dict(zip(grid, vals)))
                pr = run(CAL_[code], code, v, net, X[code])
                out.append({kind: (pr[kind][-1]["eff"], pr[kind][-1]["T"]) for kind in pr})
            for kind in ("strong", "weak"):
                effs = [o[kind][0] for o in out]
                Ts = [o[kind][1] for o in out]
                base = res[name][code][kind][-1]
                sens[f"{name}|{code}|{kind}"] = (min(effs), max(effs), base["eff"], min(Ts), max(Ts))
                L.append(f"| {name} | {code} | {kind} | {min(effs):.2f} | {max(effs):.2f} | {base['eff']:.2f} | "
                         f"{1e3 * min(Ts):.3g} | {1e3 * max(Ts):.3g} | {base['dom']} |")
    (OUT / "tables.md").write_text("\n".join(L) + "\n")
    (OUT / "projection.json").write_text(json.dumps({
        "network_spec": net0, "latency_exposure": X, "dt": DT,
        "calibration": {c: {k: v for k, v in cal.items()} for c, cal in CAL_.items()},
        "variants": V, "results": res, "sensitivity_1e5": sens}, indent=1, default=str))
    print("\n".join(L))


if __name__ == "__main__":
    main()
