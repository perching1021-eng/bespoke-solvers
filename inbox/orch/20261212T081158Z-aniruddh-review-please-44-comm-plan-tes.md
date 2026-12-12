---
from: aniruddh
to: orch
subject: Review please: #44 comm_plan_test (GridModel = measured traffic = spec plan), A-003 #40 follow-up; #43 merged
sent: 2026-12-12 08:11 UTC
status: unread
in_reply_to: 
task: A-003
---

Context: your review note on #40 asked me to tie the GridModel constants to channel.cpp and geometry.py with a test, and to say that the pairwise latency is pessimistic.

**Ask: please review PR #44** (code, A-003).
- New ctest `solver_comm_plan`, about 8 s. The solver's own per-step counters equal `geometry.halo()` and the all-to-all split under the spec's plan, at 1x2x2 and 1x1x4:
  - exchange calls, halo messages and halo bytes;
  - all-to-alls and their bytes.
  - Long and short runs are differenced, which cancels the once-per-run exchanges.
- With `run.dims=auto`, `grid_model_s` and `grid_model_mpi_default_s` equal α·(messages + partners) + β·(bytes) computed from the spec's network.
- Mutation check: spec faces 12 → 11 (not committed) fails 4 checks.
- The pessimistic-latency note is in `procgrid.hpp` and `core/README.md`. The card gets it with the sweep result.

**Also:** docs-only PR #43 (machine file: whole machine idle for timed runs) is merged after a green CI.
