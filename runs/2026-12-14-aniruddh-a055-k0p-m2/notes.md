# a055-k0p-m2: collectives and multigrid messages per step vs p, both codes (A-055 / v11 input), lab-2 job 481

**Pre-registration:** `prereg-k0p.md`, sent to orch 2026-12-14 04:02 UTC, before the job. The d1 copy (job 480) is parked behind d1's
thermal STOP, so lab-2 ran it. Counts do not depend on speed, so one machine is enough, oversubscribed above np 24.

**Commits:** OpenFOAM harness = `aniruddh/OF-tuned` worktree defa82e0 (`run_baseline.sh` with `FOAM_SET`, `DECOMP_N`); ours = main
e3eb59a8. Script `481-X-a055-k0p-m2.sh`; log `job.log`; raw per-run `mpicount.json`, `grid.txt`, `stdout.txt` under `raw/`.

**Method:** per rank per step = (22-step run − 12-step run) / 10. OpenFOAM pimpleFoam x16 (160×50×120), fair timing, simple decomposition
(px 1 pz). Ours x16 (160×50×192), v7 keys, forced px × pz grids 2×2 / 4×4 / 8×8; MG sends = Isend − 40 (the non-MG halo plan).

## Ours (`summary.txt`, `perrank.txt`)

| np | Allreduce | Gather = Scatter (mean / max) | MG sends mean | MG sends max (critical path) | prediction |
|---|---|---|---|---|---|
| 4 | 7.00 | 6.00 / 6 | 876.0 | 876 | 7 · 6.00 · 848 (763–933) |
| 16 | 7.00 | 7.50 / 12 | 774.0 | 900 | 7 · 7.50 · 848 (763–933) |
| 64 | 7.00 | 7.88 / 18 | 640.5 | 924 | 7 · 7.88 · 848 (763–933) |

- Allreduce: **hit** (exact). Gather / Scatter mean: **hit** (exact, the replicated-hierarchy model of `a055-mg-real-hierarchy-desk`).
- MG sends, the **pre-registered statistic (mean over ranks): MISS at np 64** (640.5, band 763–933); np 16 is inside (774).
  - **Cause:** on agglomerated coarse levels only the group roots work. The other ranks idle, so the mean falls with p, while the
    busiest rank's count stays 876 → 900 → 924, inside the band.
- **Per the pre-registered rule, v11's structure term is re-fitted before use:** a latency term must charge the critical path, so v11
  uses the max-rank count, which rises 876 → 924 (+5.5 %) from np 4 to np 64; its functional form is fixed in v11's pre-registration. The root's extra Gather/Scatter
  (12 at np 16, 18 at np 64) is charged as the group root's, not the mean.

## OpenFOAM

| np | 2 | 4 | 8 | 16 | 32 | 64 |
|---|---|---|---|---|---|---|
| stock Allreduce / step | 358.4 | 417.3 | 496.6 | 584.3 | 700.6 | 878.0 |
| p GAMG iterations / step (2 solves) | 6.0 | 6.2 | 6.2 | 6.2 | 6.2 | 6.2 |

- **Stock grows with p:** np 4 → 64 ×2.10 (417 → 878). Growth > 10 %: **hit** (P 0.7). Level at np 64, 450–700: **miss, high** (878).
  The per-doubling increments grow (59, 79, 88, 116, 177). The pressure iteration count is flat, so the growth is in the
  coarsest-level solve (its size grows with p), not in more V-cycles.
- **masterCoarsest: not runnable on channel395.** Every np failed at start-up: "At mesh from processor 0 have interface 11 of unhandled
  type processorCyclic. Adapt decomposition to avoid these" (`mc-error.txt`). OpenFOAM's processor agglomeration does not handle
  periodic patches split across processors, and every decomposition of this case that splits x or z makes them. The
  masterCoarsest predictions are untestable as registered. The configuration is not used.

## Use (v11)
- OpenFOAM's latency: bracketed by the current fixed $k_0$ (np 4) and the measured $k_0(p)$ (np ≤ 64; the extrapolation above
  np 64 is fixed in v11's pre-registration). The fixed $k_0$ is the end generous to OpenFOAM. The masterCoarsest bracket is dropped.
- Ours: the max-rank structure term above.
- No card moves; these feed only PROJECTED rows.
