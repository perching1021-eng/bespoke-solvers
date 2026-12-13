#!/usr/bin/env python3
"""A-049/A-050 (copy of eval_a045.py, same kill rule): C1 base with momentum.reciprocal (tag rcp) or both reciprocal keys (tag rcp2), 3 realisations, against the 5 CFL-1.0 base realisations R1-R5.
Per run: compare.py (face statistic, own u_tau) against pimpleFoam o007, as eval_a037.py's 'acc' step; B.1 via bench/score.py's
accuracy gate (manifest with accuracy only). Kill rule (pre-registered in A-044, reused by A-045's pre-registration): any of U+, u'+, v'+, w'+, uv+ or Re_tau with
|mean(CFL) - mean(1.0)| > 2 sqrt(s^2/3 + s^2/5), s = sd of the 5 CFL-1.0 values; or B.1 fails in any run.
Usage (repo root, laptop analysis): python3 results/a049/eval_a049.py <dir holding PREFIX-n030, -n029, -n031> PREFIX TAG  (e.g. a049 rcp)"""
import json, statistics as st, subprocess, sys
from pathlib import Path
ROOT = Path.cwd(); CMP = ROOT / "cases/channel395/validate/compare.py"; OF = ROOT / "results/o007/consistent-prof"
D = Path(sys.argv[1]); PFX = sys.argv[2]; TAG = sys.argv[3]; Q = ("U+", "urms+", "vrms+", "wrms+", "uv+", "Re_tau")
REF = {"R1": ".collab/coord/runs/2026-12-13-aniruddh-a036-cell-ratio-candidates-lab-12900k-2/eval/C1-face/acc/errors.json",
       "R2": ".collab/coord/runs/2026-12-13-aniruddh-a036-c1-confirmation-noise029/eval/C1-face/acc/errors.json",
       "R3": "results/c1real/dryR3/eval/C1-face/acc/errors.json",
       "R4": "results/c1real/c1-r4/eval/C1-face/acc/errors.json", "R5": "results/c1real/c1-r5/eval/C1-face/acc/errors.json"}
def vals(errfile, label):
    r = json.load(open(errfile))["runs"][label]; return {q: r[q] for q in Q}
base = {n: vals(f, "ours") for n, f in REF.items()}
out = {"reference_cfl1": base, "runs": {}, "verdict": {}}
for cfl in (TAG,):
    runs = {}
    for real in ("n030", "n029", "n031"):
        d = D / f"{PFX}-{real}" / f"C1-395b-{cfl}"
        if not (d / "profile_face.csv").exists(): print("missing", d); continue
        o = D / "eval" / f"{cfl}-{real}"; o.mkdir(parents=True, exist_ok=True)
        f = [d / f"profile_face{s}.csv" for s in ("", "_h1", "_h2")]
        cmd = [sys.executable, str(CMP), "--out", str(o / "acc"), "--sim", str(f[0]), "--label", "ours", "--sim", str(OF / "profile.csv"), "--label", "OF",
               "--halves", "ours", str(f[1]), str(f[2]), "--halves", "OF", str(OF / "profile_h1.csv"), str(OF / "profile_h2.csv")]
        (o / "acc").mkdir(exist_ok=True)
        r = subprocess.run(cmd, capture_output=True, text=True); (o / "acc" / "stdout.txt").write_text(" ".join(cmd) + "\n" + r.stdout + r.stderr)
        if r.returncode: sys.exit(f"compare failed {o}: {r.stderr[-500:]}")
        man = {"_doc": f"{PFX} {cfl}, {real}: B.1 only (face).", "accuracy": {"file": "acc/errors.json", "ours": "ours", "openfoam": "OF"},
               "configs": {"main": str(d / "run.json")}, "dt": {"ours": json.load(open(d / "run.json"))["results"]["dt"], "openfoam": 0.2},
               "perf": {"ours": {}, "openfoam": {}}}
        (o / "manifest.json").write_text(json.dumps(man, indent=1))
        p = subprocess.run([sys.executable, "bench/score.py", "--manifest", str(o / "manifest.json")], capture_output=True, text=True)
        (o / "card.txt").write_text(p.stdout + p.stderr)
        b1 = next((l.split("accuracy ")[1].split()[0] for l in p.stdout.splitlines() if "accuracy" in l and "| holdout" in l), "?")
        v = vals(o / "acc" / "errors.json", "ours"); v["B1"] = b1; v["dt"] = man["dt"]["ours"]; runs[real] = v
    out["runs"][cfl] = runs
    if len(runs) < 2: continue
    kill = []
    print(f"== {PFX} {cfl} (n={len(runs)}) vs all, CFL 1.0 (n=5): mean shift / tolerance 2 sqrt(s^2/n + s^2/5)")
    for q in Q:
        ref = [base[n][q] for n in base]; s = st.stdev(ref); m0 = st.mean(ref)
        x = [runs[r][q] for r in runs]; m = st.mean(x); tol = 2 * (s * s / len(x) + s * s / 5) ** 0.5
        flag = abs(m - m0) > tol; kill += [q] if flag else []
        print(f"  {q:7} {m0:9.4f} -> {m:9.4f}  shift {m - m0:+.4f} / {tol:.4f}  {'KILL' if flag else 'ok'}")
    b1s = [runs[r]["B1"] for r in runs]
    if any(b != "PASS" for b in b1s): kill.append("B1")
    print(f"  B.1 per run: {b1s}; mean dt {st.mean(runs[r]['dt'] for r in runs):.4f}")
    out["verdict"][cfl] = "KILLED: " + ",".join(kill) if kill else "SURVIVES"
    print(f"  verdict {cfl}: {out['verdict'][cfl]}")
json.dump(out, open(D / "eval" / "summary.json", "w"), indent=1)
