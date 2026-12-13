# Run: item2-oftuned-series-c8-d1 (external review ITEM 2: tuned OpenFOAM series, d1 (aniruddh-lab-12900k))

**Question.** What are the 9 OpenFOAM perf points (stock / x4 / x16 at np 1, 2, 4) for this tuned configuration, timed as ITEM 1's
hygiene series was? Role: **SENSITIVITY S2 (the point-estimate rule selects C8 = D* + PIMPLE nCorrectors 1); reported, not the selected tuned OpenFOAM**. Pre-registration `results/oftuned/prereg-item2.md` and the 20:57 UTC amendment (S1/S2), both
sent to orch before any accuracy result; the selection (judge on `item2-oftuned-accuracy`) was sent to orch at 21:29 UTC, before
this series ran.

**Setup.** Lab job 463, queued 2026-12-13 21:28 UTC (`jobs/`; the shared body is `oftuned-series.inc`). Harness: PR #167 branch
defa82e (`OF_TIMING_HYGIENE` 1, `FOAM_SET`, `DECOMP_N` per-NP map). openfoam.com v2606 pimpleFoam, the Opt build the v7 records used.
1. Paired control, same session: x16 np 4, 3 runs per block, order hygiene-stock, tuned | series | tuned, hygiene-stock (ABBA).
2. The series: `bench/perf_channel395.sh OF_ONLY=1`, 5 repeats per point, the harness's thermal precondition (COOL_C 50), P-cores.
   The tuned control blocks bracket it: each must be within +-3 % of the series' x16 np 4 point
   (both are within it).

**Result.**
```
tuned C8 = D* + nCorrectors 1: the S2 (point estimate) selection: FOAM_SET [system/fvSolution:PIMPLE/nCorrectors=1], DECOMP_N [4=2 1 2,2=1 1 2]
perf rc=0
control pre-hyg: s/step [0.91579, 0.91895, 0.91895], median 0.91895
control pre-tuned: s/step [0.76421, 0.76737, 0.76526], median 0.76526
control post-tuned: s/step [0.76579, 0.76526, 0.76474], median 0.76526
control post-hyg: s/step [0.92263, 0.91684, 0.91632], median 0.91684
PAIRED x16 np 4 (6 + 6): tuned / hygiene stock = 0.8337  (hygiene 0.91789, tuned 0.76526)
series stock: np 1 0.06401 s (spread 0.4 %), np 2 0.03860 s (spread 1.8 %), np 4 0.02449 s (spread 3.2 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 ); set system/fvSolution: PIMPLE/nCorrectors = 1
series x4: np 1 0.29641 s (spread 0.8 %), np 2 0.18333 s (spread 0.5 %), np 4 0.13026 s (spread 3.7 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 ); set system/fvSolution: PIMPLE/nCorrectors = 1
series x16: np 1 1.41053 s (spread 0.3 %), np 2 0.97421 s (spread 0.7 %), np 4 0.76579 s (spread 0.5 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 ); set system/fvSolution: PIMPLE/nCorrectors = 1
control pre-tuned vs series x16 np 4 0.76579: -0.07 % (rule +-3 %)
control post-tuned vs series x16 np 4 0.76579: -0.07 % (rule +-3 %)
```

| size | np | ITEM 1 hygiene s/step (same machine) | tuned s/step | spread | runs | tuned / hygiene |
|---|---|---|---|---|---|---|
| stock | 1 | 0.06886 | 0.06401 | 0.4 % | 5 | 0.929 |
| stock | 2 | 0.03976 | 0.03860 | 1.8 % | 5 | 0.971 |
| stock | 4 | 0.02749 | 0.02449 | 3.2 % | 5 | 0.891 |
| x4 | 1 | 0.31897 | 0.29641 | 0.8 % | 5 | 0.929 |
| x4 | 2 | 0.21359 | 0.18333 | 0.5 % | 5 | 0.858 |
| x4 | 4 | 0.15590 | 0.13026 | 3.7 % | 5 | 0.836 |
| x16 | 1 | 1.51632 | 1.41053 | 0.3 % | 5 | 0.930 |
| x16 | 2 | 1.16053 | 0.97421 | 0.7 % | 5 | 0.839 |
| x16 | 4 | 0.91842 | 0.76579 | 0.5 % | 5 | 0.834 |

- The paired control (same session) is the direct measure of the tuned effect at x16 np 4. The per-point ratio against ITEM 1's series
  crosses sessions (ITEM 1 ran 20:15-21:00 UTC), so read it with the paired number beside it.
- Cards: `scorecard-v7-vs-tunedOF*` and `scorecard-v8-candidate-d1-recip-vs-tunedOF*` take these records as OpenFOAM's perf (with the
  other machine's), `results/oftuned/build_cards.py`.

**Files.** `463-X-oftuned-series-c8-d1.log` (the job log), `jobs/` (job + include), `out/` (controls, series records; case
directories not kept).
