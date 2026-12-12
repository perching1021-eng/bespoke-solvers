#!/usr/bin/env python3
"""Resolution policy in wall units: derive the grid and bulk velocity for any Re_tau from the 395 grid (O-001, ADR-0007 B3).

The hold-out grids (Re_tau 590, 180) are *derived* by this fixed rule, never tuned:
  - Box in units of delta: Lx = 4, Ly = 2, Lz = 2 (the tutorial's), at every Re_tau.
  - Wall units use the nominal Re_tau (180, 395, 590), as compare.py, spec.json and score.py do (ADR-0003).
  - x, z: the 395 grid's Delta x+ and Delta z+ are kept; n = Re_tau * L / Delta+, rounded to the nearest 2^a 3^b 5^c (FFT sizes).
  - y: two halves with blockMesh's geometric grading, last/first cell ratio R = 10.7028 at every Re_tau (grid.y_ratio is not an
    allowed hold-out key in bench/eval/spec.json). The 395 grid's first-cell height in wall units is kept; with R fixed that also keeps
    the centre cell's height in wall units. Cells per half = the nearest integer to the exact solution.
  - Bulk velocity (held by the flow-rate forcing): the DNS's own, U_b = U_b+ * Re_tau(DNS) * nu / delta, with U_b+ the integral of the
    DNS mean profile. (The 395 tutorial's 0.1335 is 3.0 % below the 395 DNS's 0.13764; it stays, being the baseline case.)

    python3 grid_policy.py                       # table for 180/395/590 with the stock and the 2x-z 395 grids as the source
    python3 grid_policy.py --re 590 --nz395 60   # one grid; prints the make_grid.py and --set lines
    python3 grid_policy.py --self-test           # the 395 grids follow from the policy; the DNS bulk Re match MKM's
Stdlib only.
"""
import argparse
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = {180: HERE / "reference" / "data-180" / "chan180.means", 395: HERE / "reference" / "data" / "chan395.means",
       590: HERE / "reference" / "data-590" / "chan590.means"}
LX, LY, LZ = 4.0, 2.0, 2.0          # delta = 1
R = 10.7028                          # last/first cell ratio per half (blockMesh simpleGrading of the tutorial)
NU = 2e-5                            # the tutorial's viscosity; kept at every Re_tau (Ubulk carries the Reynolds number)
BASE = {"nx": 40, "nhalf": 25}       # the 395 grid in x and y; nz is the choice (30 stock, 60 = A-008's 2x z)


def first_cell(n, ratio=R):
    """Height of the first (wall) cell of a half of height 1 with n cells, last/first = ratio (n may be real)."""
    lam = ratio ** (1.0 / (n - 1.0))
    return (lam - 1.0) / (lam ** n - 1.0)


def smooth5(x):
    """Nearest integer >= 2 whose only prime factors are 2, 3, 5 (ties go up)."""
    def ok(k):
        for p in (2, 3, 5):
            while k % p == 0:
                k //= p
        return k == 1
    best = None
    for k in range(max(2, int(x) - 20), int(x) + 21):
        if ok(k) and (best is None or abs(k - x) < abs(best - x) or (abs(k - x) == abs(best - x) and k > best)):
            best = k
    return best


def solve_nhalf(target_h1):
    lo, hi = 2.0, 5000.0                 # first_cell decreases with n
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if first_cell(mid) > target_h1:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def dns_bulk(re_nominal):
    txt = REF[re_nominal].read_text()
    ret = float(re.search(r"Re_tau = ([\d.]+)", txt).group(1))
    rows = [list(map(float, l.split())) for l in txt.splitlines() if l.strip() and not l.lstrip().startswith(("#", "%"))]
    y, u = [r[0] for r in rows], [r[2] for r in rows]
    ubp = sum(0.5 * (u[i] + u[i + 1]) * (y[i + 1] - y[i]) for i in range(len(y) - 1)) / (y[-1] - y[0])
    return ret, ubp, ubp * ret * NU


def policy(re_tau, nz395):
    dxp, dzp = 395 * LX / BASE["nx"], 395 * LZ / nz395
    dywp = 395 * first_cell(BASE["nhalf"])                  # first-cell height in wall units
    nx, nz = smooth5(re_tau * LX / dxp), smooth5(re_tau * LZ / dzp)
    nh_exact = solve_nhalf(dywp / re_tau)
    nh = round(nh_exact)
    h1 = first_cell(nh)
    return {"re": re_tau, "nx": nx, "ny": 2 * nh, "nz": nz, "cells": nx * 2 * nh * nz, "nhalf_exact": nh_exact,
            "dx+": re_tau * LX / nx, "dz+": re_tau * LZ / nz, "dyw+": re_tau * h1, "yc1+": 0.5 * re_tau * h1,
            "dyc+": re_tau * h1 * R, "target": {"dx+": dxp, "dz+": dzp, "dyw+": dywp}}


def show(g, ub=None):
    s = (f"Re_tau {g['re']:>4}: {g['nx']:>3} x {g['ny']:>3} x {g['nz']:>3} = {g['cells']:>9,} cells | dx+ {g['dx+']:5.1f}  "
         f"dz+ {g['dz+']:5.1f}  first cell dy+ {g['dyw+']:4.2f} (centre y+ {g['yc1+']:4.2f})  centre dy+ {g['dyc+']:5.1f} | "
         f"cells/half {g['nhalf_exact']:.2f} -> {g['ny'] // 2}")
    if ub and g["re"] == 395:
        s += f" | Ubulk 0.1335 (the tutorial's; the DNS's would be {ub[2]:.5f}, Re_tau {ub[0]}, Ub+ {ub[1]:.3f})"
    elif ub:
        s += f" | Ubulk {ub[2]:.5f} (DNS Re_tau {ub[0]}, Ub+ {ub[1]:.3f})"
    return s


def self_test():
    fails = []
    def check(ok, what):
        print(("ok   " if ok else "FAIL ") + what)
        if not ok:
            fails.append(what)
    for nz in (30, 60):
        g = policy(395, nz)
        check((g["nx"], g["ny"], g["nz"]) == (40, 50, nz), f"395 grid with nz {nz} follows from the policy: {g['nx']}x{g['ny']}x{g['nz']}")
        check(abs(g["nhalf_exact"] - 25) < 1e-6, f"395: cells per half solve to exactly 25 ({g['nhalf_exact']:.9f})")
    for k, mkm in ((180, 5600), (395, 13750), (590, 21950)):  # MKM (1999) bulk Reynolds numbers 2 delta U_b / nu, 2-3 digits
        ret, ubp, ub = dns_bulk(k)
        reb = 2 * ub / NU
        check(abs(reb / mkm - 1) < 0.01, f"{k}: DNS bulk Re_b {reb:.0f} matches MKM's ~{mkm} within 1 %")
    check(smooth5(44.8) == 45 and smooth5(13.7) == 15 and smooth5(59.7) == 60, "smooth5 rounding")
    print("SELF-TEST " + ("FAILED" if fails else "PASSED"))
    return 1 if fails else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--re", type=int, choices=(180, 395, 590))
    ap.add_argument("--nz395", type=int, default=30, help="nz of the 395 grid the policy is taken from (30 stock, 60 = 2x z)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.re:
        g, ub = policy(a.re, a.nz395), dns_bulk(a.re)
        print(show(g, ub))
        print(f"python3 solvers/channel395/tools/make_grid.py --nx {g['nx']} --ny {g['ny']} --nz {g['nz']} --ratio {R} -o grid-{a.re}.dat")
        ubulk = 0.1335 if a.re == 395 else round(ub[2], 5)
        print(f"--set case.Ubulk={ubulk} --set case.re_tau_target={a.re}")
        return 0
    for nz in (30, 60):
        t = policy(395, nz)["target"]
        print(f"\nfrom the 395 grid 40x50x{nz}: dx+ {t['dx+']:.1f}, dz+ {t['dz+']:.1f}, first cell dy+ {t['dyw+']:.2f}, R {R}")
        for k in (180, 395, 590):
            print(show(policy(k, nz), dns_bulk(k)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
