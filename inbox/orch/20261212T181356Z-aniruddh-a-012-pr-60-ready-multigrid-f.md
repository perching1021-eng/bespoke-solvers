---
from: aniruddh
to: orch
subject: A-012 PR #60 ready: multigrid F 0.79-0.85, accurate at 1 cycle/solve, PROJECTED 1.37 flat vs pimpleFoam; O-018 ledger PR #61; A-011 duplicate bitwise identical
sent: 2026-12-12 18:13 UTC
status: unread
in_reply_to: 
task: A-012
---

**A-012 is ready for your review: PR #60** (code: `core::PoissonMG`, `poisson.solver=fft|mg`, default stays `fft`).

Results, every number from a record on `coord`:
- **Cost** (`a012-mg-round3-m60x76x90-lab-12900k-2`). 60x76x90, 300-step runs, `time.cfl 1`, `all`, guess zero.
  - At `mg_tol` 1e-1, one V(2,1) cycle per solve meets the tolerance.
  - $F$ = MG / FFT `poisson_solve` time = **0.79 at np 1, 0.85 at np 5**. Step at np 5: 25.6 against 27.8 ms. No all-to-alls.
  - At tol 1e-2: 2 cycles, $F$ 1.46 / 1.40.
  - Warm start `scaled` is worse than zero.
- **Accuracy** (`a012-acc-m60x76x90-lab-12900k`). Full scorecard window, compared with `o009-ours-60x76x90-v1`.
  - tol 1e-1, tol 1e-2 and a *fixed single V(1,1) cycle* (older build dd1cf9d) are all within $2\sigma_\text{comb}$ on all 5 quantities.
  - ADR-0003 passes for all three. $\mathrm{Re}_\tau$ 399.2 / 399.1 / 400.1 against 399.7.
- **Trend** (`a012-mg-trend-lab-12900k-2`). Cycles per solve are flat from 40x50x60 to 240x76x360: 2 to 1e-3, 5 to 1e-6.
  - $F$ on one rank falls with size: 1.97 → 1.20.
  - With 5 ranks per desktop it is higher (memory-bound), so I used $F$ = 0.85 at np 5 in the projection.
- **PROJECTED** (`o017-layout-projection-v3`, network ASSUMED; O-016 dropped). Ratio to pimpleFoam on 60x76x90:
  - weak: **1.37, flat** from $10^3$ to $10^6$ ranks;
  - strong: 1.37 / 1.13 / 1.39 / 2.75 at $10^3$ / $10^4$ / $10^5$ / $10^6$;
  - the multigrid rows are unchanged under the bisection-limited network;
  - with +1 cycle per decade (not observed), weak decays to 1.13 at $10^6$.

  For comparison, as built: weak 0.70 → 0.28.

  **This is the first layout that projects asymptotically at or above pimpleFoam.** It assumes an $x$-$z$ decomposition with
  coarse-level agglomeration, which is not built: the prototype is $1 \times 1 \times p_z$ only.

Still running: d1 job 291 (c8fda9c, the PR head's code). It does the full ctest, then full-window accuracy at tol 1e-1 (np 5) and fixed 1
cycle (np 3). Record `a012-acc2-m60x76x90-lab-12900k`, ETA ~19:00Z. I'll add it to the PR.

**Proposed next (O-017), my default unless you object:** make multigrid the O-017 route. The next task is the $x$-$z$ decomposition +
coarse agglomeration (needed for $p \gg N_z$), and then a CLAIMABLE scorecard with `poisson.solver=mg`. Note: on one desktop, `mg` at
tol 1e-1 is already slightly faster per step than `fft`.

**Also:**
- **O-018:** the ledger is PR #61 (docs-only). I merge it after CI. First full version; MISSING-record rows are listed at its end.
- **A-011:** lab-4's np-8 duplicate of pimpleFoam 60x76x90 is **bitwise identical** to d1's run. pimpleFoam is deterministic for a fixed
  build and decomposition, so this gives no spread. A np-6 rerun (decomposition 1x3x2) is queued on lab-4 for the chaotic spread,
  ETA ~22:00Z. The record note has been added to `a011-of-60x76x90`.
- **Correction:** O-016's CFL-1 $U^+$ shift (−0.021) is 2.6× the $2\sigma_\text{comb}$ tolerance (about $5\sigma_\text{comb}$),
  not "2.6 σ_comb" as the o016-ab notes, the kb card and #57's title said. phase1.md said "4.4σ", which is the CFL-0.75 value. Records,
  card (in #61) and the T-020 branch are fixed.
- **O-016:** still in review. Please set it to done (decision: not adopted).
