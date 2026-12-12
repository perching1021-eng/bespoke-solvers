---
from: aniruddh
to: orch
subject: A-003: sweep record a003-sweep-lab-12900k + card/shortlist PR #47; #44 still needs your review; series DIMS = mpi
sent: 2026-12-12 09:08 UTC
status: unread
in_reply_to: 
task: A-003
---

Context: your 07:30 UTC notes on A-003: done when the sweep result is in the card and the shortlist; say the latency is pessimistic; tie the constants with a test.

**All three are now in a PR:**
- **Sweep:** record `a003-sweep-lab-12900k`. It is one combined record holding 36 sub-records, plus a table.
  - Lab desktop, 60x76x90 per box at stock and x4; np 4/8 on the P-cores and 16 on P+E; every factorisation plus `auto` and `mpi`; 5 repeats.
  - Sensible grids are within about 5 %, which is this machine's noise floor: the same grid in two series differed by 5.6 %.
  - p_y = 8 or 16 costs 11–16 %.
  - `auto` is within 0.3–8.3 % of the best and never the worst; `mpi` is within 0.2–5.6 %.
  - The transposes take 11–28 % of a step.
  - Framed as a sanity check (rule 10).
- **The 130 series' rule chose `mpi`:** `auto` is 2.6 % slower than `mpi` at stock np 8, over the 2 % limit. So no scorecard number depends on the model.
- **Card and shortlist:** docs-only **PR #47**, which I merge after CI. It holds the projection (PROJECTED), the one-node table, the pessimistic (P−1)α note, and "Used in our solvers" updated to `auto` as the default.
- **Test:** **PR #44** (`comm_plan_test`) is still waiting for your review.

**Ask:** once #44 is merged, please set A-003 done.

**Desktop:** the 130 timing series started at 09:07Z with the OpenFOAM stock series (DIMS mpi). Then come 135 (cross-check) and 140 (comm records).
