#!/usr/bin/env python3
"""A-036 side tables: every gate per candidate x statistic x normalisation, with compare.py's functions.
own = each code's own u_tau (the gate; must agree with score.py's cards); dns = u_tau fixed to the DNS's (395: Re_tau 392.24; 590: 587.19),
SECONDARY, NOT CLAIMED (Aniruddh's middle path). bar(norm) = pimpleFoam 40x50x30 (o007-of-consistent) eps in that normalisation + 0.01;
B.1 eps + 2 sigma <= bar; B.3b(a) eps_ref - eps_base <= 2 sqrt(s_b^2 + s_r^2); (b) refined passes the bar; 590 passes the (395) bar.
usage (repo root): python3 results/a036/eval_a036_secondary.py <run dir> [--dry]"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, "cases/channel395/validate")
import compare as C  # noqa: E402
RUN = Path(sys.argv[1]); DRY = "--dry" in sys.argv
REF = {395: (C.load_mkm(Path("cases/channel395/reference/data"))[0], 392.24),
       590: (C.load_mkm(Path("cases/channel395/reference/data-590"))[0], 587.19)}
Q = C.QUANTS
def ev(d, stem, re, norm):
    f = [d / f"{stem}{s}.csv" for s in ("", "_h1", "_h2")]
    if not all(x.exists() for x in f):
        if not DRY: sys.exit(f"missing {f}")
        f = [d / f"profile{s}.csv" for s in ("", "_h1", "_h2")]
    ref, red = REF[re]
    meta, prof = C.load_profile(f[0]); hm1, h1 = C.load_profile(f[1]); hm2, h2 = C.load_profile(f[2])
    uto = red * C.mnum(meta, "nu") / C.mnum(meta, "delta", 1.0) if norm == "dns" else None
    sim, ut, ret, _ = C.wall_units(meta, prof, ut_override=uto)
    e = C.errors(ref, sim)
    s = C.half_spread(ref, C.wall_units(hm1, h1, ut_override=ut)[0], C.wall_units(hm2, h2, ut_override=ut)[0])
    win = C.avg_window(meta, C.wall_units(meta, prof)[1], C.mnum(meta, "delta", 1.0))
    return {"eps": {q: e[q] for q in Q}, "sigma": {q: s[q] for q in Q}, "Re_tau_own": C.wall_units(meta, prof)[2], "window": win}
OF = Path("results/o007/consistent-prof")
res = {}; L = []
for norm in ("own", "dns"):
    of = ev(OF, "profile", 395, norm); bar = {q: of["eps"][q] + 0.01 for q in Q}
    for c in ("C1",):   # A-036 v7 stage 1: the confirmation realisation of C1 only
        for stat, stem in (("face", "profile_face"), ("centre", "profile")):
            b = ev(RUN / f"{c}-395b", stem, 395, norm); r = ev(RUN / f"{c}-395r", stem, 395, norm); h = ev(RUN / f"{c}-590", stem, 590, norm)
            g = {"B1": {q: b["eps"][q] + 2 * b["sigma"][q] <= bar[q] for q in Q},
                 "B3b_a": {q: [r["eps"][q] - b["eps"][q], 2 * math.hypot(b["sigma"][q], r["sigma"][q])] for q in Q},
                 "B3b_b": {q: r["eps"][q] + 2 * r["sigma"][q] <= bar[q] for q in Q},
                 "h590": {q: h["eps"][q] + 2 * h["sigma"][q] <= bar[q] for q in Q}}
            res[f"{norm}|{c}|{stat}"] = {"bar": bar, "base": b, "refined": r, "h590": h, "gates": g}
            ok = all(g["B1"].values()) and all(d <= t for d, t in g["B3b_a"].values()) and all(g["B3b_b"].values()) and all(g["h590"].values())
            L += [f"\n### {c}, {stat} statistic, {norm} u_tau{' (the gate)' if norm == 'own' and stat == 'face' else ' (side by side)' if norm == 'own' else ' (SECONDARY, not claimed)'}: "
                  f"{'ALL PASS' if ok else 'FAILS'}",
                  f"Re_tau own: base {b['Re_tau_own']:.1f}, refined {r['Re_tau_own']:.1f}, 590 {h['Re_tau_own']:.1f}; windows (eddy turnovers) "
                  f"{b['window']:.1f} / {r['window']:.1f} / {h['window']:.1f}", "",
                  "| q | bar | base ε (σ) B.1 | refined ε (σ) | B.3b(a) Δ / tol | B.3b(b) | 590 ε (σ) |", "|---|---|---|---|---|---|---|"]
            for q in Q:
                d, t = g["B3b_a"][q]
                L.append(f"| {q} | {bar[q]:.4f} | {b['eps'][q]:.4f} ({b['sigma'][q]:.4f}) {'pass' if g['B1'][q] else '**FAIL**'} | "
                         f"{r['eps'][q]:.4f} ({r['sigma'][q]:.4f}) | {d:+.4f} / {t:.4f} {'pass' if d <= t else '**FAIL**'} | "
                         f"{'pass' if g['B3b_b'][q] else '**FAIL**'} | {h['eps'][q]:.4f} ({h['sigma'][q]:.4f}) {'pass' if g['h590'][q] else '**FAIL**'} |")
out = RUN / ("eval-dry" if DRY else "eval"); out.mkdir(exist_ok=True)
json.dump(res, open(out / "secondary.json", "w"), indent=1); (out / "tables.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
