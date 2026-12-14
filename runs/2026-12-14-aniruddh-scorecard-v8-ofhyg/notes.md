# Run: scorecard-v8-ofhyg — the headline card (Aniruddh's decision 2026-12-14: v8 mesh D1 against fair-timing OpenFOAM), scored against the v8 spec

**What this is.**
- The same evidence as `scorecard-v8-candidate-d1-recip-ofhyg`: the same manifest, records, accuracy, hold-outs, refinement and dt, and
  OpenFOAM timed with hygiene (records `item1-ofhyg-retime-d1`, `item1-ofhyg-retime-m4`).
- It is re-scored against the spec that becomes main's when #152 merges: canonical sha **559e65a1eaf3**. That is main ce4c7504ebf3 (with
  #166's as-built geometry block) plus `box_cells` [60, 50, 48].
- Asked for by orch, 2026-12-14 04:06 UTC, so that the headline cites main's sha.
- score.py is main's (02dc72a6; unchanged since the earlier card).

**Verdict.** **CLAIMABLE.** Measured speedup at the headline size (x16, np 4): **9.13× (d1) / 9.22× (lab-4)**.

**Identical to the earlier card.**
- `card.txt` differs only in the spec sha line. `card.json` differs only in `spec_sha`.
- Every gate, every sigma and the speedups are the same.
- That is expected: the spec change moves no gate. `codes.ours.geometry` enters only the projection section, which this manifest does not
  feed (no per-step MPI profile in the perf records).

**Spec sha history.**
- `scorecard-v8-candidate-D1-recip` (vs stock) was scored against #152's branch spec, c5c499156873.
- `scorecard-v8-candidate-d1-recip-ofhyg` was scored against main's spec at the time, aed6dc8d5f11 (40×50×48 box).
  - Its notes say "the same sha as the old card". That is wrong: the old card was c5c499156873. The numbers do not depend on it, for the
    reason above.
- This card uses 559e65a1eaf3.

**WARN (thermal).** As on the earlier card: d1's OF and ours series raised the package throttle count inside the series, while lab-4 has
no warning and agrees. WARNs do not change the verdict or the gates (score.py), and they are disclosed with the number.

Reproduce: `python3 bench/score.py --manifest results/eval/scorecard-v8-ofhyg/manifest.json --spec <spec at 559e65a1eaf3> --json card.json`
