# Run: item2-oftuned-series-c4-d1 (external review ITEM 2: tuned OpenFOAM series, d1 (aniruddh-lab-12900k))

**Question.** What are the 9 OpenFOAM perf points (stock / x4 / x16 at np 1, 2, 4) for this tuned configuration, timed as ITEM 1's
hygiene series was? Role: **SENSITIVITY S1 (the A-009 precedent rule selects C4 = D* + pFinal relTol 0.05); reported, not the selected tuned OpenFOAM**. Pre-registration `results/oftuned/prereg-item2.md` and the 20:57 UTC amendment (S1/S2), both
sent to orch before any accuracy result; the selection (judge on `item2-oftuned-accuracy`) was sent to orch at 21:29 UTC, before
this series ran.

**Setup.** Lab job 461, queued 2026-12-13 21:28 UTC (`jobs/`; the shared body is `oftuned-series.inc`). Harness: PR #167 branch
defa82e (`OF_TIMING_HYGIENE` 1, `FOAM_SET`, `DECOMP_N` per-NP map). openfoam.com v2606 pimpleFoam, the Opt build the v7 records used.
1. Paired control, same session: x16 np 4, 3 runs per block, order hygiene-stock, tuned | series | tuned, hygiene-stock (ABBA).
2. The series: `bench/perf_channel395.sh OF_ONLY=1`, 5 repeats per point, the harness's thermal precondition (COOL_C 50), P-cores.
   The tuned control blocks bracket it: each must be within +-3 % of the series' x16 np 4 point
   (both are within it).

**Result.**
```
tuned C4 = D* + pFinal relTol 0.05: the S1 (A-009 precedent) selection: FOAM_SET [system/fvSolution:solvers/pFinal/relTol=0.05], DECOMP_N [4=2 1 2,2=1 1 2]
perf rc=0
control pre-hyg: s/step [0.91684, 0.91842, 0.91579], median 0.91684
control pre-tuned: s/step [0.72947, 0.73053, 0.73], median 0.73000
control post-tuned: s/step [0.72842, 0.72895, 0.72947], median 0.72895
control post-hyg: s/step [0.91895, 0.91895, 0.91947], median 0.91895
PAIRED x16 np 4 (6 + 6): tuned / hygiene stock = 0.7940  (hygiene 0.91868, tuned 0.72947)
series stock: np 1 0.05268 s (spread 1.8 %), np 2 0.03229 s (spread 1.8 %), np 4 0.02220 s (spread 1.6 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 ); set system/fvSolution: solvers/pFinal/relTol = 0.05
series x4: np 1 0.24795 s (spread 1.8 %), np 2 0.17000 s (spread 0.6 %), np 4 0.12821 s (spread 2.6 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 ); set system/fvSolution: solvers/pFinal/relTol = 0.05
series x16: np 1 1.17158 s (spread 0.2 %), np 2 0.89421 s (spread 0.6 %), np 4 0.73000 s (spread 0.5 %); decomposition simple ( 1 1 2 ); decomposition simple ( 2 1 2 ); set system/fvSolution: solvers/pFinal/relTol = 0.05
control pre-tuned vs series x16 np 4 0.73000: -0.00 % (rule +-3 %)
control post-tuned vs series x16 np 4 0.73000: -0.14 % (rule +-3 %)
```

| size | np | ITEM 1 hygiene s/step (same machine) | tuned s/step | spread | runs | tuned / hygiene |
|---|---|---|---|---|---|---|
| stock | 1 | 0.06886 | 0.05268 | 1.8 % | 5 | 0.765 |
| stock | 2 | 0.03976 | 0.03229 | 1.8 % | 5 | 0.812 |
| stock | 4 | 0.02749 | 0.02220 | 1.6 % | 5 | 0.808 |
| x4 | 1 | 0.31897 | 0.24795 | 1.8 % | 5 | 0.777 |
| x4 | 2 | 0.21359 | 0.17000 | 0.6 % | 5 | 0.796 |
| x4 | 4 | 0.15590 | 0.12821 | 2.6 % | 5 | 0.822 |
| x16 | 1 | 1.51632 | 1.17158 | 0.2 % | 5 | 0.773 |
| x16 | 2 | 1.16053 | 0.89421 | 0.6 % | 5 | 0.771 |
| x16 | 4 | 0.91842 | 0.73000 | 0.5 % | 5 | 0.795 |

- The paired control (same session) is the direct measure of the tuned effect at x16 np 4. The per-point ratio against ITEM 1's series
  crosses sessions (ITEM 1 ran 20:15-21:00 UTC), so read it with the paired number beside it.
- Cards: `scorecard-v7-vs-tunedOF*` and `scorecard-v8-candidate-d1-recip-vs-tunedOF*` take these records as OpenFOAM's perf (with the
  other machine's), `results/oftuned/build_cards.py`.

**Files.** `461-X-oftuned-series-c4-d1.log` (the job log), `jobs/` (job + include), `out/` (controls, series records; case
directories not kept).
