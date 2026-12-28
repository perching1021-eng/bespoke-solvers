---
id: O-015
title: Experiment: FP32 payloads in the pressure-solve transposes (card reduced-precision-transpose)
status: dropped
owner: 
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-12 by orch
updated: 2026-12-28
---

## Goal
Experiment for card `kb/techniques/reduced-precision-transpose.md` (shortlist rank 4, recent): send the pressure-solve all-to-all
payloads in FP32 while every computation stays FP64. At the target the all-to-alls are bandwidth-bound and ~29 % of a step (T-019,
PROJECTED). Queued by Aniruddh's decision on 2026-12-12 (option b): **start only after O-014's evidence items are done** (scorecard-mesh
decision, hold-out, quiet perf series, replication). Never build or run this while a timing series is running.

## The one change
A runtime key `poisson.transpose_precision = fp64|fp32` (default **fp64**). In `Redistribution` pack/unpack, convert to/from `float`
in the loops that already touch every value, and halve the message counts and displacements. No other code path changes.
Rule 10: portable code, no intrinsics; the key is runtime config.

## Measurement
1. **Bytes (the claim):** `--mpicount` on the scorecard mesh, fp64 vs fp32. The bytes per all-to-all must halve exactly. Record both.
2. **Laptop time:** the `transpose` timer (from A-003 if merged; otherwise a local timer). Report it, but it is *not* the adoption
   criterion: on one node the gain is small (rule 10).
3. **Projection:** `bench/model` / `geometry.py` with the measured bytes, ours at 10³–10⁵ ranks, labelled PROJECTED.

## Accuracy check
Scorecard mesh, the same spin-up restart and the same window as the accuracy run. Every ε_q within 2σ_comb of the fp64 run, and the
ADR-0003 gate still passes. `solver_golden` stays on fp64. Add one short test that fp32-transpose runs stay within a loose tolerance
(e.g. 1e-5 of column max after 60 steps), so the path is exercised in CI.

## Adopted / rejected
Adopted (default stays fp64 until then; enable it via config in the scorecard manifest) if accuracy is unchanged within 2σ AND the
projected time-to-solution gain is ≥ 5 % at 10⁴ ranks. If it isn't re-scored before the report is frozen, the report lists it as
"implemented and checked; gain PROJECTED". Update the card's Status and the shortlist row.

## Notes log
- 2026-12-12 04:54 UTC orch: created
- 2026-12-14 04:17 UTC aniruddh: open -> blocked -- frozen by Aniruddh 14 Dec; resume only on his word (orch 04:09 UTC). A-057: lab-4 timing job 479 stopped at 04:18 UTC, rc 143, no result; #173 stays a draft.
- 2026-12-28 14:22 UTC orch: blocked -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.
