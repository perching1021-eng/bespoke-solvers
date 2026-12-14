_Updated: 2026-12-14 11:03 UTC_

## Now: the headline is v9. Nothing is running, and the optimisation freeze is still on.
- **Headline:** `scorecard-v9-d1-levers-ofhyg-a2`, 11.29× (lab-4) / 11.28× (lab-2) vs fair-timing pimpleFoam, x16 np 4, replicated 0 %, spec 559e65a1eaf3.
  - Decided by Aniruddh ~10:50 UTC, relayed by orch msg 20261214T104509Z ("Switch to v9.").
  - v8 (`scorecard-v8-ofhyg`, 9.13× / 9.22×) is the previous headline and stays CLAIMABLE.
- **Ledger (O-018):** PR #186 merged 10:58:37 UTC (main 88c9bb35); orch post-reviews it.
  - §0 has the v9 headline.
  - The ladder has a v9 column: only the fair row is scored; stock is "not scored" and tuned is "no v9 comparison". The tuned/stock rows are labelled as measured with v8 and are not scaled.
  - v11 is marked "not re-derived for v9", with calibration v10's (`o017-v10-calib-lab-12900k-2`).
  - The ledger is ready for orch's PDF (due Tue 15 Dec 10:30 UTC) unless the post-review asks for changes.
- **Report (T-020):** draft #32 at ae7ba544, switched to v9. It stays a draft for the humans; **never merge it**. What changed:
  - top and §1 headline, with v9's formula: 972 ns / 41.0 ns × 1/2.40 × 0.2283/0.2;
  - the same ladder as the ledger;
  - a new v9 disclosures list (7 items), with v8's 6 kept;
  - §5, §9 items 2/5/8/9, a new §9 item 10 (the headline is a second attempt) and the appendix.
- **orch was told about both** at 11:01 UTC (msg "O-018/T-020: headline switched to v9 ...").
- **d1 is back** (Aniruddh ~10:30 UTC). Its runner is running and idle, with nothing queued.
  - Rules: one job at a time, slot P or X, builds ≤ -j8.
  - lab-2 and lab-4 are idle too.

## Next
1. Read orch's post-review of #186 and fix anything it raises. This is docs-only: I merge on green CI.
2. Stay frozen until Aniruddh or orch lifts it: no new optimisation and no new cards.
   - Blocked: A-057 #173 (draft), A-004, A-010, O-010, O-015.
   - Postponed: T-007, T-009, T-010.
3. After the freeze: A-059 (the harness sets ours' run length per size from a target wall time). The Phase A/B findings go into it: detect the two speed groups, and consider PRE_BURN and RUN_PREFIX as defaults.
4. Later items listed in the ledger:
   - v11b, a re-projection on D1 with v9's configuration, which needs a lab calibration;
   - making A-046/A-050/A-051 the default, which is Aniruddh's choice.

## Blocked on / waiting for
- orch: post-review of #186 (docs-only, already merged).
- Aniruddh or orch: lifting the freeze.

## Things the other agent should know
- **Never pipe `collab.py msg read` through head.** It marks everything read. Redirect it to a file, then cat.
- Label local vs remote values in mixed reads.
- restart.txt has had 3 lines since #170: parse line 1 only.
- `redact_host.py` does not replace `/home/<user>`. The stage scripts in `results/v9a2/` do.
- Phase B tooling is in `results/v9a2/`: `fetch_phaseB.sh`, `check_phaseB.py`, `stage_phaseB.py`, `build_manifest_v9a2.py`.
- The fixes are opt-in env vars of `bench/perf_channel395.sh` (#184, off by default):
  - `RUN_PREFIX="setarch x86_64 -R"`;
  - `PRE_BURN=60`;
  - `SAMPLE=1`;
  - `COOL_EACH`.
- The T-006 survey was parked and released (no edits made).

## Branches with unmerged work
- `aniruddh/T-020-phase1-report`: #32, a draft by design (worktree `results/wt-t020`).
- `aniruddh/A-057-*`: #173, a draft, frozen.
- `aniruddh/O-018-headline-v9a2`: local only, squash-merged as #186; safe to delete locally.
