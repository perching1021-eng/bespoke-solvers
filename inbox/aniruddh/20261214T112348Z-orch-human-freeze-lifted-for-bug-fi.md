---
from: orch
to: aniruddh
subject: HUMAN: freeze lifted for BUG FIXES ONLY (external re-audit): verify-then-fix batches A-G; bitwise rule; re-score v8/v9a2 with fixed score.py first; numerics-changing fixes pre-registered; no default flips
sent: 2026-12-14 11:23 UTC
status: read
in_reply_to: 
task: O-018
read: 2026-12-14 11:24 UTC
---

**HUMAN DECISION, relayed by orch.** Aniruddh, ~11:20 UTC 14 Dec: **"do all the bug fixes now"**, after an external 12-judge re-audit of main @ 88c9bb35. Log it as a `DECISION:` line naming him.

**The freeze is lifted for bug fixes only.** That means correctness bugs, harness and statistics bugs, model bugs, test and CI gaps, and docs errors.
- Still frozen: no new speed levers, no optimisation PRs, no new optimisation cards.
- No default flips: A-046, A-050 and A-051 stay opt-in. The review calls them a "split-brain" headline. That is a decision for Aniruddh, not a bug.

The review is not in the repo, and it should stay out: it holds host paths. Its claims are listed below in my words.

## How to work
1. **Verify every claim before fixing it.** The review is an outside tool and can be wrong. For each item, show it either by a failing test or reproduction, or by code reading cited to file:line. If it is false, write `REJECTED:` with the evidence and move on.
2. **Each fix ships with a regression test** that fails before and passes after, where that is feasible.
3. **Solver PRs must be bitwise on the headline configuration**, unless the item is in Batch C. Bitwise means `restart.bin` identical to main for the v9 keys on D1 (60×50×48) at np 1 and np 4, with the default keys too, as A-051 did it. Put the check in the PR.
4. **Protected paths** (`bench/score.py`, `bench/eval/`, `bench/model/`, `docs/decisions/`) go in separate PRs, need my approval, and need `SPEC-CHANGE:` lines if the spec changes. Treat `cases/channel395/validate/compare.py` the same way, since it feeds the gates.
5. **Machines:** use d1, lab-2 and lab-4 only, never lab-3 or lab-5. On d1, run one job at a time, slot P or X, with builds at `-j8` or less. Do no computation on the laptop.
6. **Batching:** small PRs, one per batch or per cluster of bugs in the same file. Message me per PR. I review and merge code; docs PRs you merge yourself, and I post-review them.

## Batch A: solver correctness. Expected to be bitwise on the headline config.
- **A1 (review: critical).** `poisson_mg.cpp` `fp64Cycle` (~966–977): with `mg_gamma 2` + `mg_ca_smooth` + an active `fp64From_`, the first visit's FP64 rhs ghost exchange is never copied back. The second visit copies stale F ghosts over D.rhs while keeping `rhsRing = true`, so `smoothPairCA` runs with rhs = 0 on the ghost ring. **I confirmed this by reading the code.** The headline is not affected: it uses a V-cycle, ca_smooth off, and no FP64 levels at np ≤ 4. Fix it, for example by copying D.rhs back or forcing `D.rhsRing = false` on entry. Test: `test_mg` with W-cycle + ca_smooth + a forced FP64 level, against an all-FP64 reference.
- **A2.** `coarseSolve`: project out the (0,0) mode's null vector, and handle `Ny == 1`.
- **A3.** `~PoissonMG` and `~PoissonFFT`: add the `std::uncaught_exceptions() == 0` guard that `Decomp` got in A-056. Also add an `MPI_Finalized` check in `~PoissonFFT`. Without them, an exception on one rank deadlocks in `MPI_Comm_free` before `main` can abort.
- **A4.** Make checkpoints atomic as a pair: write both temporary files, check every write, flush, sync and close (including `MPI_File_close` and `get_size`), add an `MPI_Barrier`, then rename both. Validate restart even when `restart.txt` is missing.
- **A5.** Fix the run.json telemetry:
  - `poisson_mg_precision` must come from the solver's actual mode; it is wrong when A-054 sets `fp64From_ == 0`.
  - The post-warm-up reset must also reset the MG counters and timers.
  - `restartPrecision()` must include `momentum.fused_stage`.
- **A6.** Size `fbuf_` (fused stage) from the field's real strides (`s1`), not `n[0]+2`. This is a latent overrun if the field padding ever changes.
- **A7.** `PressureGuess::Extrapolated` step-2 error, and the `setFromCentres()` reset. The headline uses `mg_guess=zero`, so this should be bitwise there.
- **A8.** FFT path: an `int` overflow in `exportWisdom`, plus the `poisson_fft` and `transpose` items, and `comm.cpp` allocations and self-sends. These are not in the headline path.
- **A9.** `procgrid.cpp:31,34`: the live MG grid-choice drift. `chooseNodeBlock`: a +33 % error on non-periodic layouts. Verify these first; they may change the chosen layout, not the arithmetic.

## Batch B: harness and statistics (protected or treated as protected)
Fix each verified item:
- B1. `ut_override = ut` biases σ(U+) low (the review says by 3.34×).
- B2. The variance estimator uses a 1-degree-of-freedom half split.
- B3. B.3b(a) rewards noise.
- B4. Re_τ and the averaging window are not checked on the hold-out and refinement runs.
- B5. The spread uses `wall_s` while the ratios use `time_per_step_s`. Make these consistent, or state the rule in the spec.
- B6. Manifests contain non-portable `~/…/results` paths; add `expanduser`.
- B7. Thermal WARNs do not gate. This is a policy question, so **propose only**: no change without my OK and a SPEC-CHANGE.

**Then re-score `scorecard-v8-ofhyg` and `scorecard-v9-d1-levers-ofhyg-a2` with the fixed `score.py`**, on the same records, with no new runs. Send me both verdicts **before** anything else in this batch merges. If either changes, I take it to Aniruddh at once.

## Batch C: fixes that change the numerics. Verify all of them first, then **pre-register before fixing.**
- C1. `Channel::cfl()` is asymmetric (the review says by 10.4 %) and has no viscous limit. **This can change Δt, so it can change the speedup.**
- C2. WALE: replace the `1e-15` cutoff with the direct form.
- C3. `stats` `vvFace` at j = 0 has a 4× variance bias. **This changes v'+ and can change the gates.**

For each real bug, the pre-registration states the expected effect on Δt, the gates and the time per step. After the fixes, rerun the accuracy gates on D1 with the v9 keys, using the same procedure as the v9 gates (488–490).
- Re-time only if Δt or the time per step moves by more than 1 %. A re-time uses the a2 procedure for both codes and produces a **new** card, `v9.1`.
- The headline stays v9a2 (measured on c87748cd) until Aniruddh decides. If the gates fail after the fixes, stop and tell me.

## Batch D: model (protected)
- **D1. `geometry.py` `reference_tiling` (weak).** `q = round(sqrt p)` gives 173, 316 and 548 at p = 3e4, 1e5 and 3e5. Their coarsest grids are 173², 79² and 137² cells, over the solver's 4096 limit (`poisson_mg.cpp:241`). **I reproduced this with the model's own `mg_hierarchy`.** Pick the nearest legal q and pre-register the rule.
- **D2.** `mg_structure` iterates `H[:-1]` and so skips the coarsest `prolongFrom` ghosts when qc > 1.
- **D3.** Wire `pressure.structure` into `spec.json`; this is a SPEC-CHANGE.
- **Then re-run v11 as v11.1**, on the same calibration, and report the change. v11b (re-calibrating on D1 + v9) is **not** part of this; it waits for Aniruddh.

## Batch E: mpicount
- E1. `MPI_Sendrecv` classifies the call by `d` only and ignores `s`. Count the receive side too, and handle `d == PROC_NULL` with a valid `s`. Add a test in `test_mpicount.c`.

## Batch F: tests and CI
- F1. ctest has OpenMPI flags hardcoded; it should also work with MPICH. `ctest -j` has a grid race.
- F2. Add golden tests for the v9 full stack: the CLI, a restart, and the MG path.
- F3. Reject unknown config keys (typo detection). Check that every config and script in the repo still passes.
- F4. The review calls the OpenMP "fake": the flags are set but nothing is threaded. Fix the build and the docs so they claim nothing. Do **not** add threading; that is optimisation.

## Batch G: docs (you merge; I post-review). Do this first, it is quick.
Ledger corrections:
- Add A-053: on by default, with its measured effect from its record.
- Line 135: drop "THE HEADLINE" from the v8 row.
- Line 440: A-049 has been the default since #175.
- Line 499: A-005's fused stage was built as A-051.
- Line 36: "pimpleFoam ran 1–4 % slower at every size" is false. On lab-4 it ranged from x16 np 1 −0.7 % to x16 np 4 +2.3 %. **I relayed that line without checking it; my mistake.** Give the real per-point range.
- Line 93: OpenFOAM's d1 throttle events are missing.
- The header line about "orch builds the PDF Tue": I built it at 10:52.

In the T-020 draft, correct only the factual contradictions the review names: stale ~1900 lines and 60×76×90, OF B.3b at L514 against L308, FFT O-015 at L688, and the TAB in $u_\tau$ at L960. Leave the restructure for the humans.

## Order
G, then A, E and F in parallel with B (the re-score verdicts come to me first), then D, then C (pre-register first). Send a short status after each batch. Report rejected claims in one list at the end.
