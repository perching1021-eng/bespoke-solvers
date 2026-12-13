"""O-019 step 1: facts table from existing run records (no new runs).
For each record with profile.csv + halves: eps and sigma per quantity with the run's own u_tau (as the gate does), Re_tau, and eps with
u_tau fixed to the DNS value (Re_tau 392.24, i.e. fluctuations measured against the bulk-driven nominal scale), plus the mean signed
error of u'+ and w'+ by y+ band. usage: facts.py <compare.py dir> <MKM refdir> <runs dir> <out.json> label=record ..."""
import json, sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import compare as C  # noqa: E402

refdir, runs, out = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
ref, re_ref = C.load_mkm(refdir)
BANDS = [(0, 5), (5, 30), (30, 100), (100, 1e9)]


def band_err(ref, sim, q):
    res = []
    for lo, hi in BANDS:
        e = [C.interp(sim["y"], sim[q], y) - ref[q][i] for i, y in enumerate(ref["y"])
             if sim["y"][0] <= y <= sim["y"][-1] and lo <= ref["y+"][i] < hi]
        res.append(sum(e) / len(e) if e else float("nan"))
    return res


table = {}
for arg in sys.argv[5:]:
    label, rec = arg.split("=", 1)
    d = runs / rec
    meta, prof = C.load_profile(d / "profile.csv")
    hm1, hd1 = C.load_profile(d / "profile_h1.csv")
    hm2, hd2 = C.load_profile(d / "profile_h2.csv")
    row = {"record": rec, "solver": meta.get("solver", "")[:70]}
    nu, delta = C.mnum(meta, "nu"), C.mnum(meta, "delta", 1.0)
    for mode, uto in (("own", None), ("dns", 392.24 * C.mnum(meta, "nu") / C.mnum(meta, "delta", 1.0))):
        sim, ut, ret, _ = C.wall_units(meta, prof, ut_override=uto)
        e = C.errors(ref, sim)
        hs = [C.wall_units(hm1, hd1, ut_override=ut)[0], C.wall_units(hm2, hd2, ut_override=ut)[0]]
        s = C.half_spread(ref, hs[0], hs[1])
        row[mode] = {q: [round(e[q], 4), round(s[q], 4)] for q in C.QUANTS}
        if mode == "own":
            row["Re_tau"] = round(ret, 1)
            row["bands_urms+"] = [round(x, 3) for x in band_err(ref, sim, "urms+")]
            row["bands_wrms+"] = [round(x, 3) for x in band_err(ref, sim, "wrms+")]
            row["peak_urms+"] = [round(max(sim["urms+"]), 3), round(sim["y+"][sim["urms+"].index(max(sim["urms+"]))], 1)]
    table[label] = row

json.dump(table, open(out, "w"), indent=1)
qs = C.QUANTS
print("| run | Re_tau | " + " | ".join(qs) + " |")
print("|---|---|" + "---|" * len(qs))
for label, r in table.items():
    print(f"| {label} | {r['Re_tau']} | " + " | ".join(f"{r['own'][q][0]:.4f} ({r['own'][q][1]:.4f})" for q in qs) + " |")
print("\nwith u_tau fixed to the DNS Re_tau (392.24):")
for label, r in table.items():
    print(f"| {label} | " + " | ".join(f"{r['dns'][q][0]:.4f}" for q in qs) + " |")
print("\nmean signed error by y+ band [0,5) [5,30) [30,100) [100,inf), own u_tau; u'+ peak (value, y+):")
for label, r in table.items():
    print(f"{label:>22}  u'+ {r['bands_urms+']}  w'+ {r['bands_wrms+']}  peak {r['peak_urms+']}")
