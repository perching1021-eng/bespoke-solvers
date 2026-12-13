"""O-019 job 348: eps (sigma) per run for profile.csv (centre-averaged, as the gate) and profile_face.csv (face variances), own u_tau,
plus Re_tau, window (eddy turnovers) and mean signed u'+ / w'+ errors by y+ band, with compare.py's functions.
usage: eval348.py <compare.py dir> <MKM refdir> <o019run dir> <out.json>"""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import compare as C  # noqa: E402
ref, _ = C.load_mkm(Path(sys.argv[2]))
run = Path(sys.argv[3])
BANDS = [(0, 5), (5, 30), (30, 100), (100, 1e9)]
def bands(sim, q):
    out = []
    for lo, hi in BANDS:
        e = [C.interp(sim["y"], sim[q], y) - ref[q][i] for i, y in enumerate(ref["y"]) if sim["y"][0] <= y <= sim["y"][-1] and lo <= ref["y+"][i] < hi]
        out.append(round(sum(e) / len(e), 3) if e else None)
    return out
res = {}
for tag in ["R3-stock", "R7-cw02", "R6-cw05", "R2-z2", "R4-ctl", "R5-big", "R1-acc"]:
    d = run / tag
    for kind, stem in (("centre", "profile"), ("face", "profile_face")):
        meta, prof = C.load_profile(d / f"{stem}.csv")
        h1m, h1 = C.load_profile(d / f"{stem}_h1.csv")
        h2m, h2 = C.load_profile(d / f"{stem}_h2.csv")
        sim, ut, ret, _ = C.wall_units(meta, prof)
        e = C.errors(ref, sim)
        s = C.half_spread(ref, C.wall_units(h1m, h1, ut_override=ut)[0], C.wall_units(h2m, h2, ut_override=ut)[0])
        res.setdefault(tag, {})[kind] = {"eps": {q: round(e[q], 4) for q in C.QUANTS}, "sigma": {q: round(s[q], 4) for q in C.QUANTS},
            "Re_tau": round(ret, 1), "window": round(C.avg_window(meta, ut, C.mnum(meta, "delta", 1.0)) or 0, 1),
            "bands_u": bands(sim, "urms+"), "bands_w": bands(sim, "wrms+")}
json.dump(res, open(sys.argv[4], "w"), indent=1)
qs = C.QUANTS
print("| run | stat | Re_tau | window | " + " | ".join(qs) + " |")
for tag, r in res.items():
    for kind in ("centre", "face"):
        x = r[kind]
        print(f"| {tag} | {kind} | {x['Re_tau']} | {x['window']} | " + " | ".join(f"{x['eps'][q]:.4f} ({x['sigma'][q]:.4f})" for q in qs) + " |")
print("\nbands [0,5) [5,30) [30,100) [100,inf) mean signed error:")
for tag, r in res.items():
    for kind in ("centre", "face"):
        print(f"{tag:9} {kind:6} u'+ {r[kind]['bands_u']}  w'+ {r[kind]['bands_w']}")
