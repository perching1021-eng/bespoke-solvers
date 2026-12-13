# Run: o017-v8-calib-lab-12900k-4 (calibration records for projection v8: ours with A-005, FFT and multigrid in both precisions, np 4)

**Why** (orch, 2026-12-13 00:21 UTC): v4–v7 calibrate ours' compute on scorecard v2's comm records (d1 job 140, main 434e608, scalar
`rhs`). A-005 (#90) cuts `momentum` by 43–48 %, so v8 needs a new calibration, in both precisions.

**Setup:** lab-4 queue job 168 (`168-X-v8comm-m4.sh`, `job-168.log`). It follows d1 job 140's recipe for ours:
- `bench/run_scaling.py --mpicount`, np 4, P-cores, long/short pairs per size to cancel start-up, 5 warm-up steps;
- 20 µs latency injection at stock and x16;
- the timed binary is the perf build of job 166, candidate a43b709. Its `solvers/` tree is identical to main 665ced3's (b252320).
- Series:
  - **FFT** at `run.dims mpi`, as v2's records; FFTW `measure` with wisdom made by an untimed run first. This is the model's calibration
    path.
  - **Multigrid** at ADR-0009's operating point (2 fixed V(2,1) cycles, guess zero, `run.dims auto`), mixed and FP64, long/short at each
    size, as a direct calibration and a check of the model.
- Grids: job 166's (60x76x90 per box: stock, x4, x16). Each directory `<series>-<size>-<long|short|inj20-long>` has `record/` (the
  `record.json`, notes stub, `clocks.txt`) and `runs/` (per-repeat `run.json`, `mpicount.json`, logs).

**Result** (`geometry.calibrate`, per step at np 4; $c_\text{cell}$ = (t_step − t_mpi) / cells per rank; spread of the long record's
3 repeats):

| series | size | t_step ms | t_mpi ms | $c_\text{cell}$ ns | spread |
|---|---|---|---|---|---|
| FFT, run.dims mpi | stock | 23.9 | 2.2 | 211.7 | 0.5 % |
| FFT, run.dims mpi | x4 | 117.2 | 11.6 | 257.2 | 0.4 % |
| FFT, run.dims mpi | x16 | 535.5 | 45.8 | 298.3 | 0.1 % |
| multigrid mixed, auto | stock | 33.8 | 3.3 | 297.6 | 0.7 % |
| multigrid mixed, auto | x4 | 144.6 | 5.7 | 338.5 | 0.6 % |
| multigrid mixed, auto | x16 | 592.4 | 43.6 | 334.3 | 3.9 % |
| multigrid FP64, auto | stock | 38.5 | 4.9 | 327.0 | 1.4 % |
| multigrid FP64, auto | x4 | 169.7 | 8.3 | 393.4 | 0.0 % |
| multigrid FP64, auto | x16 | 745.8 | 24.3 | 439.5 | 0.7 % |

- **FFT $c_\text{cell}$ against v2's** (d1, scalar `rhs`): stock 274.6 → 211.7, x4 329.2 → 257.2, x16 373.8 → 298.3 ns (−20 to −23 %).
  That matches A-005's step gain (−19 to −26 %, `a005-rhs-split-lab-12900k-4`).
- **Multigrid against FFT, compute only:**
  - mixed: 1.41 (stock), 1.32 (x4), 1.12 (x16);
  - FP64: 1.54, 1.53, 1.47.
  - The F-based model (v4–v8: $1 + \phi(F-1)$, with $F$ the solve-timer ratio) gives mixed 0.97 / 1.06 / 1.02 and FP64 1.02 / 1.25 / 1.27.
  - So it under-counts the multigrid layout's compute by 10 % (x16, mixed) to 40 % (stock). The solve is not the only thing that
    changes. The $p_x \times 1 \times p_z$ layout also splits $x$, which gives shorter rows (x16 at 2x1x2: 120; x4 at 4x1x1: 30; stock at
    4x1x1: 15, the sizing-rule case) and adds $x$ halos.
  - v8 therefore takes the multigrid runs themselves as its primary calibration ('direct'; `o017-layout-projection-v8`).
- **Latency exposure** (the stock inj20 pair, FFT): 0.843, against v2's 1.596. A-005 changes compute, not messaging, so this is a
  difference between the two measurement series. v8 keeps v2's value and shows 0.843 as a sensitivity row.

**Caveats:** one desktop (lab-4, the same model as d1, within 4 % of it for pimpleFoam and 5.3 % for ours); np 4 only.
