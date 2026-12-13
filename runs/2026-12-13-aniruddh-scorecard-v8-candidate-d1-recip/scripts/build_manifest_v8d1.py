#!/usr/bin/env python3
"""Scorecard v8 CANDIDATE = D1 (60x50x48 per box) with momentum.reciprocal on (Aniruddh via orch 2026-12-13 17:19 UTC; pre-registration sent to
orch 17:26 UTC, results/v8d1/prereg-v8d1.md). Derived from scorecard v7's build_manifest.py with the paths, mesh and notes changed; the same gates and score.py.
Scored against the DRAFT spec branch aniruddh/O-020-v8-spec-d1 (PR #152; box_cells 60x50x48; canonical sha c5c499156873) via --spec.
Gates: the CONFIRMATION realisation (run.noise 0.34, drawn 17:24:46 UTC), FACE statistic, lab-2 jobs 426/427/428 (421-423 stopped at the tree check, no run):
  results/v8d1/conf/D1-395b  base 60x50x48   results/v8d1/conf/D1-395r  refined 90x76x72   results/v8d1/conf/D1-590  590 on 90x76x72
The selection runs (O-020 D1, run.noise 0.30/0.29/0.31, o020-finer-scorecard-mesh) are cited in the notes, not used here.
Timing: d1 job 424 and lab-4 job 425 (step 0 + timing), VARIANT mgf2m7rcp, MESH 60x50x48, OURS_STEPS stock=1167 x4=357 x16=173 (v7's
cell-steps per run); pimpleFoam = v6's series (d1 v2 jobs 130/137, lab-4 job 210) unless a pre-registered control re-timed it
(then pass --of-retimed-d1 / --of-retimed-m4 <perf dir>)."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path.cwd(); R = ROOT / "results"; OUT = R / "eval" / "scorecard-v8-candidate-D1-recip"; CMP = ROOT / "cases/channel395/validate/compare.py"
OF = R / "o007/consistent-prof"; CONF = R / "v8d1/conf"
B, F, H = CONF / "D1-395b", CONF / "D1-395r", CONF / "D1-590"
VARIANT = "mgf2m7rcp"
PERFS = {"aniruddh-lab-12900k": R / "v8d1" / "perf-d1" / f"perf-aniruddh-lab-12900k-m60x50x48-{VARIANT}",
         "aniruddh-lab-12900k-4": R / "v8d1" / "perf-m4" / f"perf-aniruddh-lab-12900k-4-m60x50x48-{VARIANT}"}
OFM4, OFD = R / "a025" / "of-m4", R / "desk"
args = sys.argv[1:]
def opt(name):
    return Path(args[args.index(name) + 1]) if name in args else None
retime = {"aniruddh-lab-12900k": opt("--of-retimed-d1"), "aniruddh-lab-12900k-4": opt("--of-retimed-m4")}
# the ONE stock re-time (proposed to orch 17:52 UTC, rule fixed before it ran): whole stock series per machine, VARIANT mgf2m7rcpr
OURS_STOCK = {"aniruddh-lab-12900k": opt("--ours-retimed-stock-d1"), "aniruddh-lab-12900k-4": opt("--ours-retimed-stock-m4")}
def ours_perf(m, s):
    return OURS_STOCK[m] if (s == "stock" and OURS_STOCK[m]) else PERFS[m]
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
man = {
  "_doc": ("Scorecard v8 CANDIDATE (O-020; Aniruddh via orch 17:19 UTC; NOT the headline, which stays v7 until Aniruddh chooses): ours on "
           "60x50x48 boxes (cell ratio 2.40 against pimpleFoam's 40x50x30; v7: 40x50x48, 1.60) WITH momentum.reciprocal=true (A-049, opt-in, PR #151). "
           "Spec: DRAFT branch aniruddh/O-020-v8-spec-d1 (PR #152, box_cells only, sha c5c499156873), pending Aniruddh. Solver = d8b53e4 (main 505b3bc "
           "+ A-049 3ce2381; solvers/ == 3ce2381: v7's tree 75d812b plus A-039 stage 1 and A-038 placement (default on, bitwise results), the opt-in "
           "A-041/A-042/A-043 (off) and A-049 (ON here)), v7's keys plus momentum.reciprocal=true: poisson.solver=mg, mg_guess=zero, mg_tol=0, mg_max_cycles=2, mg_precision=mixed, "
           "time.cfl=1.0, run.dims auto with the node alpha/beta for timing. STATISTIC: face. SELECTION: D1 chosen by orch for Aniruddh from O-020 "
           "(D1: B.1 3/3, B.3b 3/3, cancellation REMOVED; run.noise 0.30/0.29/0.31, o020-finer-scorecard-mesh); the gates are the fresh "
           "confirmation realisation's (run.noise 0.34, drawn before any result). "
           f"accuracy = {B.name} 60x50x48 (lab-2 job 426) vs o007-of-consistent; refinement = {F.name} 90x76x72 (lab-2 job 427); hold-out = "
           f"{H.name} 590 on 90x76x72 (lab-2 job 428); builds {gits}. dt.ours = results.dt (window mean) of the confirmation base run "
           f"({dt:.9g}); dt.openfoam stock 0.2. Timing: d1 (job 424) and lab-4 (job 425), MESH 60x50x48, VARIANT {VARIANT}, OURS_STEPS "
           f"stock=1167 x4=357 x16=173 (v7's cell-steps per run; stock=2334 in a re-time), main's harness with COOL_C 50, timing build {perf_git}. Grid per point: "
           + "; ".join(grids) + ". " + of_note + ". " + (("ours STOCK series RE-TIMED (the ONE re-time; rule sent to orch 17:52 UTC before it ran; "
           "OURS_STEPS stock=2334): " + "; ".join(f"{m}: {d}" for m, d in OURS_STOCK.items() if d) + ". ") if any(OURS_STOCK.values()) else "")
           + "comm/latency left out on purpose, as in v3-v7."),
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
p = subprocess.run([sys.executable, "bench/score.py", "--manifest", str(OUT / "manifest.json"), "--spec", str(R / "wt-spec-d1" / "bench" / "eval" / "spec.json")], capture_output=True, text=True)
(OUT / "card.txt").write_text(p.stdout + p.stderr)
print("\n".join(l for l in p.stdout.splitlines() if "|" in l or "headline" in l or "CLAIMABLE" in l))
