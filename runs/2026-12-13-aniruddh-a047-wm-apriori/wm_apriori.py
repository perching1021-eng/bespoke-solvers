#!/usr/bin/env python3
"""A-047 (analysis only): do the gates tolerate an unresolved wall layer? Recompute each gate epsilon (compare.py's errors(), own u_tau)
for existing profiles with the y+ < YB band replaced by (a) the MKM DNS (a perfect wall model) and (b) a log-law U+ with zero fluctuations
(a crude wall model). Also (c) the band's share of each epsilon^2 in the unmodified profile. Bars = pimpleFoam eps + 0.01 (o007).
Usage (repo root, laptop): python3 -I results/a047/wm_apriori.py <profile_face.csv> [...]"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "cases/channel395/validate"))
import compare as C
REF, _ = C.load_mkm(Path("cases/channel395/reference/data"))
BAR = {"U+": 0.1150, "urms+": 0.1888, "vrms+": 0.1961, "wrms+": 0.1447, "uv+": 0.0823}
Q = list(BAR)
def ref_at(q, y):
    return C.interp(REF["y"], REF[q], y)
def replaced(sim, yb, mode):
    s = {k: list(v) for k, v in sim.items()}
    for i, yp in enumerate(sim["y+"]):
        if yp >= yb: continue
        y = sim["y"][i]
        for q in Q:
            if mode == "dns": s[q][i] = ref_at(q, y)
            elif mode == "loglaw": s[q][i] = (math.log(max(yp, 1e-9)) / 0.41 + 5.2) if q == "U+" else 0.0
    return s
def band_share(sim, yb):
    ylo, yhi = sim["y"][0], sim["y"][-1]
    idx = [i for i, y in enumerate(REF["y"]) if ylo <= y <= yhi]; ys = [REF["y"][i] for i in idx]
    w = [0.0] * len(ys)
    for k in range(len(ys) - 1):
        h = ys[k + 1] - ys[k]; w[k] += h / 2; w[k + 1] += h / 2
    out = {}
    for q in Q:
        r = [REF[q][i] for i in idx]; s = [C.interp(sim["y"], sim[q], y) for y in ys]
        tot = sum(wi * (a - b) ** 2 for wi, a, b in zip(w, s, r))
        ypl = [REF["y+"][i] for i in idx]
        band = sum(wi * (a - b) ** 2 for wi, a, b, yp in zip(w, s, r, ypl) if yp < yb)
        out[q] = band / tot if tot > 0 else float("nan")
    return out
for f in sys.argv[1:]:
    meta, d = C.load_profile(Path(f)); sim, ut, ret, _ = C.wall_units(meta, d)
    print(f"== {f} (Re_tau {ret:.1f})")
    base = C.errors(REF, sim)
    for yb in (30.0, 50.0):
        dn = C.errors(REF, replaced(sim, yb, "dns")); ll = C.errors(REF, replaced(sim, yb, "loglaw")); sh = band_share(sim, yb)
        print(f"  band y+ < {yb:.0f}:  q       eps     eps(DNS band)  eps(log law, u'=0)  bar     band share of eps^2")
        for q in Q:
            print(f"  {'':18}{q:7} {base[q]:.4f}  {dn[q]:.4f}         {ll[q]:.4f}{' > bar' if ll[q] > BAR[q] else '      '}      {BAR[q]:.4f}  {sh[q]:.2f}")
