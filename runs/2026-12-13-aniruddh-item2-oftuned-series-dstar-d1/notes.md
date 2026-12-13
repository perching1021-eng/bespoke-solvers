# Run: item2-oftuned-series-dstar-d1 (external review ITEM 2: tuned OpenFOAM series, d1 (aniruddh-lab-12900k))

**Question.** What are the 9 OpenFOAM perf points (stock / x4 / x16 at np 1, 2, 4) for this tuned configuration, timed as ITEM 1's
hygiene series was? Role: **PRIMARY: the selected tuned OpenFOAM (hygiene + D*, decomposition only; the pre-registered rule's fallback, as no numerics config C4-C9 passed the accuracy rule)**. Pre-registration `results/oftuned/prereg-item2.md` and the 20:57 UTC amendment (S1/S2), both
sent to orch before any accuracy result; the selection (judge on `item2-oftuned-accuracy`) was sent to orch at 21:29 UTC, before
this series ran.

**Setup.** Lab job 459, queued 2026-12-13 21:28 UTC (`jobs/`; the shared body is `oftuned-series.inc`). Harness: PR #167 branch
defa82e (`OF_TIMING_HYGIENE` 1, `FOAM_SET`, `DECOMP_N` per-NP map). openfoam.com v2606 pimpleFoam, the Opt build the v7 records used.
1. Paired control, same session: x16 np 4, 3 runs per block, order hygiene-stock, tuned | series | tuned, hygiene-stock (ABBA).
2. The series: `bench/perf_channel395.sh OF_ONLY=1`, 5 repeats per point, the harness's thermal precondition (COOL_C 50), P-cores.
   The tuned control blocks bracket it: each must be within +-3 % of the series' x16 np 4 point
   (both are within it).

**Result.**
```
tuned Dstar (2 1 2)/(1 1 2), decomposition only: the primary rule's fallback (no C4-C9 passed): FOAM_SET [], DECOMP_N [4=2 1 2,2=1 1 2]
perf rc=0
control pre-hyg: s/step [0.91421, 0.91632, 0.91684], median 0.91632
control pre-tuned: s/step [0.89526, 0.89474, 0.89526], median 0.89526
control post-tuned: s/step [0.89526, 0.89579, 0.89684], median 0.89579
control post-hyg: s/step [0.92, 0.92053, 0.91842], median 0.92000
PAIRED x16 np 4 (6 + 6): tuned / hygiene stock = 0.9756  (hygiene 0.91763, tuned 0.89526)
series stock: np 1 0.06874 s (spread 1.6 %), np 2 0.04210 s (spread 1.2 %), np 4 0.02862 s (spread 2.2 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 )
series x4: np 1 0.32103 s (spread 0.5 %), np 2 0.20897 s (spread 1.1 %), np 4 0.15308 s (spread 2.3 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 )
series x16: np 1 1.50632 s (spread 0.2 %), np 2 1.10842 s (spread 0.7 %), np 4 0.89474 s (spread 1.0 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 )
control pre-tuned vs series x16 np 4 0.89474: +0.06 % (rule +-3 %)
control post-tuned vs series x16 np 4 0.89474: +0.12 % (rule +-3 %)
```

| size | np | ITEM 1 hygiene s/step (same machine) | tuned s/step | spread | runs | tuned / hygiene |
|---|---|---|---|---|---|---|
| stock | 1 | 0.06886 | 0.06874 | 1.6 % | 5 | 0.998 |
| stock | 2 | 0.03976 | 0.04210 | 1.2 % | 5 | 1.059 |
| stock | 4 | 0.02749 | 0.02862 | 2.2 % | 5 | 1.041 |
| x4 | 1 | 0.31897 | 0.32103 | 0.5 % | 5 | 1.006 |
| x4 | 2 | 0.21359 | 0.20897 | 1.1 % | 5 | 0.978 |
| x4 | 4 | 0.15590 | 0.15308 | 2.3 % | 5 | 0.982 |
| x16 | 1 | 1.51632 | 1.50632 | 0.2 % | 5 | 0.993 |
| x16 | 2 | 1.16053 | 1.10842 | 0.7 % | 5 | 0.955 |
| x16 | 4 | 0.91842 | 0.89474 | 1.0 % | 5 | 0.974 |

- The paired control (same session) is the direct measure of the tuned effect at x16 np 4. The per-point ratio against ITEM 1's series
  crosses sessions (ITEM 1 ran 20:15-21:00 UTC), so read it with the paired number beside it.
- Cards: `scorecard-v7-vs-tunedOF*` and `scorecard-v8-candidate-d1-recip-vs-tunedOF*` take these records as OpenFOAM's perf (with the
  other machine's), `results/oftuned/build_cards.py`.

**Files.** `459-X-oftuned-series-dstar-d1.log` (the job log), `jobs/` (job + include), `out/` (controls, series records; case
directories not kept).
