#!/usr/bin/env python3
"""Scorecard v7 manifest (A-036 v7 pre-registration draft 1, approved by orch 2026-12-13 09:11 UTC). Built only if stage 1 (the confirmation
realisation of C1, run.noise 0.29) passes every gate. Run from the repo root on the laptop (compare.py and file assembly only).
Gates: the CONFIRMATION runs (selection-independent), FACE statistic (u, v, w variances at their own faces, PR #111; Aniruddh's decision
after O-019's finding, fixed before any A-036 run; v2-v6 used the centre statistic and stay as published):
  results/a037/conf/C1-395b  base 40x50x48 (d1 job 337)   results/a037/conf/C1-395r  refined 60x76x72 (lab-2 job 353)
  results/a037/conf/C1-590   590 hold-out on 60x76x72 (lab-4 job 186)
Realisation 1 (A-036, selection: a036-cell-ratio-candidates-lab-12900k-2) is reported in the card notes, not used here.
Timing: d1 and lab-4, VARIANT mgf2m7, MESH 40x50x48, OURS_STEPS v6's counts x 4.275; pimpleFoam = v6's series (d1 v2 jobs 130/137,
lab-4 job 210) unless a pre-registered control re-timed it (then pass --of-retimed-d1 / --of-retimed-m4 <perf dir>).
d1 stock re-time (orch 11:22 + 11:44 UTC, rule fixed before it ran): pass --ours-retimed-d1-stock <perf dir of VARIANT mgf2m7r> only if
its stock series passes the 5 % spread rule; it then replaces d1's stock record (job 339's stays registered as r0)."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path.cwd(); R = ROOT / "results"; OUT = R / "eval" / "scorecard-v7"; CMP = ROOT / "cases/channel395/validate/compare.py"
OF = R / "o007/consistent-prof"; CONF = R / "a037/conf"
B, F, H = CONF / "C1-395b", CONF / "C1-395r", CONF / "C1-590"
VARIANT = "mgf2m7"
PERFS = {"aniruddh-lab-12900k": R / "a037perf-d1" / f"perf-aniruddh-lab-12900k-m40x50x48-{VARIANT}",
         "aniruddh-lab-12900k-4": R / "a037perf-m4" / f"perf-aniruddh-lab-12900k-4-m40x50x48-{VARIANT}"}
OFM4, OFD = R / "a025" / "of-m4", R / "desk"
args = sys.argv[1:]
def opt(name):
    return Path(args[args.index(name) + 1]) if name in args else None
retime = {"aniruddh-lab-12900k": opt("--of-retimed-d1"), "aniruddh-lab-12900k-4": opt("--of-retimed-m4")}
OURS_D1_STOCK = opt("--ours-retimed-d1-stock")
def ours_perf(m, s):
    return OURS_D1_STOCK if (m == "aniruddh-lab-12900k" and s == "stock" and OURS_D1_STOCK) else PERFS[m]
def face(d):
    f = [d / f"profile_face{s}.csv" for s in ("", "_h1", "_h2")]
    if not all(x.exists() for x in f): sys.exit(f"missing face-statistic files in {d}")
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
fb, fr, fh = face(B), face(F), face(H)
compare(OUT / "acc", [("ours", fb[0]), ("OF", OF / "profile.csv")], [("ours", fb[1:]), ("OF", (OF / "profile_h1.csv", OF / "profile_h2.csv"))])
compare(OUT / "ref", [("sim", fr[0])], [("sim", fr[1:])])
compare(OUT / "h590", [("sim", fh[0])], [("sim", fh[1:])], re_target=590)
dt = json.loads((B / "run.json").read_text())["results"]["dt"]
gits = {d.name: json.loads((d / "run.json").read_text())["git"] for d in (B, F, H)}
grids, perf_git = [], set()
for m, PERF in PERFS.items():
    for s in ("stock", "x4", "x16"):
        for n in (1, 2, 4):
            f = ours_perf(m, s) / f"ours-{s}" / "runs" / f"np{n}-t1-r0" / "run.json"
            if not f.exists(): grids.append(f"{m} {s} np{n} ?"); continue
            d = json.loads(f.read_text()); perf_git.add(d["git"])
            grids.append(f"{m} {s} np{n} {d['results']['process_grid']} (span {float(d['results'].get('mg_span_ratio', 'nan')):.2f}, "
                         f"{d['results'].get('poisson_mg_precision', '?')})")
perf_git = ",".join(sorted(perf_git)) or "?"
of_note = "; ".join(f"{m}: pimpleFoam RE-TIMED by the pre-registered control ({p})" for m, p in retime.items() if p) or \
          "pimpleFoam: v6's series (d1 v2 jobs 130/137; lab-4 job 210), confirmed by the pre-registered controls"
if OURS_D1_STOCK:
    of_note += ("; d1 ours stock = the ONE pre-approved re-time (VARIANT mgf2m7r, job 340, one <= 50 C package cool-down before the stock "
                "series, orch 11:44 UTC) after job 339's d1 stock np 4 failed the 5 % spread rule under package throttling (card r0, "
                "scorecard-v7-a036-r0); d1 x4/x16 and all lab-4 points are job 339/188's")
man = {
  "_doc": ("Scorecard v7 (A-036; pre-registration approved by orch 2026-12-13 09:11 UTC): ours on 40x50x48 boxes (cell ratio 1.60 against "
           "pimpleFoam's 40x50x30; v2-v6: 60x76x90, 6.84). Solver = main 75d812b's solvers/ tree (v6's build + A-034 WALE omp simd + the face "
           "statistics output #111), v6's keys: poisson.solver=mg, mg_guess=zero, mg_tol=0, mg_max_cycles=2, mg_precision=mixed, time.cfl=1.0, "
           "run.dims auto with the node alpha/beta for timing. STATISTIC: the face statistic (u, v, w variances at their own faces), Aniruddh's "
           "decision after O-019 found that the centre average filters the variance, fixed before any A-036 run; v2-v6 used the centre statistic "
           "and stay as published. SELECTION: two candidates pre-registered (A-036: 40x50x48, 40x50x40); 40x50x48 selected on realisation 1 "
           "(a036-cell-ratio-candidates-lab-12900k-2) and confirmed on an independent realisation 2 (run.noise 0.29, one draw, orch's decision "
           "b1); the gates below are realisation 2's, realisation 1's are in the card notes. "
           f"accuracy = {B.name} 40x50x48 (d1 job 337) vs o007-of-consistent; refinement = {F.name} 60x76x72 (lab-2 job 353); hold-out = "
           f"{H.name} 590 on 60x76x72 (lab-4 job 186); builds {gits}. dt.ours = results.dt (window mean) of the confirmation base run "
           f"({dt:.9g}); dt.openfoam stock 0.2. Timing: d1 and lab-4, MESH 40x50x48, VARIANT {VARIANT}, OURS_STEPS stock=1750 x4=535 x16=260 "
           f"(v6's cell-steps per run), timing build {perf_git}. Grid per point: " + "; ".join(grids) + ". " + of_note + ". "
           "comm/latency left out on purpose, as in v3-v6; the at-scale projection is v9 (own record)."),
  "accuracy": {"file": "acc/errors.json", "ours": "ours", "openfoam": "OF"},
  "holdout": {"chan590": {"file": "h590/errors.json", "ours": "sim"}},
  "configs": {"main": str(B / "run.json"), "holdout_chan590": str(H / "run.json")},
  "refinement": {"file": "ref/errors.json", "refined": "sim", "config": str(F / "run.json")},
  "dt": {"ours": dt, "openfoam": 0.2},
  "perf": {"ours": {}, "openfoam": {}},
}
missing = []
for s in ("stock", "x4", "x16"):
    fos = [ours_perf(m, s) / f"ours-{s}" / "record" / "record.json" for m in PERFS]
    d1of = (retime["aniruddh-lab-12900k"] / f"of-{s}" if retime["aniruddh-lab-12900k"] else
            OFD / ("wt-main2" if s == "stock" else "wt-main") / "results/bench/perf-aniruddh-lab-12900k" / f"of-{s}") / "record" / "record.json"
    m4of = (retime["aniruddh-lab-12900k-4"] / f"of-{s}" if retime["aniruddh-lab-12900k-4"] else OFM4 / f"of-{s}") / "record" / "record.json"
    for code, fl in (("ours", fos), ("openfoam", [d1of, m4of])):
        have = [str(f) for f in fl if f.exists()]
        missing += [str(f) for f in fl if not f.exists()]
        if have: man["perf"][code][s] = have
(OUT / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
print("perf missing:", missing or "none")
p = subprocess.run([sys.executable, "bench/score.py", "--manifest", str(OUT / "manifest.json")], capture_output=True, text=True)
(OUT / "card.txt").write_text(p.stdout + p.stderr)
print("\n".join(l for l in p.stdout.splitlines() if "|" in l or "headline" in l or "CLAIMABLE" in l))
