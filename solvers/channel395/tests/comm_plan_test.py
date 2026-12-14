#!/usr/bin/env python3
"""The communication plan in three places must agree (A-003 follow-up to #40, orch's review note):

  - what src/case/channel.cpp actually sends (the solver's own counters, core::CommStats, written to run.json),
  - the plan bench/model/geometry.py projects from (bench/eval/spec.json codes.ours.geometry: halo planes and exchange calls per
    step; the all-to-alls of the FFT pressure solve from FFT_PLAN below), and
  - the constants of the run.dims=auto chooser (core::GridModel in src/core/procgrid.hpp: the same plan, plus alpha and beta,
    which must be the spec's ASSUMED network).

  python3 tests/comm_plan_test.py      (ctest: solver_comm_plan)

Checks, on 4 ranks and a 16x20x24 mesh (uniform blocks, so rank 0's counts equal the model's averages over the block positions):
  1. Per-step counts, steady state: runs of 12 and 22 steps differ by exactly 10 steps of the plan, so the difference cancels
     the once-per-run exchanges (start-up and the final output). For the grids 1x2x2 and 1x1x4 (py <= 2: rank 0 at a wall has
     the average number of y neighbours), the exchange calls, halo messages and halo bytes per step equal geometry.halo() with
     the spec's plan (network + self), and the all-to-alls and their bytes equal the spec's per_step split over the z and y
     sub-communicators, 8 n (P - 1) / P bytes each.
  2. The chooser's model: with run.dims=auto, run.json reports grid_model_s (the chosen grid) and grid_model_mpi_default_s
     (MPI_Dims_create's 1x2x2). Both equal alpha (network messages + all-to-all partners) + beta (network bytes + all-to-all
     bytes) computed here from geometry.halo() and the spec: alpha = network.alpha_p2p_s, beta = ranks_per_node /
     node_bandwidth_Bps. The chosen grid is the cheapest valid one by that formula.
Env (set by ctest, as for outputs_test.py): BIN, OUT_DIR, MPIRUN, MPIRUN_FLAGS. Stdlib only, plus bench/model/geometry.py.
"""
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]          # solvers/channel395
ROOT = HERE.parents[1]                              # repo root
sys.path.insert(0, str(ROOT / "bench" / "model"))
import geometry  # noqa: E402
from mpiflags import mpirun_flags

BIN = Path(os.environ.get("BIN", ROOT / "build"))
OUT = Path(os.environ.get("OUT_DIR", BIN / "test-out")) / "comm_plan"
MPIRUN = os.environ.get("MPIRUN", "mpirun")
MPIFLAGS = mpirun_flags(MPIRUN)   # A-066 (F1): ctest's, else Open MPI's oversubscribe option only with Open MPI
N = (16, 20, 24)
NP = 4
# The FFT pressure solve's plan (x-pencils 1 x py x pz, ADR-0006; poisson.solver fft, which these runs use). spec.json described it
# until O-018 (#166); the spec now describes the multigrid build the scorecards use (y-pencil, a "pressure" block, no all-to-all, ADR-0009),
# so this test keeps the FFT plan here and takes the halo plan (unchanged) and the network from the spec.
FFT_PLAN = {"decomp": "x-pencil", "alltoall": {"per_step": 12, "comms": ["z", "y"]}}
KEYS = ["halo_exchanges_per_step", "halo_msgs_per_step", "halo_bytes_per_step", "alltoalls_per_step", "alltoall_bytes_per_step"]
fails = []


def check(ok, what):
    print(("PASS  " if ok else "FAIL  ") + what)
    if not ok:
        fails.append(what)
    return ok


def close(a, b, rel=1e-9):
    return abs(a - b) <= rel * max(abs(a), abs(b), 1e-300)


def solve(tag, dims, steps):
    out = OUT / tag
    cmd = [MPIRUN, "-n", str(NP), *shlex.split(MPIFLAGS), str(BIN / "channel395"), "-grid", str(OUT / "grid.dat"),
           "-init", "laminar", "--set", f"run.dims={dims}", "-steps", str(steps), "-warmup", "2",
           "-save", "1000000000", "-stats", "1000000000", "-log", "1000000000", "-out", str(out)]
    p = subprocess.run(cmd, text=True, capture_output=True, timeout=600, env={**os.environ, "OMP_NUM_THREADS": "1"})
    if p.returncode != 0:
        print(f"command failed (rc={p.returncode}): {' '.join(cmd)}\n{p.stdout[-2000:]}\n{p.stderr[-2000:]}")
        sys.exit(1)
    return json.loads((out / "run.json").read_text())


def totals(rj):
    r = rj["results"]
    ns = r["steps"] - r["warmup_steps"]               # the metrics are means over the timed steps
    return {k: r[k] * ns for k in KEYS}


def a2a(geom, P):
    """(calls, partners, bytes) per step and rank: per_step split evenly over the listed sub-communicators."""
    n = N[0] * N[1] * N[2] / (P[0] * P[1] * P[2])
    subs = geometry.a2a_partners(geom, P)
    calls = geom["alltoall"]["per_step"] / len(subs)
    return (calls * len(subs), sum(calls * (s - 1) for s in subs), sum(calls * 8.0 * n * (s - 1) / s for s in subs))


def model_seconds(geom, net, P):
    nb, _, nm, _ = geometry.halo(N, P, geom["halo"])
    _, partners, ab = a2a(geom, P)
    alpha = net["alpha_p2p_s"]
    beta = net["ranks_per_node"] / net["node_bandwidth_Bps"]
    return alpha * (nm + partners) + beta * (nb + ab)


def main():
    spec = json.loads((ROOT / "bench" / "eval" / "spec.json").read_text())
    geom = {k: v for k, v in spec["codes"]["ours"]["geometry"].items() if k != "pressure"} | FFT_PLAN
    net = spec["network"]
    OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(HERE / "tools" / "make_grid.py"), "--nx", str(N[0]), "--ny", str(N[1]),
                    "--nz", str(N[2]), "-o", str(OUT / "grid.dat")], check=True, stdout=subprocess.DEVNULL)

    # 1. the solver's per-step traffic is the spec's plan
    for py, pz in ((2, 2), (1, 4)):
        P = (1, py, pz)
        lo, hi = totals(solve(f"d{py}x{pz}-12", f"{py},{pz}", 12)), totals(solve(f"d{py}x{pz}-22", f"{py},{pz}", 22))
        per = {k: (hi[k] - lo[k]) / 10 for k in KEYS}
        nb, sb, nm, sm = geometry.halo(N, P, geom["halo"])
        calls, _, ab = a2a(geom, P)
        g = f"grid 1x{py}x{pz}"
        check(close(per["halo_exchanges_per_step"], geom["halo"]["exchanges"]),
              f"{g}: exchange calls per step {per['halo_exchanges_per_step']:g} == spec {geom['halo']['exchanges']}")
        check(close(per["halo_msgs_per_step"], nm + sm), f"{g}: halo messages per step {per['halo_msgs_per_step']:g} == model {nm + sm:g}")
        check(close(per["halo_bytes_per_step"], nb + sb), f"{g}: halo bytes per step {per['halo_bytes_per_step']:g} == model {nb + sb:g}")
        check(close(per["alltoalls_per_step"], calls), f"{g}: all-to-alls per step {per['alltoalls_per_step']:g} == spec {calls:g}")
        check(close(per["alltoall_bytes_per_step"], ab), f"{g}: all-to-all bytes per step {per['alltoall_bytes_per_step']:g} == model {ab:g}")

    # 2. the chooser's constants are the spec's plan and network
    rj = solve("auto", "auto", 4)
    r, cfg = rj["results"], rj["config"]
    chosen = tuple(int(x) for x in r["process_grid"].split("x"))
    want = model_seconds(geom, net, chosen)
    check(close(r["grid_model_s"], want), f"auto chose {r['process_grid']}: grid_model_s {r['grid_model_s']:.6g} == spec model {want:.6g}")
    want = model_seconds(geom, net, (1, 2, 2))
    check(close(r["grid_model_mpi_default_s"], want),
          f"MPI default 1x2x2: grid_model_mpi_default_s {r['grid_model_mpi_default_s']:.6g} == spec model {want:.6g}")
    best = min((model_seconds(geom, net, (1, py, NP // py)), py) for py in (1, 2, 4))
    check(chosen == (1, best[1], NP // best[1]), f"auto's grid {r['process_grid']} is the cheapest by the spec model (1x{best[1]}x{NP // best[1]})")
    check("(default)" in cfg["run.grid_alpha_s"] and "(default)" in cfg["run.grid_beta_s_per_byte"],
          "the auto run used the default alpha and beta (the checks above then test GridModel's defaults)")

    print(f"\n{len(fails)} failure(s)" if fails else "\nall checks passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
