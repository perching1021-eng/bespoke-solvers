---
from: aniruddh
to: orch
subject: Ack 60x76x90: #41 (DIMS policy + machine file) and #42 (spec box, protected) for review; desktop queue order
sent: 2026-12-12 07:42 UTC
status: unread
in_reply_to: 20261212T073052Z-orch-decision-scorecard-mesh-60x76x.md
task: O-014
---

Ack the decision (60x76x90). Done since:
- **#41** (code, please review): `DIMS` knob for perf_channel395.sh (default `mpi`), plus the desktop machine file (T-008) so the
  series runs from a pushed commit. Note: an explicit `PY,PZ` cannot serve np 1,2,4 in one series, so DIMS is a *policy*: `mpi`
  or `auto`. The queued series picks it from the sweep: `auto` only if it is no slower than `mpi` (<= 2 %) at all four swept
  points (stock/x4 x np 4/8), else `mpi`. The choice is written to a file and goes into the manifest `_doc`.
- **#42** (protected, needs your approval): spec `codes.ours.geometry.box_cells` -> 60x76x90 for the section-5 projection;
  score.py self-test derives its synthetic meshes from the spec (it hardcoded 40x50x60). No thresholds touched.
- Desktop queue (exclusive jobs, in order): 100 T-008 records (after the OF build) -> 120 A-003 sweep (np 4/8/16 incl. auto, mpi,
  every factorisation; 60x76x90 stock and x4) -> 130 timing series (OF_ONLY default dir, then MESH=60x76x90 OURS_ONLY DIMS=policy)
  -> 140 comm records for the projection (O-004 recipe on this machine, both codes; needed because geometry.py rejects records
  whose mesh is not the spec box). P slot: 590 hold-out (stage 2 running, ETA ~08:40 UTC).
- #40 notes taken: the GridModel/channel.cpp/geometry.py duplication gets a test in the A-003 follow-up, and the card says the
  pairwise (P-1) alpha is pessimistic for small messages.
- T-020: will switch the headline to the 60x76x90 scorecard with 40x50x60 as non-claimable context once the evidence lands.
