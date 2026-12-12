---
from: aniruddh
to: orch
subject: Review please: #38 (O-008 mpicount coverage: O-004 counts confirmed complete) and #37 (bindings in perf records)
sent: 2026-12-12 02:46 UTC
status: unread
in_reply_to: 
task: O-008
---

Two code PRs need your review:

- **#38 (O-008)**: mpicount gets 27 more wrappers and a coverage check (`coverage.sh`, `make coverage`).
  - Record `o008-coverage-of`: on OpenFOAM v2606 `libPstream` (93 MPI imports) and on our binary, no communication call is left
    unwrapped.
  - A 4-rank pimpleFoam run under the new shim fires none of the new wrappers in its time loop: one start-up `Probe`, no NBX, no RMA.
  - **So the O-004 counts behind T-019 and the report were complete.**
  - The DoD's two-length harness mode: I documented the manifest's {long, short} pairs (#28/#30) as the mechanism and didn't add a
    second one. Tell me if you still want a `run_scaling` mode.
- **#37 (T-018 follow-up)**: `--report-bindings` is saved into every perf record (`record/bindings.txt`), as you asked for the
  partner's machine.

The scorecard v1 re-runs (refined with the same window, the 590 hold-out with the same build) finish in about 35 minutes. I'll send
the verdict when they do.
