#!/usr/bin/env python3
"""O-020 (pre-registered): candidate <TAG> (D1: 60x50x48 / 90x76x72; D0: 50x50x48 / 75x76x72), 3 realisations, B.1 + B.3b per
realisation through bench/score.py unchanged (eval_c1real.py's method: compare.py vs pimpleFoam o007, face = judging, centre side by
side; no 590 hold-out, so the card's holdout line is INCOMPLETE by construction and only the B.1 / B.3b lines are read). Then the
pre-registered diagnostics: between-realisation sd of eps (base, refined) per quantity, per-run tolerance 2 sqrt(sb^2 + sr^2), mean-change
tolerance 2 sqrt((sb^2 + sr^2)/3), the same with C1's 5-realisation sds (u'+ 0.0026 / 0.0063) as a reference, and the cancellation
verdict on the pooled face u'+ change m: removed (m <= 0); reduced (0 < m < +0.0107 and m <= mean tolerance); not removed otherwise.
Usage (repo root, laptop analysis): python3 results/o020/eval_o020.py <TAG> <dir holding the realisation dirs> <realisation dir names...>"""
import json, re, statistics as st, subprocess, sys
from pathlib import Path
ROOT = Path.cwd(); CMP = ROOT / "cases/channel395/validate/compare.py"; OF = ROOT / "results/o007/consistent-prof"
TAG, D, REAL = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
Q = ("U+", "urms+", "vrms+", "wrms+", "uv+")
def files(d, stat):
    stem = "profile_face" if stat == "face" else "profile"
    f = [d / f"{stem}{s}.csv" for s in ("", "_h1", "_h2")]
    if not all(x.exists() for x in f): sys.exit(f"missing {stat} files in {d}")
    return f
def compare(out, sims, halves):
    cmd = [sys.executable, str(CMP), "--out", str(out)]
    for lab, f in sims: cmd += ["--sim", str(f), "--label", lab]
    for lab, (h1, h2) in halves: cmd += ["--halves", lab, str(h1), str(h2)]
    out.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    (out / "stdout.txt").write_text(" ".join(cmd) + "\n" + r.stdout + r.stderr)
    if r.returncode: sys.exit(f"compare failed: {out}\n{r.stderr[-2000:]}")
res = {}
for real in REAL:
    RUN = D / real; b, r = RUN / f"{TAG}-395b", RUN / f"{TAG}-395r"; res[real] = {}
    for stat in ("face", "centre"):
        o = RUN / "eval" / f"{TAG}-{stat}"
        fb, fr = files(b, stat), files(r, stat)
        compare(o / "acc", [("ours", fb[0]), ("OF", OF / "profile.csv")], [("ours", fb[1:]), ("OF", (OF / "profile_h1.csv", OF / "profile_h2.csv"))])
        compare(o / "ref", [("sim", fr[0])], [("sim", fr[1:])])
        dt = json.loads((b / "run.json").read_text())["results"]["dt"]
        man = {"_doc": f"O-020 {TAG} realisation {real}, {stat} statistic: base {b.name}, refined {r.name}; B.1 and B.3b only "
                       "(no 590 hold-out run, so holdout is INCOMPLETE by construction); no perf.",
               "accuracy": {"file": "acc/errors.json", "ours": "ours", "openfoam": "OF"},
               "configs": {"main": str(b / "run.json")},
               "refinement": {"file": "ref/errors.json", "refined": "sim", "config": str(r / "run.json")},
               "dt": {"ours": dt, "openfoam": 0.2}, "perf": {"ours": {}, "openfoam": {}}}
        (o / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
        p = subprocess.run([sys.executable, "bench/score.py", "--manifest", str(o / "manifest.json")], capture_output=True, text=True)
        (o / "card.txt").write_text(p.stdout + p.stderr)
        v = [l for l in p.stdout.splitlines() if "accuracy" in l and "|" in l]
        m = re.search(r"accuracy (\w+) \| holdout (\w+) \| refinement (\w+)", v[-1] if v else "")
        rows = {}
        for l in p.stdout.splitlines():
            t = l.split()
            if len(t) == 6 and t[0] in Q and t[3][0] in "+-":
                rows[t[0]] = {"eps_base": float(t[1]), "eps_ref": float(t[2]), "change": float(t[3]), "k_s_comb": float(t[4]), "state": t[5]}
        acc = json.load(open(o / "acc" / "errors.json"))["runs"]["ours"]; ref = json.load(open(o / "ref" / "errors.json"))["runs"]["sim"]
        res[real][stat] = {"B1": m.group(1) if m else "?", "B3b": m.group(3) if m else "?", "rows": rows,
                           "Re_tau_base": acc.get("Re_tau"), "Re_tau_ref": ref.get("Re_tau"),
                           "dt_base": dt, "dt_ref": json.loads((r / "run.json").read_text())["results"]["dt"]}
out = {"tag": TAG, "realisations": res, "diagnostic": {}}
for stat in ("face", "centre"):
    print(f"== {TAG}, {stat} statistic")
    for real in REAL:
        x = res[real][stat]
        print(f"  {real}: B.1 {x['B1']}, B.3b {x['B3b']}; Re_tau {x['Re_tau_base']:.1f} -> {x['Re_tau_ref']:.1f}; dt {x['dt_base']:.4f} / {x['dt_ref']:.4f}; "
              + "  ".join(f"{q} {x['rows'][q]['change']:+.4f}/{x['rows'][q]['k_s_comb']:.4f} {x['rows'][q]['state']}" for q in Q if q in x["rows"]))
    dg = {}
    for q in Q:
        eb = [res[r][stat]["rows"][q]["eps_base"] for r in REAL]; er = [res[r][stat]["rows"][q]["eps_ref"] for r in REAL]
        ch = [res[r][stat]["rows"][q]["change"] for r in REAL]
        sb, sr = (st.stdev(eb), st.stdev(er)) if len(REAL) > 1 else (float("nan"),) * 2
        m = st.mean(ch); tr = 2 * (sb * sb + sr * sr) ** 0.5; tm = 2 * ((sb * sb + sr * sr) / len(REAL)) ** 0.5
        dg[q] = {"eps_base_mean": st.mean(eb), "eps_ref_mean": st.mean(er), "sd_base": sb, "sd_ref": sr, "mean_change": m,
                 "changes": ch, "tol_per_run": tr, "tol_mean": tm}
        print(f"  {q:6} eps {st.mean(eb):.4f} -> {st.mean(er):.4f}; changes {', '.join(f'{c:+.4f}' for c in ch)}; mean {m:+.4f}; "
              f"sd b/r {sb:.4f}/{sr:.4f}; tol per run {tr:.4f}, mean {tm:.4f}")
    u = dg["urms+"]; tmC1 = 2 * ((0.0026 ** 2 + 0.0063 ** 2) / len(REAL)) ** 0.5
    if stat == "face":
        mm = u["mean_change"]
        verdict = "removed" if mm <= 0 else ("reduced" if mm < 0.0107 and mm <= u["tol_mean"] else "not removed")
        dg["cancellation_verdict"] = verdict; dg["tol_mean_C1_sds"] = tmC1
        print(f"  u'+ pooled change {mm:+.4f}; mean tolerance {u['tol_mean']:.4f} (own sds), {tmC1:.4f} (C1's sds) -> cancellation {verdict.upper()}")
        print(f"  B.3b passes: {sum(res[r]['face']['B3b'] == 'PASS' for r in REAL)} of {len(REAL)}; B.1 passes: {sum(res[r]['face']['B1'] == 'PASS' for r in REAL)} of {len(REAL)}")
    out["diagnostic"][stat] = dg
json.dump(out, open(D / f"eval_{TAG}.json", "w"), indent=1)
