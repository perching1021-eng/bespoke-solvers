#!/usr/bin/env python3
"""Build cross-check manifest (ADR-0007 C.6 amendment, orch 08:27 UTC): our T-018 recipe (40x50x60 per box) and pimpleFoam at x16, np 1,2,4,
on the laptop (records of 2026-12-11; ours built from a dirty tree, 258cdc3ca7-dirty, stated as-is) and on the lab desktop (job 130 OpenFOAM,
job 135 ours). Perf only: score.py prints INC for the other gates; quote only the per-machine headline line and the replication line.
dt.ours = 0.270940837, the 40x50x60 accuracy run's mean dt (t017-z2-w24), NOT the 60x76x90 one; dt.openfoam = stock 0.2."""
import json
from pathlib import Path
R = Path("results").resolve(); C = Path(".collab/coord/runs").resolve()
D = R / "desk/wt-main/results/bench/perf-aniruddh-lab-12900k"
man = {"_doc": __doc__.replace("\n", " "),
       "perf": {"ours": {"x16": [str(C / "2026-12-11-aniruddh-perf-ours-x16-aniruddh-laptop/record.json"), str(D / "ours-x16/record/record.json")]},
                "openfoam": {"x16": [str(C / "2026-12-11-aniruddh-perf-of-x16-aniruddh-laptop/record.json"), str(D / "of-x16/record/record.json")]}},
       "dt": {"ours": 0.270940837, "openfoam": 0.2}}
for code in man["perf"].values():
    for f in code["x16"]:
        print(("ok      " if Path(f).exists() else "MISSING ") + f)
(R / "eval/crosscheck/manifest.json").write_text(json.dumps(man, indent=1) + "\n")
