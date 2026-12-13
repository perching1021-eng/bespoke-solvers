# Run: o017-mg-exposure-lab-12900k-4 (latency exposure of the multigrid on lab-4, at 20 and 100 µs per message; jobs 170 and 171)

**Question** (orch, 2026-12-13 01:26 UTC): how much of an injected per-message delay does the multigrid layout expose? Projection v8
applied the FFT solver's exposure to it. Also: is lab-4's FFT exposure (0.843, job 168, sequential) robust when the runs are
interleaved?

**Setup:** lab-4 (`aniruddh-lab-12900k-4`), the v8 calibration machine.
- **Binary:** job 166's perf build of candidate a43b709 (solvers tree = main 665ced3; `commit.txt`). np 4 pinned to P-cores, 1 thread,
  `bench/run_scaling.py --mpicount`. Long runs only: 205 steps at stock (60x76x90 per box), 60 at x16, 5 warm-up.
- **Interleaving:** 5 rounds. In each round every config runs base, then inj, back to back. The order flips every round, so drift
  cancels.
- **Exposure:** (median $t_\text{inj}$ − median $t_\text{base}$) / injected time per step (`expo_analyse.py`, `exposure-170.json`,
  `exposure-171.json`).
- **Job 170** (`job-170.sh`, `expo-body.inc`), 20 µs per message:
  - `fft`: FFT, `run.dims mpi`, stock;
  - `mgs` / `mgx`: multigrid mixed, 2 fixed V(2,1) cycles, `run.dims auto`, at stock / x16.
- **Job 171** (`job-171.sh`), 100 µs per message: `mgs100` / `mgx100`. Two purposes:
  - at x16, 20 µs was below the run-to-run noise;
  - at stock, it checks linearity.

**Result:**

| config | delay | base ms/step | inj ms/step | injected ms/step | exposure | rounds |
|---|---|---|---|---|---|---|
| `mgs` multigrid, stock | 20 µs | 33.75 | 40.04 | 5.53 | **1.137** | 1.16, 1.14, 1.15, 1.11, 1.14 |
| `mgs100` multigrid, stock | 100 µs | 33.76 | 66.00 | 27.67 | **1.165** | 1.16, 1.16, 1.17, 1.16, 1.17 |
| `mgx100` multigrid, x16 | 100 µs | 575.01 | 646.68 | 65.25 | **1.098** | 1.07, 1.11, 1.09, 0.67, 1.31 |
| `mgx` multigrid, x16 | 20 µs | 593.06 | 586.72 | 13.05 | not measurable | −0.32 … 3.38: base spread 5.2 % > the 2.2 % signal |
| `fft` FFT, stock | 20 µs | 23.76 | 24.98 | 1.41 | 0.871 | 0.87, 0.80, 1.01, 0.76, 0.96 |

- **Messages per step:**
  - multigrid: 244 sends and 25 collectives at stock, 620 sends at x16, no all-to-alls;
  - FFT: 50 sends, 4 collectives and 12 all-to-alls.

**Conclusion:**
1. **The multigrid exposes 1.10–1.17 of the injected delay** on this machine. With d1's 1.08 (stock) and 1.03 (x16)
   (`o017-mg-exposure-lab-12900k`), the range is 1.03–1.17 across 2 machines, 2 sizes and 2 delays.
2. **It is nearly linear in the delay:** 1.137 at 20 µs and 1.165 at 100 µs at stock.
3. **Projection v8b** uses 1.137, the larger of the two machines' 20 µs stock values (`o017-layout-projection-v8b`).
4. **Lab-4's FFT exposure holds when the runs are interleaved** (0.871 against the sequential 0.843). d1's interleaved values (0.64,
   and 0.76 with v2's binary) and its replay of job 140's order (1.33) show that the old 1.596 was drift between the sequential base
   and inj blocks.

**Caveats:**
- At x16 the noise of 60-step runs on this machine (±3 % between runs) needs the 100 µs delay. Even then one round of five is an
  outlier (0.67).
- The exposure is measured at 20–100 µs and applied to the model's 2 µs, as for every exposure in the model.
