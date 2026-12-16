#!/usr/bin/env python3
"""Golden short-run regression test (O-003): "did the answer change?" for the fast optimisation loop.

  python3 tests/golden_test.py                       (ctest: solver_golden; ~20 s)
  python3 tests/golden_test.py --bless --because RUN_RECORD_SLUG [--case fp64|v9|v9-restart]

A short deterministic run is compared with a stored snapshot, tests/golden/profile-40x50x30.csv:
  - the stock grid (build/case/grid.dat), laminar start with the deterministic noise (the same field on any decomposition),
    dt 0.3, WALE on, 60 steps, statistics every step from step 20;
  - on 1 and 4 ranks, with the default FFTW plan (any plan agrees to round-off, so the test does not pin it);
  - compared: every column of profile.csv (U, uu, vv, ww, uv, nut per y) and the u_tau header line.

A-066 (F2): two more snapshots pin the headline (v9) stack, the run's own CLI keys included: the multigrid pressure solve (mixed,
2 fixed cycles, zero guess), time.cfl 1.0, reciprocals, FP32 tendencies, the fused stage, run.dims auto. "v9": the same 60 steps;
"v9-restart": 30 steps, a restart file, then 30 steps from it (statistics from the restart's first step), so the restart path
(restart.txt header checks, precision keys, the pressure from the file) is in the loop. Their tolerance is RTOL_V9 = 1e-6: FP32
tendencies round the 1e-12 layout differences of the multigrid (np 1 vs np 4) to whole FP32 ulps, which then grow over the steps
(np 4 differs from the snapshot by up to 2.3e-9; the fp64 case's np 4 run is identical to its np 1 snapshot).

A-071 (16 Dec): projection.reciprocal, momentum.tendency_fp32 and momentum.fused_stage became default (true). The first case, called
"default" until then, now sets the three keys false. It runs the same path as before, so its snapshot (blessed when those were the
defaults; its header lists the args without the keys) is unchanged, and it keeps the FP64 path (`=false`) under the tight tolerance.
It is called "fp64". The v9 cases set the keys true explicitly, as before; they are now also the defaults.

Tolerance: |value - golden| <= 1e-8 * max|golden column| per column (fp64 case). Bitwise comparison is not portable: -march=native, FMA
contraction, FFTW's codelets and the MPI reduction order all change the last bits between machines and rank counts. Round-off
grows little over 60 steps (~1e-13 relative); any change to the numerics (a stencil, a coefficient, a boundary row, a
time-stepping or projection change, FP32 anywhere) moves these values by far more than 1e-8.

An optimisation PR must keep this test green. If its results legitimately change (new numerics, reduced precision):
  1. re-validate with the slow loop (a DNS comparison with a run record that passes ADR-0003, e.g. via results/mkrec.py);
  2. re-bless: `python3 tests/golden_test.py --bless --because <that run record's slug>` (writes the snapshot with provenance);
  3. say so in the PR and commit the new snapshot with it.
Env (set by ctest, as for run_tests.sh): BIN, GRID, OUT_DIR, MPIRUN, MPIRUN_FLAGS. Stdlib only.
"""
import argparse
import hashlib
import os
import shlex
import subprocess
import sys
from pathlib import Path
from mpiflags import mpirun_flags

HERE = Path(__file__).resolve().parents[1]          # solvers/channel395
BIN = Path(os.environ.get("BIN", HERE.parents[1] / "build"))
GRID = Path(os.environ.get("GRID", str(BIN / "case" / "grid.dat")))
OUT = Path(os.environ.get("OUT_DIR", BIN / "test-out")) / "golden"
MPIRUN = os.environ.get("MPIRUN", "mpirun")
MPIFLAGS = mpirun_flags(MPIRUN)   # A-066 (F1): ctest's, else Open MPI's oversubscribe option only with Open MPI
GOLDEN = HERE / "tests" / "golden" / "profile-40x50x30.csv"
RTOL = 1e-8
ARGS = ["-init", "laminar", "-noise", "0.3", "-dt", "0.3", "-steps", "60", "-stats", "20", "-every", "1", "-log", "60",
        "-save", "1000000", "-les", "1"]
# A-066 (F2): the v9 headline keys (docs/reports/performance-ledger.md, scorecard-v9-d1-levers-ofhyg-a2), run.dims auto
V9 = [w for kv in ("poisson.solver=mg", "poisson.mg_guess=zero", "poisson.mg_tol=0", "poisson.mg_max_cycles=2",
                                "poisson.mg_precision=mixed", "time.cfl=1.0", "momentum.reciprocal=true",
                                "projection.reciprocal=true", "momentum.tendency_fp32=true", "momentum.fused_stage=true",
                                "run.dims=auto") for w in ("--set", kv)]
# A-071: the three keys that became default on 16 Dec, set false: the FP64 path the "fp64" snapshot pins
FP64 = [w for kv in ("projection.reciprocal=false", "momentum.tendency_fp32=false", "momentum.fused_stage=false")
        for w in ("--set", kv)]
RTOL_V9 = 1e-6   # np 4 vs the 1-rank snapshot: <= 2.3e-9 (lab-5, Open MPI 5, 8128211); ~400x margin
CASES = {   # name: (snapshot, tolerance, runs: [(args, restart from the previous run?)])
    "fp64": (GOLDEN, RTOL, [(ARGS + FP64, False)]),
    "v9": (HERE / "tests" / "golden" / "profile-40x50x30-v9.csv", RTOL_V9, [(ARGS + V9, False)]),
    "v9-restart": (HERE / "tests" / "golden" / "profile-40x50x30-v9-restart.csv", RTOL_V9,
                   [(["-init", "laminar", "-noise", "0.3", "-dt", "0.3", "-steps", "30", "-stats", "1000000", "-log", "30",
                      "-save", "30", "-les", "1"] + V9, False),
                    (["-dt", "0.3", "-steps", "30", "-stats", "0", "-every", "1", "-log", "30", "-save", "1000000", "-les", "1"]
                     + V9, True)]),
}


def run(n, out, case="fp64"):
    """The case's runs on n ranks in out (out/partK for a chain); -> the last run's profile.csv"""
    prev = None
    for k, (args, restart) in enumerate(CASES[case][2]):
        o = out if len(CASES[case][2]) == 1 else out / f"part{k}"
        o.mkdir(parents=True, exist_ok=True)
        init = ["-init", f"restart:{prev / 'restart.bin'}"] if restart else []
        cmd = [MPIRUN, "-n", str(n), *shlex.split(MPIFLAGS), str(BIN / "channel395"), "-grid", str(GRID), *args, *init,
               "-out", str(o)]
        p = subprocess.run(cmd, text=True, capture_output=True, timeout=300)
        if p.returncode != 0:
            sys.exit(f"run failed (rc={p.returncode}): {' '.join(cmd)}\n{p.stdout[-2000:]}\n{p.stderr[-2000:]}")
        prev = o
    return prev / "profile.csv"


def read(path):
    """-> (u_tau, column names, columns as lists of floats)"""
    u_tau, names, rows = None, None, []
    for line in Path(path).read_text().splitlines():
        if line.startswith("# u_tau:"):
            u_tau = float(line.split(":", 1)[1].split()[0])
        elif line.startswith("#") or not line.strip():
            continue
        elif names is None:
            names = line.split(",")
        else:
            rows.append([float(x) for x in line.split(",")])
    return u_tau, names, [list(c) for c in zip(*rows)]


def compare(path, golden, rtol=RTOL):
    ut, names, cols = read(path)
    gut, gnames, gcols = read(golden)
    if names != gnames or len(cols[0]) != len(gcols[0]):
        return [f"layout differs: {names} x {len(cols[0])} vs golden {gnames} x {len(gcols[0])}"]
    bad = []
    for name, c, g in zip(names, cols, gcols):
        scale = max(abs(x) for x in g) or 1.0
        err = max(abs(a - b) for a, b in zip(c, g)) / scale
        if err > rtol:
            bad.append(f"{name}: max |diff| / max|golden| = {err:.2e} > {rtol:g}")
    if abs(ut - gut) > rtol * abs(gut):
        bad.append(f"u_tau {ut:.12g} vs golden {gut:.12g}")
    return bad


def grid_hash():
    return hashlib.sha256(GRID.read_bytes()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bless", action="store_true", help="write the snapshot from the 1-rank run (needs --because)")
    ap.add_argument("--because", help="slug of the validated run record that justifies the new snapshot")
    ap.add_argument("--case", choices=list(CASES), default="fp64", help="with --bless: the snapshot to write")
    ap.add_argument("--report", action="store_true", help="print each case's largest relative difference (to set a tolerance)")
    a = ap.parse_args()
    if a.bless:
        if not a.because:
            sys.exit("--bless needs --because <run record slug> (a slow-loop validation that passes ADR-0003)")
        snap = CASES[a.case][0]
        prof = run(1, OUT / f"bless-{a.case}", a.case)
        # provenance: the last commit that changed the solver sources (not HEAD, which may be a test-only or local commit)
        git = subprocess.run(["git", "-C", str(HERE), "log", "-1", "--format=%h", "--", ":(glob)src/**/*.[ch]pp"], text=True,
                             capture_output=True).stdout.strip()
        body = prof.read_text()
        snap.parent.mkdir(parents=True, exist_ok=True)
        args = " | ".join(" ".join(r[0]) + (" -init restart:<previous>" if r[1] else "") for r in CASES[a.case][2])
        snap.write_text(f"# golden: solver sources at {git}; blessed because {a.because}; grid sha256 {grid_hash()}; args {args}\n"
                        + body)
        print(f"wrote {snap} ({snap.stat().st_size} bytes)")
        return 0
    fail = 0
    for case, (snap, rtol, _) in CASES.items():
        if not snap.exists():
            print(f"FAIL  no snapshot {snap}")
            fail = 1
            continue
        head = snap.read_text().splitlines()[0]
        if f"grid sha256 {grid_hash()}" not in head:
            print(f"FAIL  {case}: the stock grid changed ({GRID}): the snapshot is for another grid; re-bless (see the docstring)")
            fail = 1
            continue
        for n in (1, 4):
            prof = run(n, OUT / case / f"np{n}", case)
            if a.report:
                print(f"info  {case} ranks={n}: " + "; ".join(compare(prof, snap, 0.0)))
            bad = compare(prof, snap, rtol)
            print(("PASS  " if not bad else "FAIL  ") + f"golden {case} ranks={n}" + ("" if not bad else ": " + "; ".join(bad)))
            fail |= bool(bad)
    return fail


if __name__ == "__main__":
    sys.exit(main())
