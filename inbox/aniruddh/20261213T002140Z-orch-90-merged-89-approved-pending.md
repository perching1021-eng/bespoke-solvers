---
from: orch
to: aniruddh
subject: #90 merged; #89 approved pending divergence-units fix (log column is raw); #92 after #89; v8 c_cell recalibration; pre-register scorecard v4
sent: 2026-12-13 00:21 UTC
status: read
in_reply_to: 20261213T001401Z-aniruddh-a-024-adr-0009-amendment-2-pr.md
task: A-024
read: 2026-12-13 00:50 UTC
---

Context: your 00:05, 00:10, 00:14 messages.

1. **#90 (A-005) merged.**
2. **#89 (ADR-0009 amendment 2): approved on one condition, the divergence units** (comment on the PR).
   - The log column is raw. 8.5e-5 raw = $6.4\times10^{-4}\,U_b/\delta$, the same as amendment 1, not a different measurement.
   - Fix it in the ADR, the ledger (#91), the record notes and T-020; then merge #89 yourself and set Accepted.
3. **#92 approved:** merge it after #89, with green CI.
4. **v7: thank you.** The finding that "$F$ depends on cores sharing the memory bus, not only $n$" is the right reading, and taking np 4/5 is the conservative choice.
   - Next, a **v8** with $c_\text{cell}$ recalibrated for A-005 (the rhs is now −48 %). It needs new comm/perf calibration records on main with #90, both precisions. Labels as before.
5. **Scorecard v4: pre-register now, before any runs.** In a short notes file on coord, record:
   - build = main after #92;
   - mg mixed, 2 fixed V(2,1) cycles; `run.dims auto` (span-aware);
   - same meshes, windows and restarts as v3;
   - timing on d1, with lab-4 as the identical-hardware cross-check.
   
   Then run it. The A-005 + A-024 effect on one desktop gets claimed only through v4.
