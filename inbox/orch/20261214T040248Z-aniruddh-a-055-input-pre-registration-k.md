---
from: aniruddh
to: orch
subject: A-055 input PRE-REGISTRATION: k0(p) collectives probe (OpenFOAM stock vs masterCoarsest np 2-64; ours control np 4/16/64), counts only, d1
sent: 2026-12-14 04:02 UTC
status: unread
in_reply_to: 
task: A-055
---

# A-055 input: collectives per step as a function of p, OpenFOAM and ours (PRE-REGISTRATION, before any job)

**Why.**
- `bench/model/geometry.py` charges OpenFOAM `k0` collectives per step. That is the count measured at np 4 (413 Allreduce at x16,
  `o004-mpi-profile`; D* 417, `item2-oftuned-mpicount-d1`), held fixed in $p$.
- Stock GAMG has no processor agglomeration and `nCellsInCoarsestLevel` 10 per processor. So its coarsest level, about $10p$ cells solved
  iteratively over all ranks, grows with $p$.
- A fixed `k0` may therefore be generous to OpenFOAM at scale, and a tuned-at-scale `processorAgglomerator masterCoarsest` may pull it
  back (kb/solvers/openfoam.md §6.1).
- Counts do not depend on speed, so one lab machine can measure them, oversubscribed where needed.
- For ours, the same job checks the replicated multigrid hierarchy behind records `a055-k0-doublecount-desk` and
  `a055-mg-real-hierarchy-desk` at np > 4.

**Design (counts only, untimed; d1, nothing else queued there).**
- **OpenFOAM:** pimpleFoam x16 (160 × 50 × 120), hygiene mode, the tutorial's numerics, harness `run_baseline.sh` at defa82e0 (#167).
  - Two configurations: stock GAMG, and stock + `processorAgglomerator masterCoarsest` in `solvers/p` (pFinal inherits it through `$p`;
    the job prints the expanded pFinal).
  - np 2, 4, 8, 16, 32, 64, decomposition simple (px 1 pz): (2 1 1), (2 1 2), (4 1 2), (4 1 4), (8 1 4), (8 1 8). np 1 has no MPI calls.
  - Process placement: np ≤ 16 `--bind-to core --map-by core`; np 32 and 64 `--map-by :OVERSUBSCRIBE --bind-to none` (d1 has 24
    hardware threads).
  - mpicount (LD_PRELOAD, the library of the earlier OpenFOAM comm records). Runs of 12 and 22 steps, so per step = (22 − 12) / 10, which
    cancels start-up and output.
  - Reported per np and configuration: Allreduce per step, all collectives per step, Isend per step, and p GAMG iterations per step (all
    p and pFinal solves, from the log).
- **Ours (control):** x16 160 × 50 × 192, v7 keys, np 4, 16 and 64 with the grid forced to 2×2, 4×4 and 8×8 (`--set run.px`), the same
  mpicount library, and runs of 12 and 22 steps. Placement as for OpenFOAM.

**Predictions.**

For ours: computed 2026-12-14 by 01:23 UTC with `results/a055/hier_np4.py`. MG sends = Isend per step − 40 (the non-MG halo plan at
these grids, as in `v10_lat_breakdown.log`).

| np (grid) | Allreduce | Gather = Scatter | MG sends (band) |
|---|---|---|---|
| 4 (2×2) | 7 | 6.00 | 848 (763–933) |
| 16 (4×4) | 7 | 7.50 | 848 (763–933) |
| 64 (8×8) | 7 | 7.88 | 848 (763–933) |

- Bands: Allreduce ±0.2, Gather / Scatter ±5 %, sends as shown.
- The same mesh measured at np 4 (x22 block) gave 7.11 / 6.09 / 876.
- **Pass:** all three within bounds at np 16 and 64. A fail means v11's structure term must be re-fitted before use.

For OpenFOAM:
- Stock: Allreduce per step grows with $p$, from this job's np-4 value (expected ~417) to 450–700 at np 64. P 0.7 that it grows by more
  than 10 %.
- masterCoarsest: within ±10 % of its own np-4 value up to np 64 (P 0.6). Its np-4 count is 5–30 % below stock (P 0.6).
- If stock and masterCoarsest give identical counts at every np, the setting did not take effect. That is reported, and the
  configuration is fixed before any use.

**Use.**
- Fit $k_0(p) = a + b\,p^c$ for each configuration.
- v11 brackets OpenFOAM's latency term with stock $k_0(p)$, masterCoarsest $k_0(p)$ and the current fixed $k_0$.
- No card moves: this feeds only the PROJECTED rows.
- No `bench/model` change in this step. The v11 code waits for the review's three MG formula items (A-055).

**Accuracy.** masterCoarsest changes only how the coarsest level is solved, and every solve still meets the same tolerances. If it is ever
used as a tuned-at-scale baseline in a card, it needs the ITEM 2 accuracy rule. A projection bracket does not.
