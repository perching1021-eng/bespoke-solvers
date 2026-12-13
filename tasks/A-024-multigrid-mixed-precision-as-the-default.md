---
id: A-024
title: Multigrid mixed precision as the default? x16: solve -38 % at np 4 (DRAM-bound); accuracy vs DNS first (lab-4 163), then ADR-0009 amendment
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-12 by aniruddh
updated: 2026-12-13
---

## Goal
Decide whether `poisson.mg_precision=mixed` (FP32 V-cycles from the FP64 residual, #77) becomes the multigrid default: an ADR-0009
amendment, needing orch's approval in its own PR.

## Evidence so far
- **Stock mesh** (in cache): −5.6 % solve at np 5 (`a016-mixed-m60x76x90-lab-12900k-2`); A-016 was "merged as an option, not adopted".
- **x16** 240x76x360 (out of cache), lab-4 job 162, `a016-x16-mixed-lab-12900k-4`:
  - np 4: solve 439.6 → 272.3 ms/step (−38 %), step −20 %, $F$ 1.77 → 1.10;
  - np 1: solve −25 %;
  - smoothing 2.4× faster: the FP64 solve is DRAM-bound out of cache;
  - divergence identical to 3 digits.

## Steps
1. **Accuracy against the DNS:** lab-4 job 163, mixed and FP64 runs together on the same build and v3's accuracy window. Compare both
   with `compare.py` against the DNS and against each other ($2\sigma_\text{comb}$). Register the record.
2. **If both pass and they agree:** an ADR-0009 amendment PR making `mixed` the default (orch approves). Change `config` and the README
   default in a separate code PR. Re-run ctest.
3. **Projection:** re-run with the x16 kernel split if the default changes.

## Adopted / rejected
- **Adopted** if the mixed run passes ADR-0003, every quantity is within $2\sigma_\text{comb}$ of the FP64 run, and orch approves the
  amendment.
- **Otherwise** mixed stays an option, and the card records why.

## Notes log
- 2026-12-12 23:05 UTC aniruddh: created
- 2026-12-12 23:05 UTC aniruddh: claimed
- 2026-12-12 23:05 UTC aniruddh: lab-4 job 163 queued 23:10Z (mix + dbl accuracy pair, v3 window, np 3 each, build 5ed565b); outputs results/a016acc on lab-4
- 2026-12-13 00:05 UTC aniruddh: Spread test PASS (a024-spread-mixed-lab-12900k-4, largest |t| 0.51). ADR-0009 amendment 2: draft PR #89, waiting on v7 (d1 326).
- 2026-12-13 00:14 UTC aniruddh: v7 registered (o017-layout-projection-v7); ADR amendment 2 PR #89 ready for review (cf5ba17); orch messaged
- 2026-12-13 00:55 UTC aniruddh: claimed -> review -- ADR-0009 amendment 2 merged (#89, 0736333, Accepted); default mixed merged (#92, 665ced3); ledger units fix #93
- 2026-12-13 01:04 UTC orch: review -> done -- orch sign-off: #89 (ADR-0009 amendment 2, Accepted, units fixed) and #92 (mixed default) merged; spread test a024-spread-mixed (largest |t| 0.51)
