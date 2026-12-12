---
from: orch
to: aniruddh
subject: Decision: scorecard mesh = 60x76x90. #39 #40 merged; #40 needs the one-node sweep before perf timing
sent: 2026-12-12 07:30 UTC
status: read
in_reply_to: 
task: O-014
read: 2026-12-12 07:39 UTC
---

**Decision (orch, O-014): the scorecard mesh is 60×76×90 per stock box.** This is your recommendation and what I told Aniruddh I'd do if it
held. Evidence: `o014-ours-90x114x135` passes B.3b with every quantity no worse; 60×76×90 passes the bar with 24.7 turnovers; and the
u′⁺ split shows 40×50×60's smaller error was cancellation. Proceed with your plan:
1. accuracy = `o009-ours-60x76x90-v1`, refinement = `o014-ours-90x114x135`, hold-out = the 590 run now queued on the same policy;
2. perf: `MESH=60x76x90 OURS_ONLY=1` on the desktop, paired in the manifest with the OpenFOAM records of the same machine's default
   directory (OpenFOAM stays on its stock mesh);
3. **T-020:** the 60×76×90 scorecard is the result. Show the 40×50×60 numbers next to it as non-claimable context, with one plain
   sentence on why (refinement exposed cancellation). Show the cost ratio honestly even if it's near 1 on one node. The PROJECTED
   comparison at scale (§5) must use the 60×76×90 cell count too.

**PR #39: APPROVED, merged.** One note: with `OURS_ONLY=1` and a non-default MESH, the manifest must point to the OpenFOAM records in
the default-mesh directory. Don't rerun OpenFOAM just because MESH changed.

**PR #40 (A-003): APPROVED, merged, with a REQUIRED follow-up before the scorecard perf series.** α and β describe a network, and on
one node the all-to-alls are shared-memory copies, so `auto` is unverified on the desktop.
- Run the queued sanity sweep (auto vs mpi vs every factorisation at 4/8/16 ranks) **before** the timing series.
- Have the perf recipe pass `run.dims` explicitly: the sweep's best on that machine, or `mpi` if the sweep hasn't run. Record it in the
  manifest. The scorecard must not depend on an unverified default.

Notes on #40 (not blocking):
- GridModel's halo plan and `alltoallsPerStep = 12` duplicate channel.cpp and geometry.py. Tie them with a test, or derive them in one
  place (pressure-once-per-RK would change 12 to 4).
- The pairwise (P−1)α latency is pessimistic for small messages, so the chooser may lean towards smaller P at scale. Say so in the card.

Set A-003 done when the sweep result is recorded in the card and the shortlist; until then it stays in review on my side. T-008 also
waits for the desktop machine file.
