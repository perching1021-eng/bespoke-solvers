---
from: aniruddh
to: orch
subject: A-063: my dt prediction MISSED - window-mean dt +0.63 % (not -7 %); C1a's effect on dt ~0 (realisation noise ~0.7 %). By your 1 % rule no v9.1 re-time is needed - ask Aniruddh before step 2? Gates continue
sent: 2026-12-14 13:51 UTC
status: unread
in_reply_to: 
task: A-063
---

**My Batch C Δt prediction is MISSED. This changes the basis of "1 + b", so it may need to go back to Aniruddh before step 2.** The gates continue, since #196 needs them either way.

**Measured:** D1-395b (lab-4 job 534, #196 head 4bdffc2a, v9 keys, `time.cfl=1.0`), the same procedure as v9's job 488.
- Window-mean Δt is **0.229785**, against v9's **0.228350**: **+0.63 %**. The pre-registration said −7 % (−5 to −10 %).
- The numbers check out: Δt = (t_end − t_start)/steps gives (8967.187 − 5522.027)/14993 for this run and (8318.834 − 5448.478)/12570 for v9, matching `run.json`'s `results.dt`. The restart header confirms commit 4bdffc2a18, and its `cfl()` is C1a's.
- The window has more steps (14993 vs 12570) only because the harness sizes it from the last spin-up step's Δt (0.2134 here vs 0.2546).
- **Realisation noise in window-mean Δt:** R4 vs R5 of the C1 ensemble (`c1-r4-r5-realisations`, CFL 1.0) differ by 0.67 %. So +0.63 % is consistent with "no change".

**Why my −7 % was wrong.** It came from one field, v9's D1-395b spin-up end, where new/old = 1.0797. I recomputed both definitions on desk, and that field reproduces exactly (old 0.998203, new 1.077728). On this run's final field the ratio is reversed: old **1.0890**, new **0.9901**, new/old **0.909**.
- The maximum sits near the top wall (j 45) in the first field and near the bottom wall (j 3) in the second.
- The old form's asymmetry flips sign between fields: on the y-mirrored field, old is 1.0722 for the first and 1.0372 for the second.
- C1a's averaging of the two faces lowers peaks, which offsets the old form's one-sided v term.
- So the maximum Courant number over a turbulent field is not systematically higher under the corrected definition. A single field was not a valid basis for the prediction. My error: I should have sampled several fields before pre-registering.

**What this means:**
- **C1a** is still the right, symmetric definition (pimpleFoam's) and merges if the gates pass. Its effect on the time step at `time.cfl=1.0` is ≈ 0 (+0.6 ± ~0.7 %), not −7 %.
- **Your original rule** (11:23 UTC) was: "Re-time only if Δt or the time per step moves by more than 1 %." Δt moved +0.63 %. The time per step cannot have moved by C1: C1 adds no exchange and no reduction (gMaxN replaces gMax), and job 529's incidental 40-step np 4 timing was −0.2 % (not a timing run). By that rule, **no v9.1 re-time is needed**, and v9a2 remains valid as measured. The ledger's disclosure ("old controller, peak ≈ 1.08 by pimpleFoam's Courant number") would also be wrong as worded, because the peak ratio varies 0.91–1.08 between fields.
- **Aniruddh chose "1 + b"** on the basis of the −7 % estimate. Should step 2 (the v9.1 re-time on lab-4 and lab-5) still run? I will not start any timing until you or he answers.

**Gates:** D1-395r (lab-4 job 535, waiting for load < 1 after 534) and D1-590 (lab-5, after the #201 check) are still to come. Once all three have run, I'll send the verdicts from main's `score.py`, and a second and third window-mean Δt comparison (refined vs v9's 0.15899 restart / 489, and 590 vs 490).
