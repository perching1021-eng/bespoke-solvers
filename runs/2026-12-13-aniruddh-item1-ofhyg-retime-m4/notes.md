# Run: item1-ofhyg-retime-m4 (external review ITEM 1: OpenFOAM timed with hygiene, lab-4 (aniruddh-lab-12900k-4))

**Question.** How much of pimpleFoam's timed step was overhead that is not the solver: the tutorial's fieldAverage1 function object
every step, runTimeModifiable re-reading dictionaries, and the log through `tee`? And what are the 9 OF perf points with that
overhead removed? Pre-registered in `prereg-item1.md`, sent to orch before the job: hygiene/stock 0.95-0.97 (the review); mine
-3..-8 % at stock, -2..-6 % at x16.

**Setup.** Lab job 453, queued 2026-12-13 20:15 UTC (`jobs/`; the shared body is `ofhyg-retime.inc`). PR #164 branch 26064b0
(`OF_TIMING_HYGIENE`, default 1). openfoam.com v2606 pimpleFoam, the same install as the v7 records.
1. Paired control, same session: x16 np 4, 3 runs per block, order stock, hyg | series | hyg, stock. The hygiene effect is
   measured directly, and the thermal order is balanced (ABBA).
2. The series: `bench/perf_channel395.sh OF_ONLY=1`, stock / x4 / x16 at np 1, 2, 4, 5 repeats per point, the harness's thermal
   precondition (COOL_C 50) before each series, P-cores. The hygiene control blocks bracket it: each must be within +-3 % of the
   series' x16 np 4 point.

**Result.**
```
control pre-stock: of_hygiene 0, s/step [0.95684, 0.95684, 0.95737], median 0.95684
control pre-hyg: of_hygiene 1, s/step [0.91158, 0.91316, 0.91211], median 0.91211
control post-hyg: of_hygiene 1, s/step [0.91474, 0.91105, 0.90947], median 0.91105
control post-stock: of_hygiene 0, s/step [0.95842, 0.95737, 0.95684], median 0.95737
PAIRED x16 np 4 (6 + 6): hygiene / stock = 0.9527  (stock median 0.95711, hygiene 0.91184)
control pre-hyg vs series x16 np 4 0.91263: -0.06 % (rule +-3 %)
control post-hyg vs series x16 np 4 0.91263: -0.17 % (rule +-3 %)
```
- Both controls are within +-3 % of the series' x16 np 4 point.
- Every series point has of_hygiene 1 and 5 runs.

| size | np | v7 record s/step | hygiene s/step | spread | of_hygiene | new / old |
|---|---|---|---|---|---|---|
| stock | 1 | 0.07056 | 0.06911 | 0.7 % | 1 | 0.9795 |
| stock | 2 | 0.04123 | 0.04070 | 1.7 % | 1 | 0.9871 |
| stock | 4 | 0.02804 | 0.02635 | 0.6 % | 1 | 0.9397 |
| x4 | 1 | 0.32846 | 0.31872 | 0.5 % | 1 | 0.9703 |
| x4 | 2 | 0.22231 | 0.21205 | 0.5 % | 1 | 0.9539 |
| x4 | 4 | 0.16359 | 0.15385 | 2.2 % | 1 | 0.9404 |
| x16 | 1 | 1.53947 | 1.50947 | 0.3 % | 1 | 0.9805 |
| x16 | 2 | 1.20263 | 1.15526 | 0.5 % | 1 | 0.9606 |
| x16 | 4 | 0.95684 | 0.91263 | 1.0 % | 1 | 0.9538 |

The new/old column mixes the hygiene effect with drift between sessions: the old records are from earlier sessions without
hygiene. The clean number is the paired in-session ratio above.

**Against the pre-registration.**
- The paired x16 np 4 ratio is inside the review's 0.95-0.97 and my -2..-6 % at x16.
- The per-point new/old ratios are 0.93-0.98. A few points fall just outside my bands (see the table). They are not a gate.

**Thermal.** The card warns that d1's package throttle count rose during each OF series. d1's counter has risen since boot
(a d1 trait, also in v8's warning), and its pkg C reached 70-73 after OF runs. Lab-4's series has no warning, and the two
machines agree: paired 0.954 (d1) and 0.953 (lab-4), x16 np 4 series 0.918 and 0.913 s/step. Spreads are 0.3-2.6 %, and
0.7 % / 1.0 % at x16 np 4.

**Used by.** scorecard-v7-ofhyg and scorecard-v8-candidate-d1-recip-ofhyg. Those are the v7 and v8-candidate cards with only
these OF perf records swapped in. The old cards stay.

`out/`: the job's outputs without the per-run raw logs (`runs/`, 8 MB): the series records, the control records, perf.txt and
commit.txt. `453-X-ofhyg-retime-m4.log` is the job log.
