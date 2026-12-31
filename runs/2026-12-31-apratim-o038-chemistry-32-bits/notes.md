# Jacobian, LU and solves of the GRI chemistry in 32 bits (O-038)

**Result: the prototype meets every accuracy condition and takes no extra steps; whether it is worth 5 % of a run on the target needs one clean timing.** Branch `apratim/O-038-chem32` (806b259a, from 08a2fbcc), card `reduced-precision-chemistry-matrix`.
**On the way: a batch wider than one vector makes the 64-bit kernel cheaper too**, by an existing build option and without changing the method. On the laptop that is more than 32 bits bring. It should be timed first.

Nothing here is a speed-up claim. Times are indications from one laptop (2 doubles per vector, GCC 16).

## 1. The bound
The profile of `o028-chemistry-profile` is out of date: A-074 removed 256 exponentials per evaluation, and GRI now takes two stages. From its costs per call and the A-074 and O-029 times:

| per cell and step | constants | rates, twice | Jacobian alone | LU | solves | rest | sum |
|---|---|---|---|---|---|---|---|
| us, lab PC, 4 doubles per vector | 1.1 | 1.2 | 2.3 | 1.4 | 0.95 | 0.3 | 7.3 (measured 7.35) |

- 32 bits can serve 59 to 64 % of the kernel, at best halved: 30 % of the kernel, which is 44 % of the run (`speedups-timing`): **14 % of the run.**
- From the timing machine: skipping Jacobian and LU in 38.7 % of the steps took 9.4 % off a step (A-075), so the two are worth at least 24 % there: **8 % of the run.**
- Counted from the mechanism (`raw/counts.txt`): 5926 updates of the Jacobian, 9932 multiply-subtracts in the LU, 1393 per solve.

## 2. What was built
Jacobian, LU and solves in 32 bits; rates, right-hand sides, error estimate and state in 64. A batch holds two vectors of doubles, so one of floats. `-DCF2D_CHEM_MATRIX64=ON` gives 64 bits: the same fields as the frozen solver in every digit written (GRI, 100x40 and 200x80, 8 ranks, 0.5 s).

## 3. Accuracy, whole runs
Largest change over 0.2, 0.3 and 0.5 s against 08a2fbcc; element totals at every step. Settings of the scored runs. Allowed: 2e-4, and 0.2 % for the elements.

| GRI | T | CH4 | O2 | CO2 | H2O | CO | OH | Ux | Uy | heat | peak T | flame [mm] | steps per cell | largest element error |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 200x80, 8 ranks | 3.5e-6 | 8.5e-7 | 3.2e-6 | 7.9e-6 | 2.8e-6 | 1.7e-5 | 6.8e-5 | 1.0e-5 | 5.0e-6 | 2.9e-5 | 7.4e-6 | 2.2e-5 | 1.81 (was 1.81) | 0.174 % (was 0.174 %) |
| 200x80, 1 rank | 3.5e-6 | 6.9e-7 | 4.2e-6 | 7.5e-6 | 3.8e-6 | 1.9e-5 | 6.5e-5 | 8.8e-6 | 6.2e-6 | 2.7e-5 | 2.7e-6 | 6.1e-5 | 1.81 (1.81) | 0.174 % (0.174 %) |
| 100x40, 8 ranks | 4.9e-6 | 9.0e-7 | 6.1e-6 | 1.3e-5 | 3.6e-6 | 2.6e-5 | 1.2e-4 | 1.5e-5 | 1.0e-5 | 4.8e-5 | 5.0e-6 | 2.8e-5 | 2.50 (2.49) | 0.361 % (0.361 %) |
| *for scale: frozen, 200x80, 1 against 8 ranks* | 3.1e-6 | 7.2e-7 | 3.2e-6 | 7.8e-6 | 2.5e-6 | 1.9e-5 | 6.9e-5 | 1.2e-5 | 6.9e-6 | 3.4e-5 | 3.0e-6 | 2.5e-5 | | |

- 100x40 is above the element limit before and after; it is not the scored mesh. Flow steps and largest mass error are the same in all pairs.
- **On stored calls** (200x80, 0.02 to 0.2 s; tolerances of the solver and ten times tighter): steps, rejections and errors are the same in every printed digit.
- **Unit test:** atoms are conserved to 4e-9, before 4e-15. Its limit is 1e-7 with 32 bits (1e-10 with 64), changed on the branch for that reason; all other checks are as before.

## 4. Range and pivots (`raw/watch.txt`)
- **Smallest pivot:** 0.998 of $1/(h\gamma)$ or more in all batches looked at, with tight tolerances too. No growth.
- **Subnormal numbers:** in the first version nearly every LU made some (690 000 entries in 336 000 batches at 0.05 s). Now entries and multipliers below 1e-18 become zero, against a diagonal above 1e3. No subnormal entry is left; 0.2 to 9 % of the LUs still meet one in passing.
  The laptop has no penalty for them, so this could not be timed here.
- **Rate constants** reach 4e12, far from the limit of 32 bits.

## 5. Kernel time on the laptop (`raw/kernel.txt`; best of 5 calls, two rounds, the smaller)
| cells per batch, matrix | 0.05 s, us per cell | | 0.2 s | | Jacobian alone, LU, solves at 0.05 s |
|---|---|---|---|---|---|
| 2, 64 bits (frozen solver) | 45.9 | | 63.1 | | 15.8, 10.3, 3.0 |
| 4, 64 bits | 35.3 | -23 % | 48.7 | -23 % | 11.4, 7.0, 2.5 |
| 4, 32 bits | 30.0 | -35 % | 41.0 | -35 % | 8.8, 5.9, 1.6 |
| 8, 64 bits | 29.9 | -35 % | 40.3 | -36 % | 8.7, 6.3, 1.7 |
| 8, 32 bits | 25.2 | -45 % | 33.7 | -47 % | 6.7, 4.4, 1.2 |

- **32 bits at equal batches: 15 to 16 %.** The bound of 30 % is not reached: each entry also costs an index and a loop start.
- **Wider batches: 23 and 35 %**, for the same reason: those costs are shared by more cells.
- **Whole runs** (200x80, 4 ranks, two rounds, `raw/laptop-runs.txt`): 147 and 143 s with batches of 2; 112 and 111 with 4; 101 and 101 with 8; with 32 bits 106 and 104 (4 cells), 93 and 108 (8 cells). The last figure was disturbed. So 32 bits took about 6 to 8 % off a whole run at equal batches.

## 6. What the target may show instead
- A vector there holds 4 or 8 doubles, so the costs per entry are already shared by 4 or 8 cells. **The batch effect should be smaller.**
- The laptop's first-level cache is 128 kB, common x86 cores have 32 to 48 kB. The matrix of 8 cells takes 89 kB in 64 bits and 45 kB in 32. So 32 bits may help more there than here, and wide batches in 64 bits less.
- **Idle lanes** grow with the batch and with ranks: 100x40 on 8 ranks 4.9 % instead of 1.3 %, 200x80 on 8 ranks 1.5 % instead of 0.4 %.

## 7. The timing that decides
GRI, 200x80, 4 ranks, versions in turn, after the campaign. $n$ = doubles per vector: (a) 64 bits, $n$ cells (frozen), (b) 64 bits, $2n$, (c) 32 bits, $2n$ (default of the branch), (d) 32 bits, $4n$. Build options in the card.
**Proposed rule, fixed now:** a wider batch is adopted if (b) takes at least 5 % less than (a); 32 bits if the better of (c) and (d) takes at least 5 % less than the better of (a) and (b).

## Files
`raw/`: `whole-compare.txt`, `kernel.txt`, `laptop-runs.txt`, `watch.txt` (final code), `counts.txt`; the scripts (`$REPO` stands for the clone; `whole.py` runs beside `diff.py` of record `o037-second-version`).
