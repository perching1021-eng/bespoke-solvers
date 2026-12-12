#!/usr/bin/env python3
"""Scorecard v3 manifest (A-014, ADR-0009 step 3): poisson.solver=mg throughout at the operating point of the ADR-0009 amendment (#75):
2 fixed V(2,1) cycles per solve (mg_tol 0, mg_max_cycles 2, guess zero). Run from the repo root on the laptop (no solver runs: only
compare.py and file assembly) after the desktop outputs are copied back:
  results/v3f2-m2/{acc,ref2}/   lab-2 job 319 (build 9ac6742): accuracy 60x76x90 (np 3) and refinement 90x114x135 (np 5)
  results/v3f2-h590/s2/         d1 job 321 (build 9ac6742): Re_tau 590 hold-out on the 60x76x90 grid policy (90x114x135, np 5)
  results/v3perf-d1/            d1 job 322 (build f904bed = PR #78 code, VARIANT mgf2s) or job 325 (A-021 build, PR #82, VARIANT mgf2t):
                                ours' timing series, run.dims auto with the span-aware grid choice. v3 uses mgf2t (orch, 22:10Z, fixed before the
                                result); V3_PERF_VARIANT=mgf2s only for the #78 context line.
OpenFOAM's accuracy profile (o007-of-consistent) and timing series on d1 are reused from v2 (same machine, same procedure).
comm/latency: none. The spec's codes.ours.geometry describes the FFT layout (x-pencils + all-to-alls), so the §4 projection of mg runs
would be mis-modelled; it is left out on purpose (no power-law fallback either). The mg projection is o017-layout-projection-v4 (#72 model),
with the span ratio (v5) and A-021's F (v6)."""
import json, subprocess, sys
from pathlib import Path
import os
ROOT = Path.cwd(); R = ROOT / "results"; OUT = R / "eval" / "scorecard-v3"; CMP = ROOT / "cases/channel395/validate/compare.py"
A, H, P = R / "v3f2-m2", R / "v3f2-h590", R / "v3perf-d1"
VARIANT = os.environ.get("V3_PERF_VARIANT", "mgf2t")   # orch 22:10Z: v3 uses the A-021 timing, fixed in advance
PERF = P / f"perf-aniruddh-lab-12900k-m60x76x90-{VARIANT}"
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
for s in ("stock", "x4", "x16"):
    for n in (1, 2, 4):
        f = PERF / f"ours-{s}" / "runs" / f"np{n}-t1-r0" / "run.json"
        if not f.exists(): grids.append(f"{s} np{n} ?"); continue
        d = json.loads(f.read_text()); perf_git.add(d["git"])
        grids.append(f"{s} np{n} {d['results']['process_grid']} (span {float(d['results'].get('mg_span_ratio', 'nan')):.2f})")
perf_git = ",".join(sorted(perf_git)) or "?"
man = {
  "_doc": ("Scorecard v3 (A-014): ours with poisson.solver=mg, 2 fixed V(2,1) cycles per solve (ADR-0009 as amended in #75), "
           "on the 60x76x90 box mesh. accuracy = 60x76x90 from the o009 s1 restart over o009's window (lab-2 job 319, build 9ac6742, np 3) "
           f"vs o007-of-consistent (accuracy build {acc_git}); hold-out = 590 on 90x114x135 from v2's stage-1 restart (d1 job 321, build 9ac6742, np 5); refinement = "
           "90x114x135 from v2's stage-1 restart (lab-2 job 319, np 5). perf = aniruddh-lab-12900k (d1): ours from "
           + ("job 322, PR #78's code (context only)" if VARIANT == "mgf2s" else "job 325, main at b02603a (PR #82, A-021's vectorisable transfers)") +
           f" (timing build {perf_git}; run.dims auto with #78's span-aware choice, which avoids grids that agglomerate large multigrid "
           "levels; the multigrid is layout independent, so the grid changes no arithmetic). Grid per point: " + "; ".join(grids) + ". "
           "pimpleFoam reused from v2 (jobs 130/137, same machine and procedure). "
           f"dt.ours = results.dt of the accuracy run ({dt:.9g}); dt.openfoam stock 0.2. comm/latency left out on purpose: the spec's "
           "ours geometry is the FFT layout; the mg projection is o017-layout-projection-v4 (span v5, A-021's F v6)."),
  "accuracy": {"file": "acc/errors.json", "ours": "ours", "openfoam": "OF"},
  "holdout": {"chan590": {"file": "h590/errors.json", "ours": "sim"}},
  "configs": {"main": str(A / "acc/run.json"), "holdout_chan590": str(H / "s2/run.json")},
  "refinement": {"file": "ref2/errors.json", "refined": "sim", "config": str(A / "ref2/run.json")},
  "dt": {"ours": dt, "openfoam": 0.2},
  "perf": {"ours": {}, "openfoam": {}},
}
missing = []
for s in ("stock", "x4", "x16"):
    fo = PERF / f"ours-{s}" / "record" / "record.json"
    ff = OFD / ("wt-main2" if s == "stock" else "wt-main") / "results/bench/perf-aniruddh-lab-12900k" / f"of-{s}" / "record" / "record.json"
    for code, f in (("ours", fo), ("openfoam", ff)):
        (man["perf"][code].__setitem__(s, [str(f)]) if f.exists() else missing.append(str(f)))
(OUT / "manifest.json").write_text(json.dumps(man, indent=1) + "\n")
print("perf missing:", missing or "none")
