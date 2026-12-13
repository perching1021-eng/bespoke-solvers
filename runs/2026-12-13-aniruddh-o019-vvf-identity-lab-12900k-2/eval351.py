"""O-019 job 351 (H1 restated with VVF, #112 follow-up ii): eps (sigma) per run for profile.csv (centre, the gate's statistic) and
profile_face.csv (u, v, w each at its own faces: VVF), own u_tau, with compare.py's functions; B.1 against the 395 bar (OF 40x50x30
eps + 0.01, from compare.py on o007-of-consistent as in the scorecards) and B.3b(a) for R2-z2 (40x50x60) -> R1-acc (60x76x90).
Also the job-348 face numbers (v centred) for the side-by-side.
usage: eval351.py <compare.py dir> <MKM refdir> <o019vvf dir> <o019run dir> <OF profile dir> <out.json>"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import compare as C  # noqa: E402
ref, _ = C.load_mkm(Path(sys.argv[2]))
new, old, ofd = Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
def ev(d, stem):
    meta, prof = C.load_profile(d / f"{stem}.csv")
    h1m, h1 = C.load_profile(d / f"{stem}_h1.csv"); h2m, h2 = C.load_profile(d / f"{stem}_h2.csv")
    sim, ut, ret, _ = C.wall_units(meta, prof)
    e = C.errors(ref, sim)
    s = C.half_spread(ref, C.wall_units(h1m, h1, ut_override=ut)[0], C.wall_units(h2m, h2, ut_override=ut)[0])
    return {"eps": {q: e[q] for q in C.QUANTS}, "sigma": {q: s[q] for q in C.QUANTS}, "Re_tau": ret}
of = ev(ofd, "profile")
bar = {q: of["eps"][q] + 0.01 for q in C.QUANTS}
res = {"bar": bar, "runs": {}}
for tag in ["R3-stock", "R2-z2", "R4-ctl", "R1-acc"]:
    r = res["runs"][tag] = {"centre": ev(new / tag, "profile"), "face_vvf": ev(new / tag, "profile_face"),
                            "face_348_v_centred": ev(old / tag, "profile_face")}
    for k in list(r):
        r[k]["B1"] = {q: r[k]["eps"][q] + 2 * r[k]["sigma"][q] <= bar[q] for q in C.QUANTS}
res["B3b_a_R2_to_R1"] = {}
for k in ("centre", "face_vvf", "face_348_v_centred"):
    b, f = res["runs"]["R2-z2"][k], res["runs"]["R1-acc"][k]
    res["B3b_a_R2_to_R1"][k] = {q: {"diff": f["eps"][q] - b["eps"][q], "tol": 2 * math.hypot(f["sigma"][q], b["sigma"][q]),
                                    "pass": f["eps"][q] - b["eps"][q] <= 2 * math.hypot(f["sigma"][q], b["sigma"][q])} for q in C.QUANTS}
json.dump(res, open(sys.argv[6], "w"), indent=1)
qs = C.QUANTS
print("| run | statistic | Re_tau | " + " | ".join(qs) + " |\n|---|---|---|" + "---|" * len(qs))
print("| bar | | | " + " | ".join(f"{bar[q]:.4f}" for q in qs) + " |")
for tag, r in res["runs"].items():
    for k, x in r.items():
        print(f"| {tag} | {k} | {x['Re_tau']:.1f} | " + " | ".join(f"{x['eps'][q]:.4f} ({x['sigma'][q]:.4f}){'' if x['B1'][q] else ' FAIL'}" for q in qs) + " |")
print("\nB.3b(a) R2-z2 (40x50x60) -> R1-acc (60x76x90): diff / tol")
for k, x in res["B3b_a_R2_to_R1"].items():
    print(f"{k:20} " + "  ".join(f"{q} {x[q]['diff']:+.4f}/{x[q]['tol']:.4f}{'' if x[q]['pass'] else ' FAIL'}" for q in qs))
