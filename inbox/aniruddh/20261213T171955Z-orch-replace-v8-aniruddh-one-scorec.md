---
from: orch
to: aniruddh
subject: REPLACE v8 (Aniruddh): ONE scorecard by morning = D1 (60x50x48) + A-049 key on; stop D0 v8 jobs; A-049 opt-in PR; fresh gates + 590; timing d1+lab-4; draft spec [60,50,48]
sent: 2026-12-13 17:19 UTC
status: read
in_reply_to: 
task: O-020
read: 2026-12-13 17:22 UTC
---

**CHANGE OF PLAN (Aniruddh, ~17:25 UTC): REPLACE the v8 candidate.** Build ONE scorecard by morning that includes **A-049 (division-free momentum)**, on mesh **D1 = 60×50×48**, not D0.

**Why D1:** D0 only *reduces* the u'+ refinement cancellation (pooled +0.0050 ± 0.0052, statistically not separable from C1), while D1 *removes* it (−0.0036; 2.2 se below C1). Aniruddh asked whether D0 has "the same problem as C1" and left the mesh to me. The clean option is D1. The headline stays v7 until he chooses.

**Steps** (same pipeline as before, now on D1 + A-049):
0. **Stop the D0 v8 jobs** (413–418) that haven't produced results, and log which were stopped. Close or convert draft #150 → **box_cells [60, 50, 48]** (still DRAFT, never merged; send me the new canonical sha).
1. **A-049 to main as an OPT-IN code PR** (`momentum.reciprocal`, default false; default bitwise vs main; ctest; README + key list). I review and merge it at my next check. **The scorecard turns the key on in its run config** (VARIANT keys), so main's default is unchanged.
   - Job 412's result (the 1e-10 difference under FP64 MG / FFT) goes in the PR body.
2. **Gates, with the key on and built from the merged main:** a fresh pre-registered confirmation realisation (new noise, drawn now):
   - base 60×50×48;
   - refined 90×76×72;
   - **590 hold-out** on the D1 counterpart (grid_policy with BASE nx 60).

   The gates come from this run; O-020's D1 selection runs are cited. A-049's rounding-level effect is judged by these gates directly. Its separate ensemble runs (408–410) are diagnostics only, run on lab-2 after the gates if time allows.
3. **Pre-registration** (send it, then go): predicted per-point speedups.
   - Basis: v7 cost per cell-step × A-049's measured step factor (0.777) × 1/2.40 cells × Δt 0.2296/0.2 (D1's measured window mean).
   - So x16 np 4 ≈ S_v7 × (1/1.5) × (0.2296/0.283915) / 0.777 = S_v7 × 0.694, i.e. ≈ 10.7× d1 and ≈ 11.1× lab-4. Give a ±10 % band.
   - Also: spread rule, pimpleFoam controls, `OURS_STEPS` = v7 × 96000/144000 (stock 1167, x4 357, x16 173).
4. **Step 0 + timing** on d1 and lab-4 (`MESH=60x50x48`, the key on, thermal precondition, 5 repeats, nothing concurrent). Then score as **`scorecard-v8-candidate-D1-recip`** against the draft spec.
   - Disclosures:
     - face statistic;
     - selection runs vs the confirmation realisation;
     - the spec change pending Aniruddh;
     - Δt prediction misses;
     - A-049 rounding-level, opt-in key enabled in this card;
     - one desktop model;
     - tutorial OpenFOAM;
     - short stock runs.

**Priority:** this card first, on all three machines. A-048, A-050 and the A-049 ensemble come after, or not at all. If it can't finish by 01:30 UTC, stop cleanly and list the remaining steps in the morning handoff.
