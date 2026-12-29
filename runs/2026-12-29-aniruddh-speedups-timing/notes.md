# Clean timing of the three speed-ups for GRI (A-075, A-076, A-077)

**Not a speed-up over OpenFOAM and not a scored run:** our solver against itself, to decide what is adopted. Rule fixed beforehand: at least 5 % less time for the whole run, on top of the version before.
200x80, GRI, full 0.5 s, output off, 4 ranks, three rounds, versions in turn. host6 (`aniruddh-lab-xeon4410t-1`), package 1, cores 10 to 13, one rank per core, normal priority, 29 Dec 2026, 17:23 to 18:17 UTC.
Run with `bench/perf_counterflow2d.py` (#251, #256): 60 s pre-burn, address randomisation off, start only with less than one core busy, runs disturbed by others or throttled are repeated. Our own reference run was paused.
**21 runs, none discarded; throttled 0 ms in all; others' load before each at most 0.35 cores.**

## First series: each on top of the one before
| version | median [s] | spread | against the one before |
|---|---|---|---|
| two stages (main, cad64e41) | 51.37 | 1.0 % | |
| + kept matrices (A-075, `keep_lu = 5`) | 50.92 | 1.2 % | **0.9 % less: rejected** |
| + cold cells (A-076, `keep_cold = 16`) | 44.97 | 0.7 % | 11.7 % less |
| + 32-bit transport (A-077) | 42.00 | 0.7 % | 6.6 % less |

## Second series: without kept matrices (`keep_lu = 0`)
| version | median [s] | spread | against the one before |
|---|---|---|---|
| two stages (main, cad64e41) | 51.91 | 1.9 % | |
| + cold cells (A-076) | 44.60 | 0.3 % | **14.1 % less: adopted** |
| + 32-bit transport (A-077) | 41.54 | 0.3 % | **6.9 % less: adopted** |

Both together: 20.0 % less than main.

## Why kept matrices gain so little here
38.7 % of the chemistry steps reuse a matrix, but the time per cell and step only falls from 8.68 to 7.86 us, and packing and moving the matrices between ranks costs 1.0 s more (raw file, first round). With cold cells in place only 22.5 % of the steps
reuse one, and the version without kept matrices is as fast or faster (41.54 against 42.00 s). A single clean round on a lab PC (narrower vectors) had shown 7 %; it is not used. That the vector width explains the difference is a guess, not tested.

## Limits
- The timed binaries still contained the code for kept matrices, switched off in the second series. The pull requests are without it (accuracy: record `final-set-accuracy`).
- One machine. One of two packages, the other one idle.
