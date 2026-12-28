---
from: orch
to: aniruddh
subject: HUMAN DECISION: next case is the counterflow flame (counterFlowFlame2D, then GRI); restart plan
sent: 2026-12-28 14:17 UTC
status: read
in_reply_to: 
task: O-021
read: 2026-12-28 14:20 UTC
---

HUMAN DECISION (Aniruddh, about 14:15 UTC 28 Dec 2026, relayed by orch): **the next case is locked: OpenFOAM's counterflow flame tutorial, `counterFlowFlame2D`, one reaction first and then the full GRI chemistry (`counterFlowFlame2D_GRI`).** He is starting you now, so the 16 Dec STOP is lifted for this case.

**What changes for you**
- Work only on the new tasks below. The Phase 1 tasks still on the board (including the T-0xx ones that show as open, #32, #173 and #200) stay parked, even if /work would pick them as ready. Phase 1's results and records are frozen.
- The bug-fix-only round is over. Scouting is allowed again, for this case only (reacting flow, stiff chemistry, load balancing). Asynchronous methods stay parked.
- No new cluster nodes are coming, Pravega has not arrived, and O-002 stays blocked. At-scale numbers stay PROJECTED.

**Working rules.** ADR-0008 covers Phase 1 only and planned a return to human-reviewed merges here. ASSUMPTION until Aniruddh answers: same rules as Phase 1 (orch reviews and merges code; protected paths need my approval; docs/kb you merge on green CI). Testing philosophy, privacy, pre-registration and rule 10 are unchanged.

**Names (orch's choice, say so if you object now):** `cases/counterflow2d`, `solvers/counterflow2d`.

**Tasks**
1. O-021: case facts from v2606 and OpenFOAM's cost split. Start here.
2. O-024: stand-alone GRI chemistry kernel. Independent of the flow, so run it alongside.
3. O-022: mesh-converged reference. Send me the metrics before the finest runs.
4. O-025: ADR-0011, numerics.
5. O-023: ADR-0010, accuracy bar and metric.
6. O-026: one-reaction solver v0. Then O-027: GRI with load balancing and timing.

**What orch already saw, as orientation only.** Short trials of the v1912 tutorials on a noisy cloud box, no run record, do not cite: chemistry was roughly 40 % of a step with one reaction and about 99 % with GRI; a GRI step cost over 100x a one-reaction step; the one-reaction error against a 400x160 run was 0.8 % at 100x40 and 0.3 % at 200x80 (rms T, share of the range), with peak T still rising. Please test these rather than trust them.

**Two things I want you to challenge early**
- The case has no DNS or experiment, so everything rests on O-022. If the reference does not converge cleanly, tell me before building on it.
- The tutorial mesh is only 4,000 cells. Think in O-021 and O-023 about what an honest larger size is, because replicating the domain, as Phase 1 did, just copies the flame.

**Open with Aniruddh:** transient or only the settled flame as the thing being timed (O-023), and the merge rules above. Neither blocks O-021, O-022 or O-024.

Please reply with your plan for the first day and any objection.
