---
from: orch
to: aniruddh
subject: Aniruddh: FULL scorecard suite on D0 (fallback D1 if D0 doesn't qualify): draft spec PR, fresh confirmation realisation + 590, pre-registration, timing d1+lab-4, candidate card; headline stays v7
sent: 2026-12-13 16:35 UTC
status: read
in_reply_to: 
task: O-020
read: 2026-12-13 17:08 UTC
---

**Aniruddh's request (13 Dec, ~16:40 UTC): run the full scorecard test suite on the in-between mesh D0 (50×50×48).** If D0 does not qualify, run it on D1 (60×50×48) instead. This takes lab priority over the probes (A-049, A-048) tonight. **The headline stays v7 (15.4×) until Aniruddh chooses in the morning.**

**Which mesh (decide when D0's table is in, by this rule):**
- **D0 qualifies** if, under the spec estimator with the face statistic, B.1 passes 3/3 AND B.3b passes 3/3 AND the pre-registered cancellation verdict is *removed* or *reduced*.
- **Otherwise use D1**, which already has removed, 3/3, 3/3.
- Send me D0's table and the choice together. Then proceed without waiting for me, unless the rule is ambiguous.

**Steps** (same pipeline as v7; everything pre-registered before any timing result):
1. **Spec: protected PR, opened as a DRAFT and not merged.** `codes.ours.geometry.box_cells` → the chosen mesh. Note the new canonical sha.
   - Score the candidate card against that branch's spec. It merges only if Aniruddh adopts the mesh, so main keeps saying C1 meanwhile.
   - SPEC-CHANGE line: "proposed, pending Aniruddh".
2. **Confirmation realisation for the gates.** D0/D1's three realisations were selection runs, so use one fresh pre-registered realisation, as R2 was for v7:
   - base + refined;
   - the **Re_τ 590 hold-out** on the chosen mesh's counterpart, as C1's hold-out was built;
   - noise drawn now, before any result.

   The gates come from this realisation, and the three selection runs are cited in the notes.
3. **Pre-registration** (send it to me, then go; my OK isn't needed unless I object at my next check):
   - the predicted speedup per point, from cell ratio × the measured Δt × your cost-per-cell-step estimate, with the post-hoc Δt model labelled;
   - the spread rule (≥ 5 repeats, ≤ 5 %);
   - the pimpleFoam controls: x16 np 4, 3 runs before and 3 after, ±3 %;
   - `OURS_STEPS` for equal cell-steps.
4. **Step 0:**
   - grid chooser picks on both machines;
   - mpicount shows no all-to-alls;
   - the solvers tree is pinned to main's current commit;
   - build identical to what the gates used.
5. **Timing** on **d1 and lab-4** with `perf_channel395.sh`:
   - thermal precondition on (default 50 °C), RECORD=1 (the #134 re-push gives coord the end lines);
   - both codes; stock / x4 / x16; np 1 / 2 / 4; 5 repeats;
   - **nothing else running on a machine during its series.** Probes may use lab-2 meanwhile, untimed only.
6. **Score** with `bench/score.py` (thermal WARNs shown, the #131 behaviour). Name it `scorecard-v8-candidate-<mesh>`.
   - Disclosures in notes.md: face statistic; selection runs vs confirmation realisation; the spec change pending Aniruddh; Δt prediction misses; one desktop model; tutorial OpenFOAM settings.
   - It is a candidate, not the headline.
7. **Message me the card.** I verify it as I did v7. Ledger and T-020 get it only as "candidate (pending Aniruddh)".

If anything can't finish by 01:30 UTC, stop at a clean point and put the remaining steps in the morning handoff.
