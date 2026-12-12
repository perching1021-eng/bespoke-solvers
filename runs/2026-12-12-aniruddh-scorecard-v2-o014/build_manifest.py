#!/usr/bin/env python3
"""Scorecard v2 manifest (O-014, orch decisions 2026-12-12 07:30 and 07:47 UTC). Run from the repo root on the laptop after the
desktop outputs are mirrored under results/desk/ (rsync of the desktop's results/{o014h590,o014comm} and
results/wt-main/results/bench/). comm and latency come ONLY from the 60x76x90 o014comm records: if any is missing, both are left
out and the card's projection is reported as pending (never score.py's power-law fallback on the perf records)."""
import json, sys
from pathlib import Path
R = Path("results").resolve(); D = R / "desk"; OUT = R / "eval" / "scorecard-v2"
PERF = D / "wt-main/results/bench"; PERF2 = D / "wt-main2/results/bench"; M = "aniruddh-lab-12900k"; C = D / "o014comm"
# x4/x16 from job 130 (wt-main = main 434e608); stock from the single final re-time, job 137 (wt-main2 = main 647a824, PR #49:
# stock runs >= ~10 s at np 4), per orch 2026-12-12 10:06 UTC. The solver source is identical (434e608..647a824 touches only
# comments, a test and a README under solvers/).
dims = (D / "bench-dims-choice.txt").read_text().strip() if (D / "bench-dims-choice.txt").exists() else "?"
man = {
  "_doc": ("Scorecard v2 (O-014): ours on the 60x76x90 box mesh (orch 07:30 UTC). accuracy = o009-ours-60x76x90-v1 (24.7 turnovers, "
           "main 397a509, laptop) vs o007-of-consistent; hold-out = o014-ours-590-g60 (90x114x135 at Re_tau 590 by the O-001 grid "
           "policy, desktop, build aebcb5f = same solver source); refinement = o014-ours-90x114x135. perf = aniruddh-lab-12900k "
           f"(whole machine idle, power limit managed by thermald = cooling-limited, record/clocks.txt): OpenFOAM stock mesh, ours MESH=60x76x90, {dims}; "
           "x4/x16 = job 130 from main 434e608, stock = the one final re-time (job 137) from main 647a824 (PR #49, stock runs >= ~10 s; "
           "solver source identical); earlier stock attempts are listed in the report. "
           "dt.ours = results.dt of o009 s2-v1; dt.openfoam stock 0.2. comm/latency = o014comm (60x76x90, np 4) only."),
  "accuracy": {"file": "../o014-ref2-check/acc/errors.json", "ours": "ours", "openfoam": "OF"},
  "holdout": {"chan590": {"file": "../../o014h590/rec/errors.json", "ours": "sim"}},
  "configs": {"main": "../../o009/s2-v1/run.json", "holdout_chan590": "../../o014h590/s2/run.json"},
  "refinement": {"file": "../../o014ref2/cmp/errors.json", "refined": "sim", "config": "../../o014ref2/s2/run.json"},
  "dt": {"ours": 0.173892049, "openfoam": 0.2},
  "perf": {"ours": {}, "openfoam": {}},
}
missing = []
for code, sub in (("ours", f"perf-{M}-m60x76x90"), ("openfoam", f"perf-{M}")):
    for s in ("stock", "x4", "x16"):
        f = (PERF2 if s == "stock" else PERF) / sub / f"{'ours' if code == 'ours' else 'of'}-{s}" / "record" / "record.json"
        (man["perf"][code].__setitem__(s, [str(f)]) if f.exists() else missing.append(str(f)))
comm = {"ours": {}, "openfoam": {}}; cmiss = []
for code, tag in (("ours", "ours"), ("openfoam", "of")):
    for s in ("stock", "x4", "x16"):
        e = {k: C / f"{tag}-{s}-{k}" / "record" / "record.json" for k in ("long", "short")}
        cmiss += [str(v) for v in e.values() if not v.exists()]
        comm[code][s] = {k: str(v) for k, v in e.items()}
lat = {code: {"base": comm[code]["stock"]["long"], "injected": str(C / f"{tag}-stock-inj20-long" / "record" / "record.json")}
       for code, tag in (("ours", "ours"), ("openfoam", "of"))}
cmiss += [v["injected"] for v in lat.values() if not Path(v["injected"]).exists()]
if cmiss:
    man["_doc"] += " PROJECTION PENDING: the 60x76x90 comm records are not in yet; comm and latency are left out on purpose."
else:
    man["comm"], man["latency"] = comm, lat
(OUT / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
print("perf missing:", missing or "none"); print("comm/latency:", "PENDING (%d missing)" % len(cmiss) if cmiss else "included")
