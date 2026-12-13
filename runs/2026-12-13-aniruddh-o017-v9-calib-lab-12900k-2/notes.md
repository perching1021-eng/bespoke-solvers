# O-017 v9 calibration: ours' compute on sized blocks of the v7 mesh spacing (Ny 50), lab-2 job 354 (`aniruddh-lab-12900k-2`)

**Why.** Projection v9 (`o017-layout-projection-v9`) is v8c's model on scorecard v7's box, 40×50×48. v8c calibrated ours' compute on
box-spacing blocks of the shape a sized run has (A-027, lab-4 jobs 173–175, Ny 76). On the v7 box, every per-rank block has Ny 50,
dx = 4/40 and dz = 2/48, so the same block set was re-measured on that spacing. Orch, 10:38 UTC: this job is v9's primary calibration,
and v7's timing records are the cross-check.

**Recipe** (`354-X-v9cal-m2.sh`, log `job-354.log`, 10:34:49–10:38:32 UTC):
- the same method as jobs 173–175: np 4 on 2x1x2, 1 thread, pinned, mpicount on, no injection;
- long runs interleaved over 3 rounds (order reversed in even rounds), then one short run each; geometry.calibrate uses long − short;
- binary `build-a037` (e4ad257; solvers/ = 75d812b, the v7 solver), v7's keys (mg mixed, 2 fixed V(2,1) cycles);
- step counts are jobs 173–175's × 76/50, which keeps the cells per run the same for the same nx × nz;
- untimed for any card.

**Blocks** (total cells; per rank = ÷ 4). Time per step, ms, rounds 1/2/3 (spread = (max − min) / median):

| block | mesh | cells | long steps / short | rounds | spread | c_cell ns (v9 fit) |
|---|---|---|---|---|---|---|
| b8 | 16×50×16 | 12,800 | 1525 / 385 | 1.088 / 1.123 / 1.080 | 3.9 % | 232.2 |
| b12 | 24×50×24 | 28,800 | 1225 / 310 | 1.891 / 1.946 / 1.946 | 2.8 % | 206.9 |
| b16 | 32×50×32 | 51,200 | 920 / 235 | 2.941 / 3.021 / 3.080 | 4.6 % | 191.8 |
| b32 | 64×50×64 | 204,800 | 310 / 85 | 9.391 / 9.924 / 9.933 | 5.5 % | 172.1 |
| b36 | 72×50×72 | 259,200 | 310 / 85 | 12.492 / 12.911 / 12.974 | 3.7 % | 176.2 |
| b48 | 96×50×96 | 460,800 | 190 / 55 | 23.390 / 23.404 / 23.985 | 2.5 % | 188.7 |
| b64 | 128×50×128 | 819,200 | 160 / 45 | 44.607 / 44.729 / 45.470 | 1.9 % | 208.3 |
| b96 | 192×50×192 | 1,843,200 | 100 / 30 | 108.595 / 108.535 / 109.061 | 0.5 % | 228.9 |
| x22 | 160×50×192 (the v7 x16 mesh) | 1,536,000 | 100 / 30 | 89.921 / 89.981 / 90.130 | 0.2 % | 227.2 |

- The long record used is the median round. The small blocks spread up to 5.5 % over the rounds (b32), because those runs are short and
  include start-up.
- The calibration fit takes long − short, which removes start-up. This is a model input, not a card point; no 5 % rule applies.
- **Cross-check against v7's timing records** (in `o017-layout-projection-v9`): v7 is 1–12 % cheaper per cell per rank at matching
  sizes. The timing runs use 1x1x4 slabs without the profiler, so this calibration is conservative for ours.
