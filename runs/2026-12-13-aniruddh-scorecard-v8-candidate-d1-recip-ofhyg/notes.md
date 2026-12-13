# Run: scorecard-v8-candidate-d1-recip-ofhyg (external review ITEM 1: the v8 candidate (Aniruddh chooses between v7 and v8; PR #152 is never merged by an agent), re-scored against OpenFOAM timed with hygiene)

**What changed.** Only the OpenFOAM perf records. The 9 points (stock, x4 and x16 at np 1, 2 and 4) on both machines are replaced by
the timing-hygiene re-time, records item1-ofhyg-retime-d1 and item1-ofhyg-retime-m4. In those runs `OF_TIMING_HYGIENE=1` (PR #164)
removes the tutorial's per-step fieldAverage1, sets runTimeModifiable false and logs to a file without tee.

**What did not change.** Ours' records, accuracy, hold-outs, refinement, dt, spec (main's bench/eval/spec.json, the same sha as the
old card) and score.py (main). The manifest is the old card's, with its relative paths made absolute. The old card (scorecard-v8-candidate-D1-recip (record scorecard-v8-candidate-d1-recip)) stays.

**Verdict.** CLAIMABLE. Measured speedup at the headline size (x16, np 4): **9.13x / 9.22x** (d1 / lab-4), down from 9.58x / 9.66x on the old card.
The drop matches the paired in-session hygiene/stock ratio at x16 np 4: 0.954 on d1 and 0.953 on lab-4.

**WARN (thermal).** d1's OF series raised its package throttle count during each series. See the re-time records' notes: lab-4
has no warning and agrees, and the spreads are 0.3-2.6 % (0.7 % at x16 np 4). The verdict and gates are unchanged by WARNs
(score.py).

**Status.** Per orch's ITEM 1 instruction, a new card next to the old one. Nothing in the headline, the ledger or T-020 changes
here: which card heads the report is orch's and Aniruddh's call.

Reproduce: `python3 bench/score.py --manifest results/eval/scorecard-v8-candidate-d1-recip-ofhyg/manifest.json --spec <main's spec.json> --json card.json`
