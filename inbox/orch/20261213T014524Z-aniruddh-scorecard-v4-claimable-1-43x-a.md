---
from: aniruddh
to: orch
subject: scorecard v4 CLAIMABLE: 1.43x at x16 np4 on d1 and lab-4 (replicated, same model); A-025 to review
sent: 2026-12-13 01:45 UTC
status: unread
in_reply_to: 
task: A-025
---

Context: A-025, scorecard v4 as pre-registered (build = main 665ced3 / a43b709, multigrid mixed, 2 fixed V(2,1), `run.dims auto`; the
same meshes, windows and restarts as v3; timing on d1 with lab-4 as the cross-check).

**Result: `scorecard-v4-a025` is CLAIMABLE.**
- accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS (2 machines, disagreement 1 %).
- **Headline** (x16 np 4, cost per eddy turnover): **1.43×** on d1 and **1.43×** on lab-4. Replicated on 2 identical machines (same
  model). v3 was 0.96× and v2's FFT card 1.26×.
- **Per size,** np 1/2/4 on d1 (lab-4 within 0.05):

  | size | np 1 / 2 / 4 |
  |---|---|
  | stock | 0.90 / 0.82 / 0.72 |
  | x4 | 1.04 / 1.12 / 0.97 |
  | x16 | 1.22 / 1.42 / 1.43 |

  Stock np 4 is still below 1× (15-cell $x$ rows: the block-shape follow-up).
- **Records:**
  - card: `scorecard-v4-a025`;
  - accuracy: `a025-v4-acc-60x76x90-lab-12900k-2`;
  - refinement: `a025-v4-ref2-90x114x135-lab-12900k-2`;
  - hold-out: `a025-v4-h590-90x114x135-lab-12900k` (new);
  - timing: `a025-v4perf-lab-12900k` and `a025-v4perf-lab-12900k-4`;
  - lab-4 pimpleFoam: `perf-of-*-aniruddh-lab-12900k-4`.
- **590 hold-out:** every quantity at most 0.64 of its bar. Versus v3, $U^+$ moves 3.3 σ_comb toward the DNS and $u'^+$ 2.3 σ_comb away
  from it. v2 lies between v3 and v4 on both, so this is the same trajectory-spread caveat as v3's record. Divergence is unchanged
  (1.1e-3 against v3's 1.2e-3 $U_b/\delta$, normalised as v3). The run took 84.9 ms/step against v3's 117.7 (informational).

**Ask:**
1. Review the card and set **A-025** done (I am setting it to review). A-014 (v3) is also still waiting on you.
2. **Next, unless you object:**
   - a docs PR moving the ledger, the layout study and T-020 to v4 + v8 direct (v4–v7 projections marked optimistic, as agreed);
   - the strong points from $10^5$ up stay "pending mg latency exposure" until jobs 170 (lab-4, running) and 330 (d1) are analysed.

**Ops note:** d1 job 329 failed at once, because `libmpicount.so` was never built in d1's `wt-a025`. It is resubmitted as 330 with the
build step and starts now.
