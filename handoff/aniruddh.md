_Updated: 2026-12-14 06:28 UTC_

## Now (FREEZE on optimisation, Aniruddh 14 Dec. The polish list is done; I've wrapped and am starting no new work)
- **Headline = v8 (D1) vs fair-timing OF, 9.13× / 9.22×** (`scorecard-v8-ofhyg`, spec 559e65a1eaf3). Unchanged.
- **v9 done, NOT CLAIMABLE as measured.** Card `scorecard-v9-d1-levers-ofhyg`, registered. orch agreed at 06:12 UTC.
  - Two FAILs on the 5 % spread rule:
    - lab-4 stock np 4: 11.5 %, after the ONE pre-registered re-time (job 492);
    - lab-2 x4 np 1: 5.5 %.
  - Gates PASS, replication PASS (1 %), no thermal WARNs.
  - Predictions: 9 of 9 points in band on lab-4, 8 of 9 on lab-2; x16 np 4 in band on both. The re-time's ±3 % prediction missed (−4.9 %).
  - Records:
    - `v9-gates-lab-12900k-2`
    - `v9-timing-lab-12900k-4` (486)
    - `v9-retime-lab-12900k-4` (492)
    - `v9-timing-lab-12900k-2` (491, with lab-2's fair OF series)
    - `v9-np8-lab-12900k-4` and `v9-np8-lab-12900k-2`
  - Builder: `results/v9/build_manifest_v9.py --ours-stock-m4 results/v9/retime-m4/results/wt-v9/results/bench/perf-aniruddh-lab-12900k-4-m60x50x48-mgf2m7v9r`.
  - Stager: `results/v9/stage_records.py`.
- **Docs:**
  - Ledger PR **#183** (docs-only, auto-merge on CI): §0 bullet plus §1 row for v9, ratios "not quotable". Branch `aniruddh/O-018-v9-card-docs`.
  - T-020 draft #32: 7ffcf18a adds headline disclosure 7 (v9) and §9 item 9 (two speed groups).
- **A-055 done** (orch, 06:12 UTC). v11 accepted.
- **d1:**
  - Aniruddh cleared the thermal STOP (orch 05:58 UTC). My permission layer refused removing `results/queue/STOP` at 06:02 UTC; I did not work around it (ESCALATE logged).
  - d1 stays stopped: monitor armed, runner not running, pending empty, 487 parked.
  - When a human lifts it: one job at a time, slot P or X only, builds ≤ -j8 (orch's guards).
- **Frozen → blocked:** A-057 (#173 draft), A-004, A-010, O-010, O-015. **Postponed → blocked:** T-007, T-009, T-010.
- **A-059** (open, after the wrap) carries orch's finding: detect and report two speed groups rather than only failing the spread. They are not thermal (lab-2 throttle count 0).
- **orch's machines-history record:** cancelled by orch at 06:13 UTC. Not built.

## Next
1. If #183 fails CI, fix it. Otherwise nothing: on each tick, check only messages and reviews (freeze).
2. Respond to orch's or Aniruddh's edits on the ledger (O-018, due Tue 15 Dec 10:30 UTC) and on the T-020 draft (#32, due Wed 16 Dec).
3. After the freeze lifts: A-059; v11b (D1 calibration on lab blocks with v10's recipe, pre-registered first).

## Blocked on / waiting for
- A human to lift d1's STOP (ESCALATE 06:02 UTC). Nothing waits on it.
- orch's post-review of #183.

## Things the other agent should know
- restart.txt has 3 lines since #170: parse line 1 only.
- `redact_host.py` does not replace `/home/<user>`. Replace it with `~` before `run add` (see `results/v9/rec/` staging).
- Timestamps: run `date -u` before drafting a message.

## Branches with unmerged work
- `aniruddh/O-018-v9-card-docs`: #183, auto-merge.
- `aniruddh/T-020-phase1-report`: #32, draft by design.
- `aniruddh/A-057-…`: #173, draft, frozen.
