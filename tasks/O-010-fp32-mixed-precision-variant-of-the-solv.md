---
id: O-010
title: FP32 / mixed precision variant of the solver (after a CLAIMABLE FP64 baseline)
status: dropped
owner: 
phase: 2
module: solvers/channel395
depends: [T-018]
created: 2026-12-11 by orch
updated: 2026-12-28
---

## Goal
Aniruddh's idea from the previous attempt: run in **FP32** instead of FP64 for up to ~2x on this memory-bound code (half the bytes, 8 floats per AVX2 vector), keeping FP64-level accuracy where it matters.

## Context / pointers
- `docs/design/channel395-v0.md` §9: mixed-precision iterative refinement around the FFT pressure solve (FP32 solve, FP64 residual, 1–2 corrections), FP64 or compensated accumulation for global sums and statistics.
- Do it only after a CLAIMABLE FP64 baseline exists (T-018), and compare under the same ADR-0007 gates.

## Definition of done
- [ ] FP32 build option; accuracy within the ADR-0003 bar; scorecard vs FP64

## Notes log
- 2026-12-11 14:02 UTC orch: created
- 2026-12-14 04:17 UTC aniruddh: open -> blocked -- frozen by Aniruddh 14 Dec; resume only on his word (orch 04:09 UTC). A-057: lab-4 timing job 479 stopped at 04:18 UTC, rc 143, no result; #173 stays a draft.
- 2026-12-28 14:22 UTC orch: blocked -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.
