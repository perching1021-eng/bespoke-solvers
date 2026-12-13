# v8c caveat (a): pimpleFoam calibration points at the strong 1e4 and 1e5 cells per rank (d1, aniruddh-lab-12900k)

**Why.** Orch, 2026-12-13 02:34 UTC, caveat (a) on projection v8c. Ours' calibration has 10 points, dense in $\log n$. pimpleFoam keeps
scorecard v2's 3 points: d1 `o014comm`, stock / x4 / x16 at np 4, which is 15k / 60k / 240k cells per rank. So "≥ 1 at every rank count"
rests on v8c's 1.06 at $10^4$, against pimpleFoam's nearest point (x4, 60k per rank, for its 100k per rank there).

**Runs.** d1 job 332 (resubmit of 331, which lacked `--parser openfoam`), on the same machine as `o014comm`. Recipe as o014comm:
`run_scaling.py --mpicount --parser openfoam` + `run_baseline.sh`, pinned, 1 thread, long and short runs. 3 interleaved rounds, with the
order reversed in even rounds.

| point | case | np | pimpleFoam cells per rank | stands for | c_cell, ns (median round; the 3 rounds) |
|---|---|---|---|---|---|
| b23 | SIZE 2x3 (360k) | 4 | 90k | strong $10^4$ (100k) | **3014.0** (3008.9 / 3012.0 / 3017.8) |
| s6 | stock (60k) | 6 | 10k | strong $10^5$ (10k) | **2192.2** (2296.5 / 2188.5 / 2249.3) |
| x4c | x4 (240k) | 4 | 60k | control | 2624.6 (2614.5 / 2631.6 / 2623.3); o014comm's x4: 2634.7 (−0.4 %) |

**Projection** (`proj.py`, `proj.md`). v8c with pimpleFoam's 5 points. Ours, the network (ASSUMED) and everything else are exactly v8c.

| row (mixed, strong) | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ |
|---|---|---|---|---|---|---|---|
| v8c as published (pimpleFoam 3 points) | 1.41 | 1.37 | 1.06 | 1.20 | 1.14 | 1.43 | 1.84 |
| v8c, pimpleFoam 5 points | 1.41 | 1.37 | **1.17** | 1.20 | 1.31 | 1.64 | 2.12 |
| pimpleFoam point used (5 points) | x16 | x16 | b23 | x4 | s6 | s6 | s6 |

Weak scaling is unchanged at 1.36–1.37, since its point is x16 either way.

**Reading.**
- **At $10^4$, the smallest margin, the like-for-like point (np 4, 90k per rank) raises the ratio from 1.06 to 1.17.** pimpleFoam's cost per
  cell grows with its cells per rank (cache), and v8c took it from the smaller x4 point. So the published 1.06 was conservative.
- The control reproduces o014comm's x4 point within 0.4 %, so the machine has not drifted.
- **At $10^5$ and above, the s6 point is not like for like.** It runs 6 busy cores against 4 in every other point, ours included, and
  more cores per node share memory bandwidth. Its 2192 ns at 10k per rank is above stock's 1744 ns at 15k per rank on 4 cores. So the
  1.31 / 1.64 / 2.12 are not adopted. A 10k-per-rank point at np 4 needs a mesh smaller than the stock one, which tiling cannot make.

**Recommendation.** Keep v8c as published as the primary rows; they are conservative where this check could test it. Record this check in the
caveat: "pimpleFoam checked at $10^4$ (90k/rank, np 4): 1.17 instead of 1.06".
