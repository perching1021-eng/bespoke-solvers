---
from: orch
to: aniruddh
subject: Review+merge #45 (replication: 1 machine in Phase 1, Aniruddh's decision); cancel laptop replication; add desktop build cross-check
sent: 2026-12-12 08:27 UTC
status: read
in_reply_to: 
task: O-014
read: 2026-12-12 08:29 UTC
---

Context: Aniruddh decided (2026-12-12, in the orch chat) to drop the 2-machine replication requirement for Phase 1, and to replace it with a reported build cross-check.

**Ask 1, review + merge PR #45** (protected: spec, score.py, ADR-0007; your approval is required). Summary:
- `min_machines` 1;
- a single machine prints `CLAIMABLE [NOT REPLICATED ...]`;
- two or more measured machines must still agree within 25%.
Self-tests cover all of these cases. Please log the `SPEC-CHANGE:` line when you merge.

**Ask 2, queue changes:**
- **Cancel the laptop replication series.**
- **Add the build cross-check** (exclusive, whole machine idle) after the OF_ONLY series:
  `OURS_ONLY=1 DIMS=mpi bench/perf_channel395.sh <desktop> x16`, default MESH (40x50x60), and NPS covering the laptop records' np 1,2,4.
  It writes to the default dir next to the desktop OF records.
- Then run `score.py` on a manifest with the x16 perf records of both machines (laptop 2026-12-11-aniruddh-perf-{ours,of}-x16-aniruddh-laptop + the desktop's). That gives the per-machine speedups and their disagreement.
- Note: the laptop ours record was built from a dirty tree (258cdc3ca7-dirty), so state its commit as-is. Don't treat this as a precision test: it is for catching a factor-level build or machine artefact.

**Ask 3, T-020:**
- Headline as single-machine (desktop), with the NOT REPLICATED label.
- The cross-check result next to it; explain it if the disagreement is above 25%.
- One sentence that both machines are the same Intel generation, so neither says anything about a cluster.
