# Run: item2-oftuned-series-c8-m4 (external review ITEM 2: tuned OpenFOAM series, lab-4 (aniruddh-lab-12900k-4))

**Question.** What are the 9 OpenFOAM perf points (stock / x4 / x16 at np 1, 2, 4) for this tuned configuration, timed as ITEM 1's
hygiene series was? Role: **SENSITIVITY S2 (the point-estimate rule selects C8 = D* + PIMPLE nCorrectors 1); reported, not the selected tuned OpenFOAM**. Pre-registration `results/oftuned/prereg-item2.md` and the 20:57 UTC amendment (S1/S2), both
sent to orch before any accuracy result; the selection (judge on `item2-oftuned-accuracy`) was sent to orch at 21:29 UTC, before
this series ran.

**Setup.** Lab job 464, queued 2026-12-13 21:28 UTC (`jobs/`; the shared body is `oftuned-series.inc`). Harness: PR #167 branch
defa82e (`OF_TIMING_HYGIENE` 1, `FOAM_SET`, `DECOMP_N` per-NP map). openfoam.com v2606 pimpleFoam, the Opt build the v7 records used.
1. Paired control, same session: x16 np 4, 3 runs per block, order hygiene-stock, tuned | series | tuned, hygiene-stock (ABBA).
2. The series: `bench/perf_channel395.sh OF_ONLY=1`, 5 repeats per point, the harness's thermal precondition (COOL_C 50), P-cores.
   The tuned control blocks bracket it: each must be within +-3 % of the series' x16 np 4 point
   (both are within it).

**Result.**
```
tuned C8 = D* + nCorrectors 1: the S2 (point estimate) selection: FOAM_SET [system/fvSolution:PIMPLE/nCorrectors=1], DECOMP_N [4=2 1 2,2=1 1 2]
perf rc=0
control pre-hyg: s/step [0.91211, 0.91211, 0.91316], median 0.91211
control pre-tuned: s/step [0.75895, 0.75737, 0.76], median 0.75895
control post-tuned: s/step [0.76, 0.76684, 0.76263], median 0.76263
control post-hyg: s/step [0.91316, 0.91895, 0.91263], median 0.91316
PAIRED x16 np 4 (6 + 6): tuned / hygiene stock = 0.8325  (hygiene 0.91289, tuned 0.76000)
series stock: np 1 0.06389 s (spread 0.2 %), np 2 0.03792 s (spread 0.7 %), np 4 0.02329 s (spread 2.3 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 ); set system/fvSolution: PIMPLE/nCorrectors = 1
series x4: np 1 0.29615 s (spread 0.6 %), np 2 0.18308 s (spread 0.6 %), np 4 0.12795 s (spread 1.0 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 ); set system/fvSolution: PIMPLE/nCorrectors = 1
series x16: np 1 1.40842 s (spread 0.4 %), np 2 0.97263 s (spread 0.6 %), np 4 0.76105 s (spread 0.2 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 ); set system/fvSolution: PIMPLE/nCorrectors = 1
control pre-tuned vs series x16 np 4 0.76105: -0.28 % (rule +-3 %)
control post-tuned vs series x16 np 4 0.76105: +0.21 % (rule +-3 %)
```

| size | np | ITEM 1 hygiene s/step (same machine) | tuned s/step | spread | runs | tuned / hygiene |
|---|---|---|---|---|---|---|
| stock | 1 | 0.06911 | 0.06389 | 0.2 % | 5 | 0.925 |
| stock | 2 | 0.04070 | 0.03792 | 0.7 % | 5 | 0.932 |
| stock | 4 | 0.02635 | 0.02329 | 2.3 % | 5 | 0.884 |
| x4 | 1 | 0.31872 | 0.29615 | 0.6 % | 5 | 0.929 |
| x4 | 2 | 0.21205 | 0.18308 | 0.6 % | 5 | 0.863 |
| x4 | 4 | 0.15385 | 0.12795 | 1.0 % | 5 | 0.832 |
| x16 | 1 | 1.50947 | 1.40842 | 0.4 % | 5 | 0.933 |
| x16 | 2 | 1.15526 | 0.97263 | 0.6 % | 5 | 0.842 |
| x16 | 4 | 0.91263 | 0.76105 | 0.2 % | 5 | 0.834 |

- The paired control (same session) is the direct measure of the tuned effect at x16 np 4. The per-point ratio against ITEM 1's series
  crosses sessions (ITEM 1 ran 20:15-21:00 UTC), so read it with the paired number beside it.
- Cards: `scorecard-v7-vs-tunedOF*` and `scorecard-v8-candidate-d1-recip-vs-tunedOF*` take these records as OpenFOAM's perf (with the
  other machine's), `results/oftuned/build_cards.py`.

**Files.** `464-X-oftuned-series-c8-m4.log` (the job log), `jobs/` (job + include), `out/` (controls, series records; case
directories not kept).
