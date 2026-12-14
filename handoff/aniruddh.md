_Updated: 2026-12-14 07:53 UTC_

## Now: v9 attempt 2. Phase A is DONE and cleared Phase B. Phase B prereg sent to orch at 07:50 UTC; waiting for their OK and the #184 merge
- **Headline = v8, 9.13× / 9.22×.** Unchanged.
- **Attempt 1:** NOT CLAIMABLE (registered).
- **Phase A outcome** (orch's rule; the layout part was amended at 07:30:50, before anyone read A2/A3):
  - Layout fix: **A2, ASLR off**. Spread 0.31 %; the A1 baseline was 5.16 %.
  - Power fix: **P3, 60 s pre-burn**. Spread 1.67 %; P1 was 8.93 % (split), P2 3.16 %.
  - Records: `2026-12-14-aniruddh-v9a2-phasea-layout-lab-12900k-2` and `…-phasea-power-lab-12900k-4`.
  - Outcome sent to orch at 07:49.
  - Caveat: the causal evidence for ASLR is weak.
  - Caveat: the triad burn leaves runs at ~4.9 GHz, so it gives a reproducible warm start, not the PL1 steady state.
- **#184 is READY** (4b0f3d11, CI green). The third commit is comments only: the PRE_BURN docs now state what Phase A measured. Orch reviews and merges.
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
1. On orch's OK and the #184 merge:
   1. `git fetch`, then make a patch from main: `git diff c87748cd..origin/main -- bench/ ':!bench/README.md'`. Check that it applies to c87748cd in a scratch worktree. The Phase A patch was `git diff origin/main..HEAD` on the branch; after the merge, diff the merged bench files against c87748cd's.
   2. Set PATCH_MD5 in both job scripts.
   3. Ship the patch as `results/queue/v9a2-harness.patch`, plus `phaseB.inc`, to both labs (`ssh 'cat > file' < file`).
   4. Queue via `.tmp`, then `mv` to `pending/`.
   5. Start a watcher on the `.rc` files.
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
- `aniruddh/O-018-v9a2-cool-each`: #184, READY for orch's review (4b0f3d11).
- `aniruddh/T-020-phase1-report`: #32, draft by design.
- A-057: #173, draft, frozen.
