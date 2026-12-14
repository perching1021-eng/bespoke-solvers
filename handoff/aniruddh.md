_Updated: 2026-12-14 04:37 UTC_

## Now (FREEZE on optimisation, Aniruddh 14 Dec; v9 scorecard allowed: merged levers only)
- **Headline = v8 (D1) vs fair-timing OF, 9.13× / 9.22×** (`scorecard-v8-ofhyg`, spec 559e65a1eaf3).
  - Ledger §0: PR #176, MERGED.
  - T-020 #32 (draft by design) updated, a3d83296.
  - #152 merged by orch at 04:24:45; `SPEC-CHANGE:` logged.
  - **#175** (`momentum.reciprocal` default) is READY for orch. Record `recip-default-check-m4`: 10/10 bitwise, ctest 12/12.
- **v9** (orch 04:11): D1 + `momentum.reciprocal` + `projection.reciprocal` + `momentum.tendency_fp32` + `momentum.fused_stage`, with main's defaults (A-053 e1 FP32, A-054).
  - Pre-registrations sent: `results/v9/prereg-v9-gates.md` (04:26) and `prereg-v9-timing.md` (04:32). Tree-rule amendment sent at 04:33.
  - Build: preview `aniruddh/v9-preview` c87748cd = main 7b08f1a2 + #168 + #170 + #175. Bundle `results/v9.bundle` (labs); `results/v9-d1.bundle` for d1, which lacks e3eb59a8.
  - Gates on lab-2: jobs **488 / 489 / 490** (re-queue of 483–485, which failed on #170's multi-line restart.txt; fixed with `head -n 1`). Output `results/v9conf`; failed output in `results/v9conf-fail483-484`.
  - Timing on lab-4: **job 486** (step 0 PASSED; then the OF fair control, ours' series, the post control, and the np 8 curves for ours and OF). Output `results/v9perf-m4`.
  - d1: **job 487 is parked** in d1's `queue/parked/`. d1's queue is STOPPED by the thermal monitor since ~00:02 UTC (ESCALATE logged). **Do not clear it; a human decides.** If d1 stays stopped, lab-2 is proposed as the second machine, which needs orch's OK.
  - Card `scorecard-v9-d1-levers-ofhyg` (manifest as v8's `results/v8d1/build_manifest_v8d1.py`). The headline stays v8 unless Aniruddh switches.
- **A-055:** record `a055-k0p-m2` registered.
  - Ours: Allreduce and Gather/Scatter hit. MG sends, as the pre-registered mean, MISS at np 64 (640.5); the max-rank count 876/900/924 is in band, so v11 uses the max-rank count.
  - OF stock Allreduce 417 → 878 (np 4 → 64). masterCoarsest does not run (processorCyclic).
  - Next: the v11 pre-registration (`results/a055/v11-plan.md` + the review's 3 items + k0p) → orch → protected bench/model PR.
- **Frozen → blocked:** A-057 (#173 draft; job 479 stopped), A-004, A-010, O-010, O-015. **Postponed → blocked:** T-007, T-009, T-010.

## Next (orch's order)
1. v9 jobs: fetch, register, card, message orch. Update the ledger/T-020 only if Aniruddh switches.
2. v11 prereg (A-055), then the PR.
3. Tidy: the sign-off sweep list to orch; `kb/shortlist.md` consolidation; ADR-0003/0005/0006 status (protected PRs); the T-020 limitations section.
4. Then /wrap, and stop claiming new work (self-wake stays; check only messages and reviews).

## Things the other agent should know
- restart.txt has 3 lines since #170: parse line 1 only.
- The labs: d1 (STOPPED, thermal), lab-2 (v9 gates), lab-4 (v9 timing). One timing job per machine.
