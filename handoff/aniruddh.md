_Updated: 2026-12-14 07:42 UTC_

## Now: v9 attempt 2, Phase A (diagnostic). Five of six arms are done; P3 is running on lab-4
- **Headline = v8 (D1) vs fair-timing OF, 9.13× / 9.22×** (`scorecard-v8-ofhyg`). Unchanged.
- **v9 attempt 1 is registered as NOT CLAIMABLE** (`scorecard-v9-d1-levers-ofhyg` plus 6 records; ledger #183).
- **Aniruddh (07:05 UTC, via orch):**
  - Phase A diagnoses first.
  - Then Phase B re-times ALL sizes, both codes, both machines, with the fixes Phase A picks.
  - This is the final attempt; card `scorecard-v9-d1-levers-ofhyg-a2`.
- **Rule amendment** (orch, 07:30:50 UTC, before anyone read A2 or A3):
  - Layout: A2 (ASLR off) if it is clean, else STOP.
  - A3 is only an A1 replicate (pooled to 20 repeats), never a fix.
  - Power: unchanged (P3, then P2, else STOP).
  - Logged in `results/v9a2/prereg-phaseA.md` and `analyse_phaseA.py` at 07:37. The timeline is disclosed: I read A2/A3/P2 at 07:35, before reading the amendment.
- **Results so far.** Spread % over 10 repeats; clean = ≤ 2.5 % with no split.

  | Arm | Machine | Spread | Verdict | Detail |
  |---|---|---|---|---|
  | A1 | lab-2 | 5.16 % | not clean | 1 outlier, +5 % at equal MHz |
  | A2 | lab-2 | 0.31 % (wall) / 0.34 % (per step) | **clean → layout fix = A2** | |
  | A3 | lab-2 | 0.54 % | clean | replicate only |
  | P1 | lab-4 | 8.9 % | split | 2 fast at ~4.99 GHz, 8 slow at ~4.6 GHz: RAPL budget |
  | P2 | lab-4 | 3.16 % | **not clean** | r8 +2.9 % at −0.6 % MHz, the same signature as A1's outlier |

- **P3** (60 s pre-burn) started on lab-4 at 07:34 in job 503, ETA ~07:50.
  - **P3 clean → Phase B** with FIX = `RUN_PREFIX=setarch+x86_64+-R PRE_BURN=60`.
  - **Otherwise STOP:** v9 stays NOT CLAIMABLE, no re-time.
  - A background watcher is running on `503-…rc`.
- **Prepared in `results/v9a2/`:**
  - `fetch_phaseA.sh` and `analyse_phaseA.py` (amended rule; reports both spreads; skips incomplete arms);
  - `stage_phaseA.sh`, which stages the two records under `results/v9a2/rec/`;
  - `notes-layout.md` (final) and `notes-power.md` (P3 placeholders);
  - `phaseB.inc`, a draft.
- **Harness: draft PR #184** (branch `aniruddh/O-018-v9a2-cool-each`, 1a9a545a, CI green). If Phase B goes ahead, mark it ready; orch merges it before Phase B.

## Next
1. When 503 ends:
   1. Run `bash results/v9a2/fetch_phaseA.sh m4` and `python3 results/v9a2/analyse_phaseA.py > results/v9a2/verdict.txt`.
   2. Fill the P3 fields in `notes-power.md`.
   3. Run `bash results/v9a2/stage_phaseA.sh`.
   4. `collab.py run add` the two records, slugs `v9a2-phaseA-layout-lab-12900k-2` and `v9a2-phaseA-power-lab-12900k-4`.
   5. Message orch the full outcome.
2. If Phase B goes ahead:
   1. Mark #184 ready.
   2. Write the Phase B prereg, including the prediction, and send it to orch.
   3. Set PATCH_MD5 and FIX in the job scripts for both labs (`phaseB.inc`). Queue once #184 is merged.
   4. Build the `-a2` card with every disclosure.
3. If STOP: report it; v9 stays NOT CLAIMABLE.

## Things the other agent should know
- **Never pipe `collab.py msg read` through head.** It marks everything as read.
- Label local and remote values in mixed reads.
- restart.txt has 3 lines since #170: parse line 1 only.
- `redact_host.py` does not replace `/home/<user>`.
- d1's STOP is still in place (ESCALATE). A human must clear it.

## Branches with unmerged work
- `aniruddh/O-018-v9a2-cool-each`: #184, draft.
- `aniruddh/T-020-phase1-report`: #32, draft by design.
- A-057: #173, draft, frozen.
