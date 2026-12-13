"""O-019 secondary analysis (Aniruddh's 'middle path', 2026-12-13): SECONDARY, POST-HOC, NOT CLAIMED.
For every record given: eps and sigma (halves) of the five profile quantities in two normalisations, using compare.py's own functions with
the normalisation as a parameter (no change to compare.py or the spec):
  own  - each code's own u_tau (the gate, ADR-0003 / spec B.1);
  dns  - y+ and the fluctuations scaled with the DNS u_tau (Re_tau 392.24 = MKM's), i.e. ut_override = 392.24 nu / delta.
Then, in each normalisation: B.1 for each of our runs against the bar recomputed from pimpleFoam's 40x50x30 errors in that normalisation
(bar = eps_OF + 0.01, pass iff eps + 2 sigma <= bar; Re_tau is not part of this table), and B.3b(a) for the refinement pairs with records
(eps_ref - eps_base <= 2 sqrt(sigma_ref^2 + sigma_base^2)).
usage: secondary.py <compare.py dir> <MKM refdir> <runs dir> <out.json>"""
import json, math, sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import compare as C  # noqa: E402

refdir, runs, out = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
ref, re_ref = C.load_mkm(refdir)
RE_DNS = 392.24
P = "2026-12-1"
RUNS = {  # label -> record (all registered)
    "OF 40x50x30": "2026-12-11-aniruddh-o007-of-consistent",
    "OF 40x50x60": "2026-12-12-aniruddh-a011-of-40x50x60",
    "OF 60x76x45": "2026-12-12-aniruddh-a011-of-60x76x45",
    "OF 60x76x90": "2026-12-12-aniruddh-a011-of-60x76x90",
    "ours 40x50x30": "2026-12-11-aniruddh-t017-stock-cfl10",
    "ours 40x50x60": "2026-12-12-aniruddh-t017-z2-w24",
    "ours 60x76x90 (v1)": "2026-12-12-aniruddh-o009-ours-60x76x90-v1",
    "ours 60x76x90 (v4 gate)": "2026-12-13-aniruddh-a025-v4-acc-60x76x90-lab-12900k-2",
    "ours 90x114x135 (v4 gate)": "2026-12-13-aniruddh-a025-v4-ref2-90x114x135-lab-12900k-2",
}
PAIRS = [("OF 40x50x30", "OF 60x76x45"), ("OF 40x50x60", "OF 60x76x90"),
         ("ours 40x50x60", "ours 60x76x90 (v1)"), ("ours 60x76x90 (v4 gate)", "ours 90x114x135 (v4 gate)")]
Q = C.QUANTS


def evaluate(rec, norm):
    d = runs / rec
    meta, prof = C.load_profile(d / "profile.csv")
    hm1, hd1 = C.load_profile(d / "profile_h1.csv")
    hm2, hd2 = C.load_profile(d / "profile_h2.csv")
    uto = RE_DNS * C.mnum(meta, "nu") / C.mnum(meta, "delta", 1.0) if norm == "dns" else None
    sim, ut, ret, _ = C.wall_units(meta, prof, ut_override=uto)
    e = C.errors(ref, sim)
    s = C.half_spread(ref, C.wall_units(hm1, hd1, ut_override=ut)[0], C.wall_units(hm2, hd2, ut_override=ut)[0])
    own_ret = C.wall_units(meta, prof)[2]
    return {"eps": {q: e[q] for q in Q}, "sigma": {q: s[q] for q in Q}, "Re_tau_own": own_ret}


res = {n: {lab: evaluate(rec, n) for lab, rec in RUNS.items()} for n in ("own", "dns")}
report = {"note": "SECONDARY, POST-HOC, NOT CLAIMED (O-019 middle path). The gate is 'own'.", "runs": RUNS, "pairs": PAIRS}
for n in ("own", "dns"):
    r = res[n]
    bar = {q: r["OF 40x50x30"]["eps"][q] + 0.01 for q in Q}
    b1 = {lab: {q: r[lab]["eps"][q] + 2 * r[lab]["sigma"][q] <= bar[q] for q in Q} for lab in r if lab.startswith("ours")}
    b3 = {}
    for a, b in PAIRS:
        b3[f"{a} -> {b}"] = {q: (r[b]["eps"][q] - r[a]["eps"][q], 2 * math.hypot(r[a]["sigma"][q], r[b]["sigma"][q])) for q in Q}
    report[n] = {"eps_sigma": r, "bar": bar, "B1": b1, "B3b_a": b3}

    print(f"\n## normalisation: {n}{' (the gate)' if n == 'own' else ' (secondary, not claimed)'}\n")
    print("| run | Re_tau (own) | " + " | ".join(Q) + " |\n|---|---|" + "---|" * len(Q))
    print("| **bar** (OF 40x50x30 + 0.01) | | " + " | ".join(f"{bar[q]:.4f}" for q in Q) + " |")
    for lab, x in r.items():
        cells = []
        for q in Q:
            c = f"{x['eps'][q]:.4f} ({x['sigma'][q]:.4f})"
            if lab in b1 and not b1[lab][q]:
                c = f"**{c} FAIL**"
            cells.append(c)
        print(f"| {lab} | {x['Re_tau_own']:.1f} | " + " | ".join(cells) + " |")
    print("\nB.1 (eps + 2 sigma <= bar), ours: " + "; ".join(
        f"{lab}: {'pass' if all(v.values()) else 'FAIL ' + ','.join(q for q, ok in v.items() if not ok)}" for lab, v in b1.items()))
    print("\nB.3b(a) refinement pairs (change, 2 sigma_comb; FAIL if change > 2 sigma_comb):")
    for k, v in b3.items():
        fails = [q for q, (dd, t) in v.items() if dd > t]
        print(f"- {k}: " + ", ".join(f"{q} {dd:+.4f}/{t:.4f}" for q, (dd, t) in v.items()) + f" -> {'pass' if not fails else 'FAIL ' + ','.join(fails)}")

json.dump(report, open(out, "w"), indent=1, default=float)
