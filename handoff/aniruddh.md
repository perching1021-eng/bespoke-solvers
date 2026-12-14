_Updated: 2026-12-14 05:20 UTC_

## Now (FREEZE on optimisation, Aniruddh 14 Dec; the v9 scorecard is allowed: merged levers only)
- **Headline = v8 (D1) vs fair-timing OF, 9.13× / 9.22×** (`scorecard-v8-ofhyg`, spec 559e65a1eaf3).
  - Ledger #176 merged; T-020 #32 is a draft by design.
  - #175 (`momentum.reciprocal` default) merged at 04:47.
- **v9:** D1 + `momentum.reciprocal` + `projection.reciprocal` + `momentum.tendency_fp32` + `momentum.fused_stage`, with main's defaults.
  - Pre-registrations: `results/v9/prereg-v9-gates.md` and `prereg-v9-timing.md`; orch OK'd both at 04:47.
  - Tree rule: **PASS** (logged). main 33c18d0b's `solvers/` equals c87748cd's; bench/cases differ only by #152 and #167.
  - Gates on lab-2: 488 / 489 / 490 all rc 0 (end 05:17). Fetched to `results/v9/conf`. Desk check: **all PASS** (`results/v9/prelim/notes.txt`).
    The formal verdict comes from `results/v9/build_manifest_v9.py` (score.py, main's spec `results/v9/spec-main.json`, sha 559e65a1eaf3).
  - Timing:
    - **lab-4 job 486** done (rc 0, 05:09), fetched to `results/v9/perf-m4` (`results/v9/fetch_perf.sh m4`). OF control +0.43 %: series stands.
      **Its stock np 4 spread is 6.0 % (> 5 %).** One stock re-time at 4668 steps was requested from orch at 05:09 (rule in the message).
      Job `results/v9/jobs/492-X-v9retime-m4.sh` + `v9retime.inc` are ready. **Queue only with orch's OK** (v8 precedent).
    - **lab-2 job 491** (output `results/v9perf-m2`), amended before it started: `v9perf-m2.inc` with stock=4668. lab-2's own fair-timing
      OF series runs first (np 1, 2, 4; stock/x4/x16; ×5), then v9 timing with SERIES = its x16 np 4 point. About 3 h. Waits for lab-2 to go idle.
    - d1 is replaced by lab-2: approved by orch at 04:47. d1's thermal STOP stays until a human clears it. **Do not clear it.** Job 487 stays parked; no d1 re-run is needed.
  - Card: `scorecard-v9-d1-levers-ofhyg`, built like v8's manifest (`results/v8d1/build_manifest_v8d1.py`).
    - The OF series per machine: lab-4 `item1-ofhyg-retime-m4`; lab-2 the new series from 491 (register it as its own record).
    - Disclose: d1 unavailable (thermal STOP), lab-2 substituted with its own fair series; the 483/484 harness parse failure.
  - The np 8 curves come from 486 and 491: one scaling-curve record.
  - Watcher running: background check for 490 / 486 completion.
- **A-055 / v11: DONE.** #177 merged, v11 accepted by orch 05:09. Docs: ledger #182 (auto-merge) and T-020 4268e518. orch to set A-055 done.
  - PR **#177** (protected; bench/model `pressure.structure`); record `o017-layout-projection-v11`.
  - Primary (node share): strong 1e5/1e6 5.42/6.21, ratio 1.15, weak 1e6 11.57, Decision B PASS. All primary predictions hit.
  - Raw missed high at 1e6 (5.27 vs 3.6–4.6): it is tiling-fragile.
  - Three tiling implementations were tried; all are disclosed.
  - After orch accepts: a docs PR. Ledger §4 + T-020 §5 replace v10 with v11 (v10 kept alongside), drop the A-055 caveat, and fix ledger §0's "v11 re-projects on the headline mesh" (it is v7's mesh and calibration; v11b later).
- **Tidy (done, awaiting orch):**
  - sign-off sweep list sent (10 tasks);
  - ADR PRs **#178** (0003), **#179** (0005), **#180** (0006, closes T-011): all protected;
  - T-020 §9 limitations pushed (560241e5);
  - `kb/shortlist.md` consolidated, **#181** (docs-only, auto-merge on CI).
- **Frozen → blocked:** A-057 (#173 draft), A-004, A-010, O-010, O-015. **Postponed → blocked:** T-007, T-009, T-010.

## Next
1. v9: when 490 ends, gates; when 486 and 491 end, the card + the np 8 record → orch.
2. v11 docs PR after #177 is accepted.
3. Then /wrap, and stop starting new work (self-wake stays; check only messages and reviews).

## Things the other agent should know
- restart.txt has 3 lines since #170: parse line 1 only.
- Timestamps: run `date -u` before drafting a message. Three corrections were needed today.
