#!/usr/bin/env python3
"""Where does the u'+ error live? compare.py's relative-L2 norm (weights in y/delta), split by y+ band of the DNS points.
Squared contributions per band sum to eps^2. Also the peak and a few sample points."""
import math, sys
from pathlib import Path
sys.path.insert(0, "/home/bespoke/bespoke-solvers/cases/channel395/validate")
import compare as C  # noqa: E402

R = Path("/home/bespoke/bespoke-solvers/results")
ref, _ = C.load_mkm(Path("/home/bespoke/bespoke-solvers/cases/channel395/reference/data"))
runs = {"40x50x60 (t017-z2-w24)": R / "t017/z2-w24/profile.csv", "60x76x90 (o009-v1)": R / "o009/s2-v1/profile.csv"}
extra = sys.argv[1:]
for p in extra:
    runs[Path(p).parent.name] = Path(p)
bands = [(0, 5), (5, 30), (30, 100), (100, 1e9)]
q = "urms+"
for name, path in runs.items():
    meta, d = C.load_profile(path)
    sim, ut, ret, _ = C.wall_units(meta, d)
    ylo, yhi = sim["y"][0], sim["y"][-1]
    idx = [i for i, y in enumerate(ref["y"]) if ylo <= y <= yhi]
    ys = [ref["y"][i] for i in idx]
    w = [0.0] * len(ys)
    for k in range(len(ys) - 1):
        h = ys[k + 1] - ys[k]; w[k] += h / 2; w[k + 1] += h / 2
    r = [ref[q][i] for i in idx]
    s = [C.interp(sim["y"], sim[q], y) for y in ys]
    den = sum(wi * b * b for wi, b in zip(w, r))
    yp = [ref["y+"][i] for i in idx]
    parts = []
    for lo, hi in bands:
        num = sum(wi * (a - b) ** 2 for wi, a, b, y in zip(w, s, r, yp) if lo <= y < hi)
        parts.append(num / den)
    eps = math.sqrt(sum(parts))
    bias = {f"{lo:g}-{hi:g}": sum(wi * (a - b) for wi, a, b, y in zip(w, s, r, yp) if lo <= y < hi) /
            max(1e-30, sum(wi for wi, y in zip(w, yp) if lo <= y < hi)) for lo, hi in bands}
    ip = max(range(len(sim[q])), key=lambda i: sim[q][i])
    print(f"{name}: eps={eps:.4f} Re_tau={ret:.1f} peak {sim[q][ip]:.3f} at y+ {sim['y+'][ip]:.1f}")
    print("   share of eps^2 by y+ band: " + ", ".join(f"[{lo:g},{hi:g}) {100*p/sum(parts):.0f}%" for (lo, hi), p in zip(bands, parts)))
    print("   mean signed error (sim - DNS) by band: " + ", ".join(f"{k}: {v:+.3f}" for k, v in bias.items()))
ipk = max(range(len(ref[q])), key=lambda i: ref[q][i])
print(f"DNS: peak {ref[q][ipk]:.3f} at y+ {ref['y+'][ipk]:.1f}")
