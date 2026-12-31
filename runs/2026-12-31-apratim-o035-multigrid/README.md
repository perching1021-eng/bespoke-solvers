# Multigrid for the pressure solve beyond 64 ranks: not worth it once A-079 is in (O-035)

**Recommendation: do not build it.** Take the absolute stop (A-079), then rows and columns (O-033), and put two of the three all-reduces of an iteration into one.
Multigrid would then save at most 3 % of a step up to 128 ranks and 6 % at 256. At 1024 and 2048 ranks it saves between nothing and 31 %, depending on one network property we have not
measured, and there every variant runs at 35 % efficiency or less. If a cluster run shows all-to-all messages costing a full latency each, the question is open again.

**All times are PROJECTED** (`bench/model/counterflow2d.py --multigrid`, branch `apratim/O-035-multigrid`; assumed network, GRI chemistry). Iterations are measured. No solver code was written.

## 1. Convergence, on the solver's own pressure problems
Prototype: conjugate gradients (CG), preconditioned by today's constant-density line solve or by one V-cycle (one Jacobi sweep down and one up, linear transfers; x is coarsened alone
until the cells are nearly square; the coarsest 25x20 cells solved directly). Problems saved by the solver (08a2fbcc plus a write statement). Density ratio 6.5 to 8.4.

| iterations per step, GRI, 200x80, mean of 60 steps over 0.5 s | present stop | with A-079's absolute stop |
|---|---|---|
| line solve (the solver itself: 8.0 and 3.4) | 8.02 | 3.37 |
| **V-cycle, 1+1 Jacobi** | **4.00** | **2.12** |
| V-cycle, 2+2 Jacobi (5 exchanges per level instead of 3) | 3.02 | 1.75 |

| residual factor per iteration, range over the saved times | 200x80 GRI | 200x80 | 400x160 | 800x320 |
|---|---|---|---|---|
| line solve | 0.39 to 0.46 | 0.37 to 0.46 | 0.32 to 0.50 | 0.31 to 0.49 |
| V-cycle, 1+1 Jacobi | 0.13 to 0.18 | 0.12 to 0.18 | 0.13 to 0.21 | 0.15 to 0.24 |

(The last three columns: one reaction.) Multigrid works, and its factor changes little with the mesh (settled flame: 0.12 to 0.15, then 0.13 to 0.16, then 0.16 to 0.17). The absolute stop takes away most of its advantage: 4 iterations saved become 1.3.

## 2. What one rank sends per step for the preconditioner (present stop / absolute stop)
Inner rank. V-cycle: 3 exchanges per level, blocks gathered on fewer ranks where they get below 2 cells, plus one cycle's worth per step for setting up the levels.
| mesh | ranks | messages: as built | rows and columns | V-cycle | kB: as built | rows and columns | V-cycle |
|---|---|---|---|---|---|---|---|
| 400x160 | 32 | 600 / 258 | 269 / 116 | 260 / 161 | 506 / 218 | 758 / 326 | 110 / 68 |
| 400x160 | 64 | 1232 / 530 | 521 / 224 | 300 / 186 | 253 / 109 | 379 / 163 | 81 / 50 |
| 400x160 | 256 | 4519 / 1945 | 1090 / 469 | 305 / 189 | 63 / 27 | 95 / 41 | 71 / 44 |
| 400x160 | 512 | 8564 / 3686 | 1217 / 524 | 330 / 205 | 32 / 14 | 47 / 20 | 58 / 36 |
| 400x160 | 1024 | 17159 / 7385 | 2228 / 959 | 340 / 211 | 16 / 7 | 24 / 10 | 56 / 35 |
| 400x160 | 2048 | 33338 / 14348 | 2481 / 1068 | 350 / 217 | 8 / 3 | 12 / 5 | 53 / 33 |
| 800x320 | 32 | 600 / 258 | 269 / 116 | 320 / 198 | 2022 / 870 | 3034 / 1306 | 164 / 101 |
| 800x320 | 64 | 1232 / 530 | 521 / 224 | 360 / 223 | 1011 / 435 | 1517 / 653 | 123 / 76 |
| 800x320 | 256 | 4519 / 1945 | 1090 / 469 | 365 / 226 | 253 / 109 | 379 / 163 | 92 / 57 |
| 800x320 | 512 | 8564 / 3686 | 1217 / 524 | 390 / 242 | 126 / 54 | 190 / 82 | 72 / 44 |
| 800x320 | 1024 | 17159 / 7385 | 2228 / 959 | 400 / 248 | 63 / 27 | 95 / 41 | 68 / 42 |
| 800x320 | 2048 | 33338 / 14348 | 2481 / 1068 | 410 / 254 | 32 / 14 | 47 / 20 | 61 / 38 |

All-reduces per step, the same for every variant at equal iterations: 3 per iteration + 4. Present stop: 28 (line solve), 16 (V-cycle). Absolute stop: 14 and 10. All meshes and rank counts: `raw/savings.txt`.

## 3. Time per step [us], PROJECTED
| | 400x160: 256 | 1024 | 2048 ranks | 800x320: 256 | 1024 | 2048 ranks |
|---|---|---|---|---|---|---|
| as built, present stop | 11165 | 34967 | 67344 | 19030 | 37620 | 69065 |
| rows and columns, present stop | 4863 | 5235 | 5556 | 12879 | 7938 | 7302 |
| rows and columns, absolute stop | 3805 | 3168 | 3180 | 11457 | 5753 | 4861 |
| the same, 2 all-reduces per iteration | 3699 | 3036 | 3034 | 11351 | 5621 | 4716 |
| V-cycle, absolute stop, 2 all-reduces | 3576 | 2303 | 2106 | 11030 | 4864 | 3802 |

Step time saved by the V-cycle over rows and columns, both with 2 all-reduces per iteration (range over the meshes; from 1024 ranks 400x160 to 1600x640):
| stop | all-to-all messages | 64 ranks | 256 | 1024 | 2048 |
|---|---|---|---|---|---|
| present | each costs a full latency (the model so far) | 7 to 10 % | 8 to 25 % | 17 to 45 % | 23 to 51 % |
| present | sent together: a quarter for each after the first | 3 to 7 % | -1 to 7 % | 7 to 11 % | 7 to 15 % |
| absolute | each a full latency | 0 to 3 % | 3 to 6 % | 7 to 24 % | 10 to 31 % |
| **absolute** | **sent together** | **-4 to 3 %** | **-11 to 2 %** | **-3 to 2 %** | **-1 to 1 %** |

I think "sent together" is nearer the truth: an all-to-all posts all its messages at once, while each exchange of a V-cycle has to wait for the one before. A quarter is an ASSUMPTION.
Efficiency of rows and columns with the absolute stop is below one half from 64 ranks on 200x80, 128 on 400x160 and 800x320 and 256 on 1600x640, and is 0.04 to 0.34 at 1024 and 2048. The V-cycle does not move that limit.

## 4. Do the all-reduces matter?
Yes, a little, and part of the cost is free to remove. With the absolute stop they are 7 to 15 % of a step at 1024 and 2048 ranks on 400x160 and 800x320 (rows and columns).
Computing r·Ad and Ad·Ad together with d·Ad gives the new residual norm without its own all-reduce, and f·f joins the first r·z: 2 per iteration instead of 3, 2 to 5 % of a step there.
Tested in the prototype: the same iteration count in 160 of 160 solves, norm right to 2e-8. A few lines in the solver, for after the scorecards.

## 5. What is not known
- The network, above all what a message in an all-to-all costs. A test of a few minutes on the real cluster decides it. If it is a full latency, multigrid saves 7 to 31 % from 1024 ranks.
- Iterations with GRI on finer meshes: 3.4 and 2.1 are the 200x80 values. With one reaction the absolute stop leaves 0 or 1 iterations from 0.1 s on for 400x160 and 800x320, which makes multigrid matter even less.
- Work of a V-cycle: assumed equal to the line solve. Twice as much changes a step by less than 1 % from 64 ranks on. One laptop, nothing timed.
- After these steps the halo exchanges are the largest communication (800x320, 1024 ranks: 1.7 of 5.6 ms per step, against 1.6 ms for all messages of the pressure solve). That is the better next target.

## Files
`raw/convergence.txt` (all variants and times), `raw/average-gri-200x80.txt`, `raw/two-reductions.txt`, `raw/model.txt`, `raw/savings.txt`; scripts `proto.py` (self-test inside), `average.py`, `two_reductions.py`, `savings.py`; `hook.cpp.txt`: the write statement.
