# Run: item2-oftuned-series-dstar-m4 (external review ITEM 2: tuned OpenFOAM series, lab-4 (aniruddh-lab-12900k-4))

**Question.** What are the 9 OpenFOAM perf points (stock / x4 / x16 at np 1, 2, 4) for this tuned configuration, timed as ITEM 1's
hygiene series was? Role: **PRIMARY: the selected tuned OpenFOAM (hygiene + D*, decomposition only; the pre-registered rule's fallback, as no numerics config C4-C9 passed the accuracy rule)**. Pre-registration `results/oftuned/prereg-item2.md` and the 20:57 UTC amendment (S1/S2), both
sent to orch before any accuracy result; the selection (judge on `item2-oftuned-accuracy`) was sent to orch at 21:29 UTC, before
this series ran.

**Setup.** Lab job 460, queued 2026-12-13 21:28 UTC (`jobs/`; the shared body is `oftuned-series.inc`). Harness: PR #167 branch
defa82e (`OF_TIMING_HYGIENE` 1, `FOAM_SET`, `DECOMP_N` per-NP map). openfoam.com v2606 pimpleFoam, the Opt build the v7 records used.
1. Paired control, same session: x16 np 4, 3 runs per block, order hygiene-stock, tuned | series | tuned, hygiene-stock (ABBA).
2. The series: `bench/perf_channel395.sh OF_ONLY=1`, 5 repeats per point, the harness's thermal precondition (COOL_C 50), P-cores.
   The tuned control blocks bracket it: each must be within +-3 % of the series' x16 np 4 point
   (both are within it).

**Result.**
```
tuned Dstar (2 1 2)/(1 1 2), decomposition only: the primary rule's fallback (no C4-C9 passed): FOAM_SET [], DECOMP_N [4=2 1 2,2=1 1 2]
perf rc=0
control pre-hyg: s/step [0.91263, 0.91158, 0.91263], median 0.91263
control pre-tuned: s/step [0.88947, 0.88632, 0.89105], median 0.88947
control post-tuned: s/step [0.88789, 0.88895, 0.89105], median 0.88895
control post-hyg: s/step [0.91, 0.91158, 0.90947], median 0.91000
PAIRED x16 np 4 (6 + 6): tuned / hygiene stock = 0.9755  (hygiene 0.91158, tuned 0.88921)
series stock: np 1 0.06853 s (spread 1.9 %), np 2 0.04099 s (spread 1.0 %), np 4 0.02674 s (spread 1.4 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 )
series x4: np 1 0.32000 s (spread 1.3 %), np 2 0.20846 s (spread 1.3 %), np 4 0.15103 s (spread 1.1 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 )
series x16: np 1 1.50000 s (spread 0.7 %), np 2 1.10526 s (spread 0.5 %), np 4 0.89000 s (spread 0.3 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 )
control pre-tuned vs series x16 np 4 0.89000: -0.06 % (rule +-3 %)
control post-tuned vs series x16 np 4 0.89000: -0.12 % (rule +-3 %)
```

| size | np | ITEM 1 hygiene s/step (same machine) | tuned s/step | spread | runs | tuned / hygiene |
|---|---|---|---|---|---|---|
| stock | 1 | 0.06911 | 0.06853 | 1.9 % | 5 | 0.992 |
| stock | 2 | 0.04070 | 0.04099 | 1.0 % | 5 | 1.007 |
| stock | 4 | 0.02635 | 0.02674 | 1.4 % | 5 | 1.015 |
| x4 | 1 | 0.31872 | 0.32000 | 1.3 % | 5 | 1.004 |
| x4 | 2 | 0.21205 | 0.20846 | 1.3 % | 5 | 0.983 |
| x4 | 4 | 0.15385 | 0.15103 | 1.1 % | 5 | 0.982 |
| x16 | 1 | 1.50947 | 1.50000 | 0.7 % | 5 | 0.994 |
| x16 | 2 | 1.15526 | 1.10526 | 0.5 % | 5 | 0.957 |
| x16 | 4 | 0.91263 | 0.89000 | 0.3 % | 5 | 0.975 |

- The paired control (same session) is the direct measure of the tuned effect at x16 np 4. The per-point ratio against ITEM 1's series
  crosses sessions (ITEM 1 ran 20:15-21:00 UTC), so read it with the paired number beside it.
- Cards: `scorecard-v7-vs-tunedOF*` and `scorecard-v8-candidate-d1-recip-vs-tunedOF*` take these records as OpenFOAM's perf (with the
  other machine's), `results/oftuned/build_cards.py`.

**Files.** `460-X-oftuned-series-dstar-m4.log` (the job log), `jobs/` (job + include), `out/` (controls, series records; case
directories not kept).
