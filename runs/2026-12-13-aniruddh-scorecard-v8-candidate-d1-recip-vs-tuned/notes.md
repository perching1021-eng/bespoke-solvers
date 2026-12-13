# Run: scorecard-v8-candidate-d1-recip-vs-tunedOF (external review ITEM 2: the v8 candidate (D1 + A-049) card re-scored against TUNED OpenFOAM; PRIMARY: the selected tuned OpenFOAM)

**What changed.** Only the OpenFOAM perf records. The 9 points on both machines are replaced by the tuned series, records
**item2-oftuned-series-dstar-d1 / -m4**: hygiene + decomposition D* = (2 1 2) at np 4, (1 1 2) at np 2 (no fvSolution change). The pre-registered rule's fallback: none of the numerics configs C4 / C9 / C8 passed the accuracy rule. Hygiene mode as ITEM 1 (no function objects, runTimeModifiable false, log without tee), 5 repeats, COOL_C 50,
paired in-session controls. Selection by the pre-registered rule (`results/oftuned/prereg-item2.md` and the 20:57 UTC amendment, both
sent to orch before any accuracy result; judge on record `item2-oftuned-accuracy`).

**What did not change.** Ours' records, accuracy (the bars are stock OpenFOAM's, unchanged), hold-outs, refinement, dt, spec (main's) and
score.py. The manifest is the v8 candidate (D1 + A-049) card's with relative paths made absolute (`results/oftuned/build_cards.py`). The v8 candidate (D1 + A-049) card and its
ITEM 1 `-ofhyg` card stay.

**Verdict.** CLAIMABLE: measured speedup (headline size) = aniruddh-lab-12900k: 8.90x, aniruddh-lab-12900k-4: 8.99x. replication: PASS (2 machines, disagreement 1%, limit 25%). Gates: accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS.
6 thermal WARN line(s) in section 3, all on d1 (its package throttle counter). lab-4 has none and agrees within the replication
line, and the spreads are in the series records.

**Per point: speedup vs hygiene OpenFOAM (ITEM 1) and vs this tuned OpenFOAM (d1 / lab-4).**

| size | np | vs hygiene (`scorecard-v8-candidate-d1-recip-ofhyg`) | vs tuned (this card) | tuned / hygiene card |
|---|---|---|---|---|
| stock | 1 | 5.91 / 5.93 | 5.90 / 5.88 | 0.998 / 0.992 |
| stock | 2 | 5.92 / 6.41 | 6.27 / 6.45 | 1.059 / 1.007 |
| stock | 4 | 6.26 / 6.93 | 6.52 / 7.03 | 1.041 / 1.015 |
| x4 | 1 | 6.75 / 6.80 | 6.80 / 6.82 | 1.006 / 1.004 |
| x4 | 2 | 7.60 / 7.87 | 7.44 / 7.74 | 0.978 / 0.983 |
| x4 | 4 | 7.60 / 7.84 | 7.47 / 7.70 | 0.982 / 0.982 |
| x16 | 1 | 7.78 / 7.74 | 7.73 / 7.70 | 0.993 / 0.994 |
| x16 | 2 | 9.10 / 9.18 | 8.69 / 8.78 | 0.955 / 0.957 |
| x16 | 4 | 9.13 / 9.22 | 8.90 / 8.99 | 0.974 / 0.975 |

**Caveat (disclosed, nothing changed).** The pre-registered rule ranks configs by x16 np 4 cost only, so D* is chosen there. At stock
size, D* is a little slower than the default decomposition: in the same-session lab-2 screen (`item2-oftuned-screen-m2`), stock np 4 C3
0.02674 vs C0 0.02638 s (+1.4 %), and stock np 2 C10 0.0407 vs C0 0.03961 s (+2.8 %). The tuned card's stock-size points are therefore
up to about 3 % generous to ours. Cross-session against ITEM 1, d1 shows +4–6 % there (d1 throttling); lab-4 shows +0.7 / +1.5 %.
The headline (x16 np 4) is where D* was chosen, so this does not affect it. A per-size decomposition choice would be a new
pre-registration, not a change here.

**Status.** A new card beside the old ones. Nothing in the headline, ledger or T-020 changes here: which card is quoted is orch's and
Aniruddh's call.

Reproduce: `python3 bench/score.py --manifest results/eval/scorecard-v8-candidate-d1-recip-vs-tunedOF/manifest.json --spec <main's spec.json> --json card.json`
