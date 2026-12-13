# Run: scorecard-v7-vs-tunedOF-S2-c8 (external review ITEM 2: the v7 card re-scored against TUNED OpenFOAM; SENSITIVITY S2 (reported; NOT the selected tuned OpenFOAM))

**What changed.** Only the OpenFOAM perf records. The 9 points on both machines are replaced by the tuned series, records
**item2-oftuned-series-c8-d1 / -m4**: hygiene + D* + PIMPLE nCorrectors 1 (C8), selected by the point-estimate rule (S2, the 20:57 UTC amendment); it fails the primary accuracy rule. Hygiene mode as ITEM 1 (no function objects, runTimeModifiable false, log without tee), 5 repeats, COOL_C 50,
paired in-session controls. Selection by the pre-registered rule (`results/oftuned/prereg-item2.md` and the 20:57 UTC amendment, both
sent to orch before any accuracy result; judge on record `item2-oftuned-accuracy`).

**What did not change.** Ours' records, accuracy (the bars are stock OpenFOAM's, unchanged), hold-outs, refinement, dt, spec (main's) and
score.py. The manifest is the v7 card's with relative paths made absolute (`results/oftuned/build_cards.py`). The v7 card and its
ITEM 1 `-ofhyg` card stay.

**Verdict.** CLAIMABLE: measured speedup (headline size) = aniruddh-lab-12900k: 12.24x, aniruddh-lab-12900k-4: 12.67x. replication: PASS (2 machines, disagreement 4%, limit 25%). Gates: accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS.
3 thermal WARN line(s) in section 3, all on d1 (its package throttle counter). lab-4 has none and agrees within the replication
line, and the spreads are in the series records.

**Per point: speedup vs hygiene OpenFOAM (ITEM 1) and vs this tuned OpenFOAM (d1 / lab-4).**

| size | np | vs hygiene (`scorecard-v7-ofhyg`) | vs tuned (this card) | tuned / hygiene card |
|---|---|---|---|---|
| stock | 1 | 6.87 / 6.90 | 6.39 / 6.38 | 0.929 / 0.925 |
| stock | 2 | 7.17 / 7.37 | 6.97 / 6.87 | 0.971 / 0.932 |
| stock | 4 | 7.62 / 8.06 | 6.79 / 7.13 | 0.891 / 0.884 |
| x4 | 1 | 8.28 / 8.26 | 7.69 / 7.68 | 0.929 / 0.929 |
| x4 | 2 | 10.21 / 10.23 | 8.76 / 8.84 | 0.858 / 0.863 |
| x4 | 4 | 11.55 / 12.31 | 9.65 / 10.24 | 0.836 / 0.832 |
| x16 | 1 | 9.62 / 9.57 | 8.95 / 8.93 | 0.930 / 0.933 |
| x16 | 2 | 12.64 / 12.68 | 10.61 / 10.67 | 0.839 / 0.842 |
| x16 | 4 | 14.67 / 15.20 | 12.24 / 12.67 | 0.834 / 0.834 |

**Caveat (disclosed, nothing changed).** The pre-registered rule ranks configs by x16 np 4 cost only, so D* is chosen there. At stock
size, D* is a little slower than the default decomposition: in the same-session lab-2 screen (`item2-oftuned-screen-m2`), stock np 4 C3
0.02674 vs C0 0.02638 s (+1.4 %), and stock np 2 C10 0.0407 vs C0 0.03961 s (+2.8 %). The tuned card's stock-size points are therefore
up to about 3 % generous to ours. (The same D* is in this configuration; the cross-session comparison with ITEM 1 is in the primary card's notes.)
The headline (x16 np 4) is where D* was chosen, so this does not affect it. A per-size decomposition choice would be a new
pre-registration, not a change here.

**Status.** A new card beside the old ones. Nothing in the headline, ledger or T-020 changes here: which card is quoted is orch's and
Aniruddh's call.

Reproduce: `python3 bench/score.py --manifest results/eval/scorecard-v7-vs-tunedOF-S2-c8/manifest.json --spec <main's spec.json> --json card.json`
