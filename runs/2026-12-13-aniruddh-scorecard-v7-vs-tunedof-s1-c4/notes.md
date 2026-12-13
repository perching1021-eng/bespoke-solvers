# Run: scorecard-v7-vs-tunedOF-S1-c4 (external review ITEM 2: the v7 card re-scored against TUNED OpenFOAM; SENSITIVITY S1 (reported; NOT the selected tuned OpenFOAM))

**What changed.** Only the OpenFOAM perf records. The 9 points on both machines are replaced by the tuned series, records
**item2-oftuned-series-c4-d1 / -m4**: hygiene + D* + pFinal relTol 0.05 (C4), selected by the A-009 precedent rule (S1, the 20:57 UTC amendment); it fails the primary accuracy rule. Hygiene mode as ITEM 1 (no function objects, runTimeModifiable false, log without tee), 5 repeats, COOL_C 50,
paired in-session controls. Selection by the pre-registered rule (`results/oftuned/prereg-item2.md` and the 20:57 UTC amendment, both
sent to orch before any accuracy result; judge on record `item2-oftuned-accuracy`).

**What did not change.** Ours' records, accuracy (the bars are stock OpenFOAM's, unchanged), hold-outs, refinement, dt, spec (main's) and
score.py. The manifest is the v7 card's with relative paths made absolute (`results/oftuned/build_cards.py`). The v7 card and its
ITEM 1 `-ofhyg` card stay.

**Verdict.** CLAIMABLE: measured speedup (headline size) = aniruddh-lab-12900k: 11.66x, aniruddh-lab-12900k-4: 12.10x. replication: PASS (2 machines, disagreement 4%, limit 25%). Gates: accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS.
3 thermal WARN line(s) in section 3, all on d1 (its package throttle counter). lab-4 has none and agrees within the replication
line, and the spreads are in the series records.

**Per point: speedup vs hygiene OpenFOAM (ITEM 1) and vs this tuned OpenFOAM (d1 / lab-4).**

| size | np | vs hygiene (`scorecard-v7-ofhyg`) | vs tuned (this card) | tuned / hygiene card |
|---|---|---|---|---|
| stock | 1 | 6.87 / 6.90 | 5.26 / 5.28 | 0.765 / 0.766 |
| stock | 2 | 7.17 / 7.37 | 5.83 / 5.80 | 0.812 / 0.788 |
| stock | 4 | 7.62 / 8.06 | 6.15 / 6.65 | 0.808 / 0.825 |
| x4 | 1 | 8.28 / 8.26 | 6.43 / 6.41 | 0.777 / 0.776 |
| x4 | 2 | 10.21 / 10.23 | 8.13 / 8.16 | 0.796 / 0.797 |
| x4 | 4 | 11.55 / 12.31 | 9.49 / 10.18 | 0.822 / 0.827 |
| x16 | 1 | 9.62 / 9.57 | 7.43 / 7.40 | 0.773 / 0.773 |
| x16 | 2 | 12.64 / 12.68 | 9.74 / 9.76 | 0.771 / 0.770 |
| x16 | 4 | 14.67 / 15.20 | 11.66 / 12.10 | 0.795 / 0.796 |

**Caveat (disclosed, nothing changed).** The pre-registered rule ranks configs by x16 np 4 cost only, so D* is chosen there. At stock
size, D* is a little slower than the default decomposition: in the same-session lab-2 screen (`item2-oftuned-screen-m2`), stock np 4 C3
0.02674 vs C0 0.02638 s (+1.4 %), and stock np 2 C10 0.0407 vs C0 0.03961 s (+2.8 %). The tuned card's stock-size points are therefore
up to about 3 % generous to ours. (The same D* is in this configuration; the cross-session comparison with ITEM 1 is in the primary card's notes.)
The headline (x16 np 4) is where D* was chosen, so this does not affect it. A per-size decomposition choice would be a new
pre-registration, not a change here.

**Status.** A new card beside the old ones. Nothing in the headline, ledger or T-020 changes here: which card is quoted is orch's and
Aniruddh's call.

Reproduce: `python3 bench/score.py --manifest results/eval/scorecard-v7-vs-tunedOF-S1-c4/manifest.json --spec <main's spec.json> --json card.json`
