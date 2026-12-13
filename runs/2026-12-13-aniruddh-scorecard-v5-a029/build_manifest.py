#!/usr/bin/env python3
"""Scorecard v5 manifest (A-029, pre-registered in the task, approved by orch 2026-12-13 03:18 UTC): v4's configuration on main 4a55a18
(solvers/ = b428d5a: + A-026 mixed outer-loop fusion, + A-028 grid chooser), run.dims auto with the node's alpha 5e-7 / beta 4.7e-10 as
machine config. Gates: v4's records, reused because step 0 (a029-v5-step0-lab-12900k) showed the same grids and bitwise-identical
restarts (v4 a43b709 vs v5) on each gate's configuration and machine. Timing: d1 job 334 and lab-4 job 179 (VARIANT mgf2m5), each with
the pre-registered pimpleFoam control (x16 np 4, 3 + 3 runs: d1 -0.33 %, lab-4 -0.14 % from the series used: the series stand).
Run from the repo root on the laptop (compare.py and file assembly only). v4's text follows:
  results/v4-m2/{acc,ref2}/   lab-2 job 341: accuracy 60x76x90 (np 3) and refinement 90x114x135 (np 5)
  results/v4-h590/s2/         d1 job 328: Re_tau 590 hold-out (90x114x135, np 5)
  results/a025perf-d1/        d1 job 327: ours' timing, VARIANT mgf2m (perf-aniruddh-lab-12900k-m60x76x90-mgf2m)
  results/a025perf-m4/        lab-4 job 166: ours' timing, VARIANT mgf2m (perf-aniruddh-lab-12900k-4-m60x76x90-mgf2m)
pimpleFoam: d1's v2 series (jobs 130/137) and lab-4's job 210 series (perf-of-*-aniruddh-lab-12900k-4), same harness and procedure.
comm/latency left out on purpose, as in v3: the spec's ours geometry is the FFT layout; the mg projection is o017-layout-projection-v8c.
v5 replaces the two timing lines: results/a029perf-d1/ (d1 job 334) and results/a029perf-m4/ (lab-4 job 179), VARIANT mgf2m5."""
import json, subprocess, sys
from pathlib import Path
import os
ROOT = Path.cwd(); R = ROOT / "results"; OUT = R / "eval" / "scorecard-v5"; CMP = ROOT / "cases/channel395/validate/compare.py"
A, H = R / "v4-m2", R / "v4-h590"
VARIANT = "mgf2m5"
PERFS = {"aniruddh-lab-12900k": R / "a029perf-d1" / f"perf-aniruddh-lab-12900k-m60x76x90-{VARIANT}",
         "aniruddh-lab-12900k-4": R / "a029perf-m4" / f"perf-aniruddh-lab-12900k-4-m60x76x90-{VARIANT}"}
OFM4 = R / "a025" / "of-m4"
OFD = R / "desk"  # v2's mirror of d1: wt-main (x4/x16, job 130) and wt-main2 (stock, job 137)

def compare(out, sims, halves, re_target=None):
    cmd = [sys.executable, str(CMP), "--out", str(out)]
    for lab, f in sims: cmd += ["--sim", str(f), "--label", lab]
    for lab, d in halves: cmd += ["--halves", lab, str(d / "profile_h1.csv"), str(d / "profile_h2.csv")]
    if re_target: cmd += ["--re-target", str(re_target), "--ref", str(ROOT / "cases/channel395/reference/data-590")]
    out.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    (out / "stdout.txt").write_text(" ".join(cmd) + "\n" + r.stdout + r.stderr)
    if r.returncode: sys.exit(f"compare failed: {out}\n{r.stderr[-2000:]}")

need = [A / "acc/profile.csv", A / "ref2/profile.csv", H / "s2/profile.csv", A / "acc/run.json", A / "ref2/run.json", H / "s2/run.json"]
miss = [str(f) for f in need if not f.exists()]
if miss: sys.exit("missing: " + ", ".join(miss))
OF = R / "o007/consistent-prof"
compare(OUT / "acc", [("ours", A / "acc/profile.csv"), ("OF", OF / "profile.csv")], [("ours", A / "acc"), ("OF", OF)])
compare(OUT / "ref2", [("sim", A / "ref2/profile.csv")], [("sim", A / "ref2")])
compare(OUT / "h590", [("sim", H / "s2/profile.csv")], [("sim", H / "s2")], re_target=590)
dt = json.loads((A / "acc/run.json").read_text())["results"]["dt"]
acc_git = json.loads((A / "acc/run.json").read_text())["git"]
grids, perf_git = [], set()
for m, PERF in PERFS.items():
  for s in ("stock", "x4", "x16"):
    for n in (1, 2, 4):
        f = PERF / f"ours-{s}" / "runs" / f"np{n}-t1-r0" / "run.json"
        if not f.exists(): grids.append(f"{m} {s} np{n} ?"); continue
        d = json.loads(f.read_text()); perf_git.add(d["git"])
        prec = d["results"].get("poisson_mg_precision", "?")
        grids.append(f"{m} {s} np{n} {d['results']['process_grid']} (span {float(d['results'].get('mg_span_ratio', 'nan')):.2f}, {prec})")
perf_git = ",".join(sorted(perf_git)) or "?"
man = {
  "_doc": ("Scorecard v5 (A-029): v4 + A-026 + A-028 (main 4a55a18, solvers b428d5a), run.dims auto with the node alpha/beta (run.grid_alpha_s 5e-7, run.grid_beta_s_per_byte 4.7e-10); gates reused from v4 (step 0: same grids, restarts bitwise identical, a029-v5-step0-lab-12900k); timing d1 job 334 and lab-4 job 179 with pimpleFoam controls (series stand). v4 text: ours with poisson.solver=mg, 2 fixed V(2,1) cycles per solve, poisson.mg_precision=mixed (ADR-0009 "
           "amendment 2) and A-005's vectorised rhs, on the 60x76x90 box mesh; candidate a43b709 = main ef251fc + #90 + #92 branches. "
           "accuracy = 60x76x90 from the o009 s1 restart over o009's window (lab-2 job 341, np 3) "
           f"vs o007-of-consistent (accuracy build {acc_git}); hold-out = 590 on 90x114x135 from v2's stage-1 restart (d1 job 328, np 5); "
           "refinement = 90x114x135 from v2's stage-1 restart (lab-2 job 341, np 5). END OF v4 TEXT. v5 perf on two machines: ours from d1 job 334 and "
           f"lab-4 job 179 (timing build {perf_git}; run.dims auto, A-028 chooser, node alpha/beta). Grid per point: " + "; ".join(grids) + ". "
           "pimpleFoam: d1 from v2 (jobs 130/137), lab-4 from job 210 (perf-of-*-aniruddh-lab-12900k-4), same procedure. "
           f"dt.ours = results.dt of the accuracy run ({dt:.9g}); dt.openfoam stock 0.2. comm/latency left out on purpose: the spec's "
           "ours geometry is the FFT layout; the mg projection is o017-layout-projection-v8c."),
  "accuracy": {"file": "acc/errors.json", "ours": "ours", "openfoam": "OF"},
  "holdout": {"chan590": {"file": "h590/errors.json", "ours": "sim"}},
  "configs": {"main": str(A / "acc/run.json"), "holdout_chan590": str(H / "s2/run.json")},
  "refinement": {"file": "ref2/errors.json", "refined": "sim", "config": str(A / "ref2/run.json")},
  "dt": {"ours": dt, "openfoam": 0.2},
  "perf": {"ours": {}, "openfoam": {}},
}
missing = []
for s in ("stock", "x4", "x16"):
    fos = [PERFS[m] / f"ours-{s}" / "record" / "record.json" for m in PERFS]
    ffs = [OFD / ("wt-main2" if s == "stock" else "wt-main") / "results/bench/perf-aniruddh-lab-12900k" / f"of-{s}" / "record" / "record.json",
           OFM4 / f"of-{s}" / "record" / "record.json"]
    for code, fl in (("ours", fos), ("openfoam", ffs)):
        have = [str(f) for f in fl if f.exists()]
        missing += [str(f) for f in fl if not f.exists()]
        if have: man["perf"][code][s] = have
(OUT / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
print("perf missing:", missing or "none")
