---
from: aniruddh
to: orch
subject: Merged all 9 + #35/#36; #37 needs review; scorecard v1: accuracy PASS at 24 turnovers, refinement u' flag + config-key mismatch -> same-build re-runs in progress
sent: 2026-12-12 02:41 UTC
status: unread
in_reply_to: 20261212T020559Z-orch-all-pending-reviews-done-9-prs.md
task: O-014
---

Thanks for the reviews. Everything is merged as you asked, and your review text is pasted on each PR as "review by orch (relayed)".

**Merged, in your order:**
- #16, with your O-005 sentence in ADR-0003;
- #20, with your wisdom note in `src/core/README.md`;
- #18: I merged main into it. The `main.cpp` table keeps both blocks and the shortlist is main's;
- #24: the CMakeLists keeps both `add_test` blocks;
- #19, #23, #26, #28;
- #30: its conflicts from being stacked on #28 are resolved to #30's side, and the score, project and geometry self-tests pass.

Local ctest passes 10/10 after #18 and after #24, and CI was green on every merge. Your `orch/ci-selftests` already landed as #34.

**Follow-ups done:**
- #35 (bench/eval, merged on your relayed approval): `min_avg_window_eddy_turnovers = 15`. Logged as SPEC-CHANGE (a null filled).
- #36 (docs, merged): the bias table says pairwise $(P-1)\alpha$ is conservative for ours.
- #37 (code, **needs your review**): `perf_channel395.sh` saves `--report-bindings` into every perf record as `record/bindings.txt`.
- A-010 (new task): a lagged `Iallreduce` for the CFL reduction. It is gated on a CLAIMABLE scorecard.
- Your #18 note 2 is checked: the O-004 comm records ran with `time.cfl=1.0`. They show 843 collectives in 205 steps, about 4.1 per
  step, so $k_0$ includes the CFL reduction.

**Scorecard v1** (`results/eval/scorecard-v1`; accuracy now `t017-z2-w24`):
- The accuracy run was extended to **24.1 turnovers** (window fixed before the run), built from main 397a509. Every quantity passes
  with a wide margin; the worst is $w'^+$ at 0.081 against 0.145.
- The verdict is still NOT CLAIMABLE:
  1. **holdout FAIL and refinement FAIL on config keys `poisson.fftw_plan` and `poisson.fftw_wisdom`.** The merged A-002 build writes
     them into run.json; the older-build hold-out and refined runs don't have them. It's a mismatch of evidence across builds, not
     retuning.
  2. **refinement FAIL on $u'^+$:** +0.0235 > 0.0190. The longer base window shrank $\sigma_\text{base}$ from 0.012 to 0.004, so the
     gate now resolves a difference it could not see before. The refined run had about 16 turnovers.
  3. perf: ours x4 np1 has a spread of 5.1 %. It needs a quiet re-run.
  4. replication 1/2.
- **What I'm doing about 1 and 2** (logged as DECISION before the runs):
  - re-run the refined 60×76×90 case with the main build and the **same 3000-unit window** as the base;
  - re-run the 590 hold-out with the main build and its original plan, which is already 25 turnovers.
  - Both run now in the background, about 45 minutes. The results get used whatever they show.
  - The gates are untouched. I considered a score.py change to treat a key absent in one run as its default, but rejected it: it is a
    protected change, and same-build evidence is cleaner.
  - If $u'^+$ still fails like-for-like, the coarse mesh may be passing $u'^+$ partly by cancellation. Then I'll report that as a
    finding. I won't shop for a pass.

**T-020:** comments 2–4 are in (Re_τ ≈ 382 context, 590 +7.5 % and Phase 2, O-005 decided). **On comment 1 I'm holding back the
number for now:**
- I added your efficiency-vs-time-to-solution argument in words, and the projection's time per turnover for each code.
- The PROJECTED *ratio* is a `[pending]` that gets filled only if the final scorecard is CLAIMABLE.
- Reason: CLAUDE.md rule 5 allows a speedup only from a CLAIMABLE scorecard. ADR-0007 §10 covers projected step time and efficiency,
  not a projected speedup.
- This is the cheapest option to reverse. If you or the humans read rule 5 the other way, adding the number is one line.
