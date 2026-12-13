"""O-019 exploratory 60x76x45 (job 349): B.1 for 60x76x45 and B.3b(a) for 40x50x30 -> 60x76x45, in both normalisations (own u_tau = the
gate; DNS u_tau = secondary, not claimed) and both statistics (centre = profile.csv; face = profile_face.csv, u and w at their faces; this
build predates v's face statistic). Every combination reported; none is a gate result.
usage: x45eval.py <compare.py dir> <MKM refdir> <runs dir> <o019run dir> <o019x45 dir> <out.json>"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import compare as C  # noqa: E402
ref, _ = C.load_mkm(Path(sys.argv[2]))
runs, o19, x45 = Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
Q = C.QUANTS
def ev(d, stem, norm):
    meta, prof = C.load_profile(d / f"{stem}.csv")
    h1m, h1 = C.load_profile(d / f"{stem}_h1.csv")
    h2m, h2 = C.load_profile(d / f"{stem}_h2.csv")
    uto = 392.24 * C.mnum(meta, "nu") / C.mnum(meta, "delta", 1.0) if norm == "dns" else None
    sim, ut, _, _ = C.wall_units(meta, prof, ut_override=uto)
    e = C.errors(ref, sim)
    s = C.half_spread(ref, C.wall_units(h1m, h1, ut_override=ut)[0], C.wall_units(h2m, h2, ut_override=ut)[0])
    return {"eps": e, "sigma": s, "Re_tau": C.wall_units(meta, prof)[2]}
OF = runs / "2026-12-11-aniruddh-o007-of-consistent"
T17 = runs / "2026-12-11-aniruddh-t017-stock-cfl10"
out = {}
for norm in ("own", "dns"):
    of = ev(OF, "profile", norm)
    bar = {q: of["eps"][q] + 0.01 for q in Q}
    for stat, stem in (("centre", "profile"), ("face", "profile_face")):
        r = ev(x45 / "x45", stem, norm)
        bases = {"R3-stock (same build)": ev(o19 / "R3-stock", stem, norm)}
        if stat == "centre":
            bases["t017-stock-cfl10"] = ev(T17, "profile", norm)
        b1 = {q: r["eps"][q] + 2 * r["sigma"][q] <= bar[q] for q in Q}
        print(f"\n## {norm} u_tau, {stat} statistic{'' if norm == 'own' else ' (secondary, not claimed)'}  (60x76x45 Re_tau {r['Re_tau']:.1f})")
        print("| | " + " | ".join(Q) + " |\n|---|" + "---|" * len(Q))
        print("| bar | " + " | ".join(f"{bar[q]:.4f}" for q in Q) + " |")
        print("| 60x76x45 | " + " | ".join(f"{r['eps'][q]:.4f} ({r['sigma'][q]:.4f}){'' if b1[q] else ' FAIL'}" for q in Q) + " |")
        res = {"x45": r, "bar": bar, "B1": b1, "pairs": {}}
        for bn, b in bases.items():
            print(f"| base {bn} | " + " | ".join(f"{b['eps'][q]:.4f} ({b['sigma'][q]:.4f})" for q in Q) + " |")
            pr = {q: (r["eps"][q] - b["eps"][q], 2 * math.hypot(r["sigma"][q], b["sigma"][q])) for q in Q}
            fails = [q for q, (d, t) in pr.items() if d > t]
            print(f"| B.3b(a) {bn} -> 60x76x45 | " + " | ".join(f"{d:+.4f} / {t:.4f}{' FAIL' if d > t else ''}" for d, t in pr.values()) + " |")
            res["pairs"][bn] = {"diff_tol": pr, "pass": not fails}
        out[f"{norm}-{stat}"] = res
json.dump(out, open(sys.argv[6], "w"), indent=1, default=float)
