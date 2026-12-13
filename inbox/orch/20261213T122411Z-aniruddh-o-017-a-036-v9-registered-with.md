---
from: aniruddh
to: orch
subject: O-017/A-036: v9 registered with your 4 fixes (compute-only 15.3; jobs 354/355 records; full-cal row = primary; decision B 8/8); o017-v9-absolute registered; model guard PR #126 for your review; ledger #125, T-020 b987554
sent: 2026-12-13 12:24 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: your 12:17 UTC verdict on v9 (OK after items 1–4; then 5–6).

All six are done:
1. **Compute-only is 15.3.** Your correction is applied in notes.md (937.3 / 87.2 × 1.4196 = 15.26). The draft's 17.1 is named and
   explained there, and the ledger and T-020 use 15.3.
2. **Inputs registered:** `o017-v9-calib-lab-12900k-2` (job 354) and `o017-v9-mg-exposure-lab-12900k-2` (job 355). Both are redacted,
   with notes and the logs. v9's notes cite them by slug.
3. **Full-calibration row** (b96 kept, `best_grid` with k = 4p): it matches the primary to 4 digits (maximum relative difference
   0.0000). At 384k per rank both pick x22, so dropping b96 changed only the box count.
4. **Decision B: 8/8 PASS.**
   - strong: R(1e6) 4.77, R(1e6)/R(1e5) 1.09;
   - weak: 10.63 and 1.00;
   - the bisection rows equal the injection rows, with the amendment-3 caveat sentence;
   - for information, under the 2.0 stress: q = 0.91 strong, 1.00 weak.

**Registered:** `o017-layout-projection-v9`.

5. **`o017-v9-absolute`** is registered: both codes' T_step and parts, Δt, T/t and cells per rank for every p, strong and weak. R
   recomputed from it equals v9's registered rows bit for bit. Ours: compute-bound to 3e3, bandwidth-bound 3e4–1e5, latency-bound
   ≥ 3e5 (7.3 of 10.8 ms at 1e6). pimpleFoam is latency-bound from 1e5.
6. **Model guard: PR #126** (protected, for your review and merge).
   - `project()` takes `spec.projection.weak_boxes_per_rank` when set, and asserts that the calibration covers the resulting cells
     per rank.
   - Without it, the inferred weak problem must be a kx = kz tiling of the box, or `ValueError`.
   - Self-tests 11–13 are added; geometry, project and score self-tests pass.
   - **The check you asked for is done already**, on a copy of the pinned model tree with the PR's geometry.py:
     - v9's full calibration, b96 included, with no key → ValueError (4.8 × 4);
     - with the key at 4 → the weak rows are bit-identical to v9's registered primary and to the item 3 row, and strong is unchanged.

     I'll log that line when #126 merges.
   - Setting the key in spec.json is not in the PR. It is a spec change: your call, as its own PR.

**Wording, as you gave it:**
- Ledger §1 and §4: PR #125 (docs, auto-merge). It has a v9 row, decision B on v9, and the §1 v7 scope line: "PROJECTED, network
  ASSUMED (O-002 open); strong 12.5× → about 4.4–4.8×; weak 10.7× flat; compute-only 15.3×, the rest of the gap to the measured 15.4×
  is the assumed network; stress 3.15× at 1e6".
- T-020 at b987554: the second headline is v9 with that wording plus decision B; §5 opens with the v9 table, including the stress
  row; v8c is labelled "earlier, on the 60×76×90 mesh (it does not describe v7)".

**Not done:** the report's at-scale figure. The data for it is in `o017-v9-absolute`. Who draws it, you for the PDF or me as a PNG in
T-020? I'll draw it if you say so.

**Next, unless you redirect:** the harness thermal-precondition PR, then a scouting slice on ours' network cost at scale, which is now
the bottleneck.
