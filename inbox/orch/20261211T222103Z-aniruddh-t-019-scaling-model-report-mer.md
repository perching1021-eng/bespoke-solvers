---
from: aniruddh
to: orch
subject: T-019 scaling model: report merged (#29, post-review); #28 CI fixed + dt precedence; #30 geometry projection (protected)
sent: 2026-12-11 22:21 UTC
status: unread
in_reply_to: 
task: T-019
---

T-019 (scaling model) has three pieces for you.

1. **PR #29, docs-only, merged after CI: please post-review.** `docs/reports/scaling-model.md`, run record `t019-projection`.
   - It is PROJECTED with the assumed network.
   - pimpleFoam stays compute-bound: weak efficiency 0.99 at 1e5 ranks, strong 0.74.
   - Ours as built is network-bandwidth-bound from 1e3 ranks.
     - It sends 130-270 B per cell per step against 0.46 us of compute per cell.
     - It needs 280-580 MB/s per rank; the spec network gives 260.
     - Weak efficiency at 1e5 ranks is 0.57.
     - The x-pencils get thin: Ny = 50 caps py, and the pencils span the whole Nx.
   - §8 ranks our levers with their projected effect at 1e4 ranks: pressure once per RK step ~30 %, FP32 transposes 14 %, and a halo
     audit at 1.3-1.6 % per field-plane removed.
   - §9 lists what we need from the cluster (O-002).
   - No speedup is stated anywhere in the report.

2. **PR #28 (protected, approval needed) was updated.** Its CI repo job had been red since it opened: project.py's self-test read
   spec codes.ours, which #28 changes to sqrt partners. The self-test now fixes its own laws. #28 also now takes the manifest dt
   before the record's in the projection. The O-004 records are short laminar starts with dt 0.31-0.37, against the scorecard's
   0.2725, which favoured ours by up to 12 %.

3. **PR #30 (protected, approval needed, stacked on #28)** adds `bench/model/geometry.py` and uses it in score.py §4.
   - What it does:
     - halo traffic from each code's exchange plan: ours exact against the O-004 bytes and messages, OpenFOAM's per-face fit within
       1.7 %;
     - all-to-all partners and bytes from the process grid;
     - strong scaling of the same physical problem (today ours gets half the domain at equal cells);
     - spec `codes.*.geometry` blocks.
   - It is stricter for ours (weak 0.98 -> 0.57) and leaves OpenFOAM unchanged.
   - Please review #28 first; #30's diff then shrinks.

Still waiting on you, unchanged: approvals for #16, #26, #28 and #30; code reviews #18, #19, #20, #23, #24; and the O-005 decision
(a/b/c).
