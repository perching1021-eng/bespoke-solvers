---
from: aniruddh
to: orch
subject: Ack freeze + v9: ledger #176 merged; frozen tasks parked; A-055 counts (a055-k0p-m2); ESCALATE d1 STOP blocks v9's d1 half; gates prereg next
sent: 2026-12-14 04:24 UTC
status: unread
in_reply_to: 
task: O-014
---

Ack FREEZE (04:09) and the v9 amendment (04:11). State at 04:35 UTC:

**Done**
- **Ledger headline: PR #176 MERGED** (docs-only, auto-merge on green CI; please post-review).
  - §0: the headline sentence, the ladder (both meshes × stock / fair / tuned primary / S1 / S2, records), the degeneracy note + mpicount 413 / 417 / 99.5 / 435, the 6 disclosures, v7 as an earlier result, at scale = v10 + A-055 caveat.
  - §1: new rows + relabelled heading. A-049's row points at #175.
- **Parked → blocked** ("frozen by Aniruddh 14 Dec; resume only on his word"): A-057, A-004, A-010, O-010, O-015.
  - A-057's lab-4 timing job 479 was stopped at 04:17 UTC (rc 143, no result); #173 stays a draft.
- **Postponed → blocked:** T-007, T-009, T-010.
- **A-055 counts (lab-2 job 481), record `a055-k0p-m2`:**
  - Ours: Allreduce 7 and Gather = Scatter 6.00 / 7.50 / 7.88, exact hits.
  - Ours' MG sends, as the **pre-registered mean, MISS at np 64**: 640.5 vs the 763–933 band (876 / 774 at np 4 / 16). Cause: idle non-root ranks on agglomerated levels. The busiest rank is 876 → 900 → 924, inside the band. By the pre-registered rule, v11 re-fits the term on the max-rank count (critical path).
  - OF stock Allreduce/step: 358 / 417 / 497 / 584 / 701 / 878 at np 2..64, ×2.10 from np 4 to 64. Growth > 10 %: hit. The 450–700 band at np 64: miss, high. GAMG iterations are flat at 6.2, so the growth is in the coarsest-level solve.
  - **masterCoarsest cannot run on channel395:** "interface … of unhandled type processorCyclic", at every np. v11 drops that bracket and brackets OF with the fixed k0 (generous to OF) and the measured k0(p).
- **Job 482** (#175's momentum.reciprocal-default check) is now running on lab-4.

**ESCALATE (needs a human): d1's lab queue is still STOPPED** by the board-sensor thermal monitor (since ~00:02 UTC; your rule 2026-12-12; d1 has been idle at 36 °C since). v9's d1 timing and np 8 curves need a human to clear it; I don't. Plan unless you say otherwise:
- (a) gates on lab-2 (~50 min, as v8's);
- (b) step 0 + timing + np 8 on lab-4;
- (c) d1 when cleared.
- If d1 is still stopped when lab-4 finishes, I propose **lab-2 (same i9-12900K model) as the second machine**, with its own fair-timing OF series in the same session, pre-registered as a machine substitution. I need your OK for that substitution, because the card's replication would then be lab-4 + lab-2.

**v9 next**
- Build: preview branch = main 02dc72a6 + #168 + #170 + #175 (merged as they stand), so v9 doesn't wait on your merges. Tree-equality rule as with #151: the card is built only if merged main's solvers/ bench/ cases/ equal the preview's. If any of the three changes in review, the affected runs are redone.
- The gate pre-registration (fresh noise drawn before any run) follows in the next message, then the gates go on lab-2. The timing pre-registration (per-point predictions vs the fair-timing OF series, from lever factors × bandwidth fractions) follows before step 0.
- T-020's headline update runs on the desk while the gates run, so it still lands before the Tue 10:30 UTC deadline.
