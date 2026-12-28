# O-028: where the GRI chemistry time goes; error of TDAC, seulex and our kernel per chemistry step

**Question.** What costs time in our GRI chemistry, how large is the error of the code we compare with, and what is worth attacking? No speed-up is quoted here.

Case `counterFlowFlame2D_GRI` (53 species, 325 reactions), 100x40. Machine: `aniruddh-lab-12900k-2`. Our code: branch of task O-028 (8bc61840), built with `CF2D_CHEM_PROFILE=ON`.
Kernel timings and the full runs of our solver: one core each, machine otherwise idle (queue's exclusive slot, job 638), best of 5. TDAC cost: full tutorial run, one core.

## 1. A full run of ours, one core (`raw/full-run.txt`; settings of record: relative tolerance 1e-3, absolute 1e-10 kmol/kg, `keep_rate` 1)
Chemistry 94.8 s of 100.7 s, scalar transport 4.9, pressure 0.6, momentum 0.2. Integrated: 40.7 % of the cell steps, 2.42 integration steps each. With `keep_rate` 0: chemistry 146.8 s of 152.6 s.

## 2. Inside our kernel (`raw/balanced-kernel.txt`; the solver's own calls, all cells of a step)
| part of the time | rate constants, thermodynamics | rates with Jacobian | other rates | triangular solves | LU | rest |
|---|---|---|---|---|---|---|
| share, the same within 1 point at all five times | 36.5 % | 22 % | 13.5 % | 14 % | 10.5 % | 3 % |

| time [s] | 0.02 | 0.05 | 0.1 | 0.2 | 0.49 |
|---|---|---|---|---|---|
| µs per cell at 1e-1 | 43.0 | 34.8 | 30.4 | 17.8 | 14.2 |
| steps per cell at 1e-1, 1e-3 | 3.0, 4.2 | 2.4, 3.6 | 2.0, 2.7 | 1.2, 1.4 | 1.0, 1.0 |

One integration step costs the same everywhere (14 µs), so cost = steps. At 0.1 s the hottest 12 % of the cells (above 1600 K) take 44 % of the steps, and the coldest 44 % take 22 %.

## 3. Error of one chemistry step, each code on the states of the TDAC run (`raw/tdac-states.txt`)
Against our kernel at 1e-8 (its own uncertainty is below 4e-6). Every error is divided by that species' **largest change in one chemistry step** in any cell, not by its range in the field, so these numbers
are much larger than field errors and must not be compared with the caps of ADR-0010. Overall: rms over the cells of the worst of the 53 species. Gated: rms over the cells, worst of CH4, O2, CO2, H2O, CO, OH.

| overall / gated, at | 0.02 s | 0.05 s | 0.1 s | 0.2 s | 0.49 s |
|---|---|---|---|---|---|
| TDAC, as shipped | 1.8e-1 / 9.1e-3 | 2.9e-1 / 4.0e-3 | 3.2e-1 / 4.2e-3 | 2.8e-1 / 4.5e-3 | 2.8e-1 / 4.1e-3 |
| `seulex`, relative tolerance 1e-1 (as shipped) | 1.2e-2 / 9.0e-4 | 2.2e-2 / 2.4e-3 | 1.7e-2 / 3.1e-3 | 2.9e-2 / 3.4e-3 | 2.3e-2 / 1.8e-3 |
| `seulex`, 1e-2 | 2.7e-3 / 7.9e-5 | 2.5e-3 / 4.1e-4 | 3.0e-3 / 7.9e-4 | 4.0e-3 / 7.7e-4 | 2.9e-3 / 5.8e-4 |
| `seulex`, 1e-3 | 7.6e-4 / 2.6e-5 | 5.3e-4 / 5.0e-5 | 3.6e-4 / 1.1e-4 | 8.5e-4 / 1.2e-4 | 9.7e-4 / 9.6e-5 |
| ours, 1e-1 | 1.4e-2 / 2.8e-4 | 1.3e-2 / 1.8e-3 | 1.7e-2 / 7.6e-4 | 6.0e-2 / 1.1e-3 | 4.1e-2 / 8.2e-4 |
| ours, 1e-2 | 2.3e-3 / 4.3e-5 | 3.6e-3 / 3.1e-4 | 5.3e-3 / 1.2e-4 | 6.9e-3 / 1.6e-4 | 4.9e-3 / 2.0e-4 |
| ours, 1e-3 | 6.2e-4 / 1.3e-5 | 7.6e-4 / 6.8e-5 | 1.1e-3 / 6.6e-5 | 1.4e-3 / 1.1e-4 | 8.1e-4 / 9.5e-5 |

- These states come from the stock splitting, without transport as a source, so a step is stiffer than in our solver (7 to 8 steps per cell instead of 1 to 3). They compare the integrators, not the solvers.
- **TDAC's step error over all species is 10 to 19 times that of `seulex` at its shipped tolerance.** On the gated species it is 10 times larger at 0.02 s and 1.3 to 2.3 times larger later. So its table and its
  mechanism reduction set it, not its integrator.
- Our kernel at 1e-1 against `seulex` at 1e-1: on the gated species 0.25 to 0.75 of its error at every state; over all species between 0.6 and 2.1 times.
- **On balanced states (our solver's own calls) our overall error stops at 0.2 to 3e-2**, whatever the relative tolerance (`raw/balanced-species.txt`). Trace radicals set it (CH2CO, C3H7, CH2CHO, CH): they stay below
  the *absolute* tolerance of 1e-10 kmol/kg. The gated species are at 1e-3 at 0.02 s, at most 1e-4 at 0.05 and 0.1 s, and below 1e-5 later.
- The µs/cell in this raw file are **not timings**: other jobs were running.

## 4. TDAC's cost over its run (`raw/tdac-timing.txt`)
1770 s, of which chemistry 1685 s. 83 % of the cell steps are retrieved from the table and cost 22.5 s in total; the rest are integrated and cost about 1490 µs each, 1250 of them in the integrator.

| time [s] | 0.02 | 0.05 | 0.1 | 0.2 | 0.3 | 0.49 |
|---|---|---|---|---|---|---|
| whole step, µs per cell | 489 | 742 | 654 | 314 | 100 | 77 |

## 5. What to attack, with the bound each has on the whole run (one core, 100x40; everything else kept)
| # | idea | bound | basis |
|---|---|---|---|
| 1 | looser tolerances, so fewer steps and more reused rates | 3.2x | trial runs: 3.7 times fewer integration steps, gated fields move by at most 3e-4 (own record with O-029) |
| 2 | 32-bit kernel | 1.9x | twice the cells per vector; accuracy unknown |
| 3 | cheaper rate constants | 1.5x | 36.5 % of the kernel |
| 4 | keep the Jacobian and LU over several steps | 1.4x | LU and about 18 of the 22 points of "rates with Jacobian" |
| 5 | two stages instead of four | 1.5x | 1.55x per step measured, but it needs more steps |
| 6 | scalar transport | 1.05x now | **grows after #1:** about half the run on 200x80 with looser tolerances, so O-031 should then come before the kernel |

Bounds multiply only partly: #3, #4 and #5 attack overlapping parts. **Next:** #1 (O-029), then O-031 or #4, whichever the new profile says.
