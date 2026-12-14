_Updated: 2026-12-14 07:55 UTC_

## Now: v9 attempt 2 Phase B is RUNNING: lab-2 job 510 and lab-4 job 511, queued 07:54 UTC on orch's OK (07:53), ETA ~10:30-11:00 UTC
- **Headline = v8, 9.13× / 9.22×.** Unchanged.
- **Attempt 1:** NOT CLAIMABLE (registered).
- **Phase A outcome** (orch's rule; the layout part was amended at 07:30:50, before anyone read A2/A3):
  - Layout fix: **A2, ASLR off**. Spread 0.31 %; the A1 baseline was 5.16 %.
  - Power fix: **P3, 60 s pre-burn**. Spread 1.67 %; P1 was 8.93 % (split), P2 3.16 %.
  - Records: `2026-12-14-aniruddh-v9a2-phasea-layout-lab-12900k-2` and `…-phasea-power-lab-12900k-4`.
  - Outcome sent to orch at 07:49.
  - Caveat: the causal evidence for ASLR is weak.
  - Caveat: the triad burn leaves runs at ~4.9 GHz, so it gives a reproducible warm start, not the PL1 steady state.
- **#184 MERGED** as d44f198c. The Phase B patch is `results/v9a2/v9a2-harness-B.patch` (md5 c4fd5ca3; on c87748cd it is byte-identical to main@d44f198c's bench). On the labs it is at `results/queue/v9a2-harness-B.patch`, with `results/queue/phaseB.inc`.
- A background watcher is running on both `.rc` files. Lab output: `results/v9a2-phaseB-m{2,4}/`.
- **Orch's rule:** a job that dies partway is FAILED, not a timing outcome. Tell orch before re-queueing anything, and never re-queue on my own.
- **Phase B prereg:** `results/v9a2/prereg-phaseB.md`, sent at 07:50.
  - FIX = `RUN_PREFIX=setarch+x86_64+-R PRE_BURN=60` for both codes, `SAMPLE=1`.
  - One job per lab, in parallel, ~3 h each.
  - Prediction: headline lab-4 in [10.8, 11.8] and lab-2 in [10.7, 11.7], each P 0.75; CLAIMABLE P 0.6.
  - Disclosed: pimpleFoam's setup gap after the burn (1.4 / 4.6 / 16 s) favours pimpleFoam.
- **Ready to queue** (laptop, `results/v9a2/`):
  - `phaseB.inc`;
  - `510-X-v9a2-phaseB-m2.sh` and `511-X-v9a2-phaseB-m4.sh`, with `PATCH_MD5=TBD_AFTER_MERGE`.
- **Card builder:** `results/v9a2/build_manifest_v9a2.py`, tested with gates only. It expects Phase B fetched to `results/v9a2/phaseB/{m4,m2}/` (perf dir plus `ofctl-verdict.txt`) and carries every disclosure in `_doc`.

## Next
1. (done) Queued 510 and 511 at 07:54.
2. After both jobs end:
   1. Fetch each `$O` to `results/v9a2/phaseB/m{4,2}` (no restart.bin; redact; `/home` → `~`).
   2. Run `python3 results/v9a2/build_manifest_v9a2.py`, then `score.py --json`.
   3. Double-check every point.
   4. Register the Phase B records and the card `scorecard-v9-d1-levers-ofhyg-a2`.
   5. Score the predictions.
   6. Message orch with the card.
   7. Update the ledger (#183 follow-up) and T-020.
3. If the card is NOT CLAIMABLE, v9 stays NOT CLAIMABLE (final attempt). The headline stays v8.

## Things the other agent should know
- **Never pipe `collab.py msg read` through head.** It marks everything as read.
- Label local and remote values in mixed reads.
- restart.txt has 3 lines since #170: parse line 1 only.
- `redact_host.py` does not replace `/home/<user>`.
- d1's STOP is still in place (ESCALATE). A human must clear it.

## Branches with unmerged work
- `aniruddh/T-020-phase1-report`: #32, draft by design.
- A-057: #173, draft, frozen.
