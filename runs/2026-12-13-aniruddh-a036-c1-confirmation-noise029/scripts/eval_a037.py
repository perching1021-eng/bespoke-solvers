#!/usr/bin/env python3
"""A-036 evaluation (pre-registration v2): per candidate (C1, C2) and per statistic (face = the judging statistic; centre = side by side),
compare.py on the base (395), the refined mesh (395) and the 590 hold-out, then bench/score.py on a manifest with accuracy (base vs
pimpleFoam o007-of-consistent), holdout (chan590 vs the absolute 395 bar), refinement (B.3b (a)+(b)) and configs. No perf (gates only).
Run from the repo root on the laptop (analysis only): python3 results/a036/eval_a036.py <run dir> [--dry]
<run dir> holds C1-395b, C1-395r, C1-590, C2-395b, C2-395r, C2-590 (each with profile*.csv, profile_face*.csv, run.json).
--dry: test mapping onto existing records; a missing face file falls back to profile*.csv (never allowed without --dry)."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path.cwd(); CMP = ROOT / "cases/channel395/validate/compare.py"; OF = ROOT / "results/o007/consistent-prof"
RUN = Path(sys.argv[1]); DRY = "--dry" in sys.argv; OUT = RUN / ("eval-dry" if DRY else "eval")
def files(d, stat):
    stem = "profile_face" if stat == "face" else "profile"
    f = [d / f"{stem}{s}.csv" for s in ("", "_h1", "_h2")]
    if not all(x.exists() for x in f):
        if not DRY: sys.exit(f"missing {stat} files in {d}")
        f = [d / f"profile{s}.csv" for s in ("", "_h1", "_h2")]
    return f
def compare(out, sims, halves, re_target=None):
    cmd = [sys.executable, str(CMP), "--out", str(out)]
    for lab, f in sims: cmd += ["--sim", str(f), "--label", lab]
    for lab, (h1, h2) in halves: cmd += ["--halves", lab, str(h1), str(h2)]
    if re_target: cmd += ["--re-target", str(re_target), "--ref", str(ROOT / "cases/channel395/reference/data-590")]
    out.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    (out / "stdout.txt").write_text(" ".join(cmd) + "\n" + r.stdout + r.stderr)
    if r.returncode: sys.exit(f"compare failed: {out}\n{r.stderr[-2000:]}")
summary = {}
for c in ("C1",):   # A-036 v7 stage 1: the confirmation realisation of C1 only
    b, r, h = RUN / f"{c}-395b", RUN / f"{c}-395r", RUN / f"{c}-590"
    for stat in ("face", "centre"):
        o = OUT / f"{c}-{stat}"
        fb, fr, fh = files(b, stat), files(r, stat), files(h, stat)
        compare(o / "acc", [("ours", fb[0]), ("OF", OF / "profile.csv")], [("ours", fb[1:]), ("OF", (OF / "profile_h1.csv", OF / "profile_h2.csv"))])
        compare(o / "ref", [("sim", fr[0])], [("sim", fr[1:])])
        compare(o / "h590", [("sim", fh[0])], [("sim", fh[1:])], re_target=590)
        dt = json.loads((b / "run.json").read_text())["results"]["dt"]
        man = {"_doc": f"A-036 {c}, {stat} statistic ({'the judging statistic, Aniruddh 2026-12-13' if stat == 'face' else 'side by side only'}): "
                       f"base {b.name}, refined {r.name}, 590 hold-out {h.name}; gates only, no perf." + (" DRY RUN on existing records." if DRY else ""),
               "accuracy": {"file": "acc/errors.json", "ours": "ours", "openfoam": "OF"},
               "holdout": {"chan590": {"file": "h590/errors.json", "ours": "sim"}},
               "configs": {"main": str(b / "run.json"), "holdout_chan590": str(h / "run.json")},
               "refinement": {"file": "ref/errors.json", "refined": "sim", "config": str(r / "run.json")},
               "dt": {"ours": dt, "openfoam": 0.2}, "perf": {"ours": {}, "openfoam": {}}}
        (o / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
        p = subprocess.run([sys.executable, "bench/score.py", "--manifest", str(o / "manifest.json")], capture_output=True, text=True)
        (o / "card.txt").write_text(p.stdout + p.stderr)
        v = [l for l in p.stdout.splitlines() if "accuracy" in l and "|" in l]
        summary[f"{c}-{stat}"] = v[-1].strip() if v else "?"
for k, v in summary.items(): print(f"{k:10} {v}")
json.dump(summary, open(OUT / "summary.json", "w"), indent=1)
