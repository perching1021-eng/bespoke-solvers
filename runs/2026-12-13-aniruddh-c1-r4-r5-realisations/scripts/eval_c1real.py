#!/usr/bin/env python3
"""C1 extra realisations (R4, R5): accuracy (B.1, vs pimpleFoam o007-of-consistent) and refinement (B.3b (a)+(b)) through
bench/score.py unchanged, per statistic (face = judging, centre = side by side). No 590 hold-out run exists for these realisations,
so the card's holdout reads INCOMPLETE by construction and the overall verdict is not used: only the B.1 and B.3b lines are read.
Same compare.py calls and manifest as eval_a037.py (record a036-c1-confirmation-noise029), minus the hold-out.
Run from the repo root on the laptop (analysis only): python3 results/c1real/eval_c1real.py <run dir>   (holds C1-395b, C1-395r)"""
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path.cwd(); CMP = ROOT / "cases/channel395/validate/compare.py"; OF = ROOT / "results/o007/consistent-prof"
RUN = Path(sys.argv[1]); OUT = RUN / "eval"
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
summary = {}
b, r = RUN / "C1-395b", RUN / "C1-395r"
for stat in ("face", "centre"):
    o = OUT / f"C1-{stat}"
    fb, fr = files(b, stat), files(r, stat)
    compare(o / "acc", [("ours", fb[0]), ("OF", OF / "profile.csv")], [("ours", fb[1:]), ("OF", (OF / "profile_h1.csv", OF / "profile_h2.csv"))])
    compare(o / "ref", [("sim", fr[0])], [("sim", fr[1:])])
    dt = json.loads((b / "run.json").read_text())["results"]["dt"]
    man = {"_doc": f"C1 extra realisation {RUN.name}, {stat} statistic: base {b.name}, refined {r.name}; B.1 and B.3b only "
                   "(no 590 hold-out run, so holdout is INCOMPLETE by construction); no perf.",
           "accuracy": {"file": "acc/errors.json", "ours": "ours", "openfoam": "OF"},
           "configs": {"main": str(b / "run.json")},
           "refinement": {"file": "ref/errors.json", "refined": "sim", "config": str(r / "run.json")},
           "dt": {"ours": dt, "openfoam": 0.2}, "perf": {"ours": {}, "openfoam": {}}}
    (o / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    p = subprocess.run([sys.executable, "bench/score.py", "--manifest", str(o / "manifest.json")], capture_output=True, text=True)
    (o / "card.txt").write_text(p.stdout + p.stderr)
    v = [l for l in p.stdout.splitlines() if "accuracy" in l and "|" in l]
    verdict = v[-1].strip() if v else "?"
    m = re.search(r"accuracy (\w+) \| holdout (\w+) \| refinement (\w+)", verdict)
    rows = {}
    for l in p.stdout.splitlines():
        t = l.split()
        if len(t) == 6 and t[0] in ("U+", "urms+", "vrms+", "wrms+", "uv+") and t[3][0] in "+-":
            rows[t[0]] = {"eps_base": float(t[1]), "eps_ref": float(t[2]), "change": float(t[3]), "k_s_comb": float(t[4]), "state": t[5]}
    summary[f"C1-{stat}"] = {"verdict_line": verdict, "accuracy": m.group(1) if m else "?", "refinement": m.group(3) if m else "?",
                             "b3b_a": rows}
for k, v in summary.items():
    print(f"{k:10} B.1 {v['accuracy']:5} B.3b {v['refinement']:5}  " +
          "  ".join(f"{q} {x['change']:+.4f}/{x['k_s_comb']:.4f} {x['state']}" for q, x in v["b3b_a"].items()))
json.dump(summary, open(OUT / "summary.json", "w"), indent=1)
