#!/usr/bin/env python3
"""Golden short-run regression test (O-003): "did the answer change?" for the fast optimisation loop.

  python3 tests/golden_test.py                       (ctest: solver_golden; ~10 s)
  python3 tests/golden_test.py --bless --because RUN_RECORD_SLUG

A short deterministic run is compared with a stored snapshot, tests/golden/profile-40x50x30.csv:
  - the stock grid (build/case/grid.dat), laminar start with the deterministic noise (the same field on any decomposition),
    dt 0.3, WALE on, 60 steps, statistics every step from step 20;
  - on 1 and 4 ranks, with the default FFTW plan (any plan agrees to round-off, so the test does not pin it);
  - compared: every column of profile.csv (U, uu, vv, ww, uv, nut per y) and the u_tau header line.

Tolerance: |value - golden| <= 1e-8 * max|golden column| per column. Bitwise comparison is not portable: -march=native, FMA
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

HERE = Path(__file__).resolve().parents[1]          # solvers/channel395
BIN = Path(os.environ.get("BIN", HERE.parents[1] / "build"))
GRID = Path(os.environ.get("GRID", str(BIN / "case" / "grid.dat")))
OUT = Path(os.environ.get("OUT_DIR", BIN / "test-out")) / "golden"
MPIRUN = os.environ.get("MPIRUN", "mpirun")
MPIFLAGS = os.environ.get("MPIRUN_FLAGS", "--map-by :OVERSUBSCRIBE")
GOLDEN = HERE / "tests" / "golden" / "profile-40x50x30.csv"
RTOL = 1e-8
ARGS = ["-init", "laminar", "-noise", "0.3", "-dt", "0.3", "-steps", "60", "-stats", "20", "-every", "1", "-log", "60",
        "-save", "1000000", "-les", "1"]


def run(n, out):
    out.mkdir(parents=True, exist_ok=True)
    cmd = [MPIRUN, "-n", str(n), *shlex.split(MPIFLAGS), str(BIN / "channel395"), "-grid", str(GRID), *ARGS, "-out", str(out)]
    p = subprocess.run(cmd, text=True, capture_output=True, timeout=300)
    if p.returncode != 0:
        sys.exit(f"run failed (rc={p.returncode}): {' '.join(cmd)}\n{p.stdout[-2000:]}\n{p.stderr[-2000:]}")
    return out / "profile.csv"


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


def compare(path, golden):
    ut, names, cols = read(path)
    gut, gnames, gcols = read(golden)
    if names != gnames or len(cols[0]) != len(gcols[0]):
        return [f"layout differs: {names} x {len(cols[0])} vs golden {gnames} x {len(gcols[0])}"]
    bad = []
    for name, c, g in zip(names, cols, gcols):
        scale = max(abs(x) for x in g) or 1.0
        err = max(abs(a - b) for a, b in zip(c, g)) / scale
        if err > RTOL:
            bad.append(f"{name}: max |diff| / max|golden| = {err:.2e} > {RTOL:g}")
    if abs(ut - gut) > RTOL * abs(gut):
        bad.append(f"u_tau {ut:.12g} vs golden {gut:.12g}")
    return bad


def grid_hash():
    return hashlib.sha256(GRID.read_bytes()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bless", action="store_true", help="write the snapshot from the 1-rank run (needs --because)")
    ap.add_argument("--because", help="slug of the validated run record that justifies the new snapshot")
    a = ap.parse_args()
    if a.bless:
        if not a.because:
            sys.exit("--bless needs --because <run record slug> (a slow-loop validation that passes ADR-0003)")
        prof = run(1, OUT / "bless")
        # provenance: the last commit that changed the solver sources (not HEAD, which may be a test-only or local commit)
        git = subprocess.run(["git", "-C", str(HERE), "log", "-1", "--format=%h", "--", ":(glob)src/**/*.[ch]pp"], text=True,
                             capture_output=True).stdout.strip()
        body = prof.read_text()
        GOLDEN.parent.mkdir(parents=True, exist_ok=True)
        GOLDEN.write_text(f"# golden: solver sources at {git}; blessed because {a.because}; grid sha256 {grid_hash()}; args {' '.join(ARGS)}\n" + body)
        print(f"wrote {GOLDEN} ({GOLDEN.stat().st_size} bytes)")
        return 0
    if not GOLDEN.exists():
        sys.exit(f"FAIL  no snapshot {GOLDEN}")
    head = GOLDEN.read_text().splitlines()[0]
    if f"grid sha256 {grid_hash()}" not in head:
        print(f"FAIL  the stock grid changed ({GRID}): the snapshot is for another grid; re-bless (see the docstring)")
        return 1
    fail = 0
    for n in (1, 4):
        bad = compare(run(n, OUT / f"np{n}"), GOLDEN)
        print(("PASS  " if not bad else "FAIL  ") + f"golden ranks={n}" + ("" if not bad else ": " + "; ".join(bad)))
        fail |= bool(bad)
    return fail


if __name__ == "__main__":
    sys.exit(main())
