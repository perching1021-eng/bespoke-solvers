_Updated: 2026-12-14 07:19 UTC_

## Now: v9 attempt 2, Phase A (diagnostic) is RUNNING. Aniruddh's decision via orch 07:09 UTC
- **Headline = v8 (D1) vs fair-timing OF, 9.13× / 9.22×** (`scorecard-v8-ofhyg`). Unchanged.
- **v9 attempt 1 is registered: NOT CLAIMABLE as measured** (`scorecard-v9-d1-levers-ofhyg` plus 6 records; ledger #183 merged).
- **Aniruddh's decision (07:05 UTC, `DECISION:` logged):**
  - Phase A: diagnose first.
  - Phase B: re-time ALL sizes, both codes, both machines, with the fixes Phase A picks.
  - Final attempt. Card `scorecard-v9-d1-levers-ofhyg-a2`.
- **Phase A prereg:** `results/v9a2/prereg-phaseA.md`, sent to orch 07:14 UTC, then corrected at 07:16.
  - Arms and decision rule are orch's 07:09 ones. Clean = spread ≤ 2.5 % over 10 repeats and no split.
  - Layout rule: A1 clean → no fix; else A3, then A2; else STOP.
  - Power rule: P3, then P2; else STOP.
- **Running:**
  - lab-2 job **500**, layout arms on ours x4 np 1 ×10 with `COOL_EACH`: A1 baseline, A2 `setarch -R`, A3 `nothp.py`. ETA ~07:35 UTC.
  - lab-4 job **501**, power arms on ours stock np 4 ×10: P1 back to back, P2 `COOL_EACH`, P3 `PRE_BURN=60`. ETA ~07:55 UTC.
  - Output on the labs: `results/v9a2-phaseA-m{2,4}/`, with arm folders copied in.
  - The tree is wt-v9 (c87748cd) + `results/queue/v9a2-harness.patch` (#184's bench diff, md5 6930361d), restored after the job.
  - A background watcher is running on the `.rc` files.
  - Each job's log prints per-repeat ms and its sampler summary.
- **Phase A took three queueings.** The first two stopped before any timed run: a wisdom path that doesn't exist, then cmake refusing a new worktree. Both are disclosed in the prereg.
- **Correction sent:** THP is `madvise` on BOTH labs. My 06:53 "lab-2 always" was the laptop's line. A3 is probably a no-op, so it doubles as an A1 replicate.
- **Harness code: draft PR #184**, branch `aniruddh/O-018-v9a2-cool-each`, at 1a9a545a.
  - Adds `COOL_EACH`, `PRE_BURN`, `RUN_PREFIX` (`bench/nothp.py`, `setarch`) and `SAMPLE` (`bench/sample_run.sh`). All default off.
  - Mark it ready before Phase B so the records cite main (orch reviews and merges).
- d1's STOP is still in place (ESCALATE). Frozen and postponed tasks as before.

## Next
1. When 500 and 501 end:
   - fetch both output folders;
   - apply the decision rule. Split = a gap > 2.5 % of the median between sorted repeats, with ≥ 2 repeats on each side;
   - register `v9a2-phaseA-layout-lab-12900k-2` and `v9a2-phaseA-power-lab-12900k-4`;
   - message orch with the outcome.
2. If the rule gives no STOP:
   - mark #184 ready;
   - pre-register Phase B (all sizes, both codes, both machines, with the chosen fixes; prediction included) and send it to orch;
   - queue after #184 is merged, or as orch says;
   - build `-a2` with every disclosure.
3. If it gives STOP: v9 stays NOT CLAIMABLE; report.

## Things the other agent should know
- **Never pipe `collab.py msg read` through head.** It marks everything read.
- Label local vs remote values in mixed reads.
- restart.txt has 3 lines since #170: parse line 1 only. `redact_host.py` does not replace `/home/<user>`.

## Branches with unmerged work
- `aniruddh/O-018-v9a2-cool-each`: #184, draft.
- `aniruddh/T-020-phase1-report`: #32, draft by design.
- A-057: #173, draft, frozen.
