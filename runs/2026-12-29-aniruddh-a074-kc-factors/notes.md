# A-074: reverse rates from one factor per species

**What changed.** The kernel took $1/K_c$ of each reversible reaction from a sum of $\ln K_c$ and an exponential: 309 exponentials per evaluation with GRI. Now it computes one factor per species, $s_i=(p^\circ/RT)\,e^{-g_i/RT}$, and
$1/K_c=\prod_\mathrm{reactants}s_i/\prod_\mathrm{products}s_j$: 53 exponentials. The mathematics is the same.

**Versions.** main with #238 (`main`) against the same plus A-074 (`kc`). GRI, `chem_rel=1e-2`, `chem_abs=1e-8`, `keep_rate=1`, full 0.5 s.

## Timing
lab-2 (`aniruddh-lab-12900k-2`), exclusive queue slot, one P-core per rank, versions in turn, three runs each. Median (smallest .. largest). Raw: `raw/lab-2-timing.txt`.

| case | version | us per cell step | kernel, slowest rank [s] | wall [s] |
|---|---|---|---|---|
| 100x40, 1 rank | main | 13.32 (13.31..13.34) | 24.4 | 30.25 (30.20..30.26) |
| | kc | 10.72 (10.71..10.84) | 19.6 | 25.49 (25.40..25.67) |
| 200x80, 4 ranks | main | 13.73 (13.68..13.81) | 30.1 | 58.01 (57.80..58.01) |
| | kc | 11.17 (11.02..11.86) | 24.5 | 52.32 (51.52..56.33) |

Kernel 19 to 20 % faster, the whole run 16 % (1 rank) and 10 % (4 ranks). One of the three 4-rank `kc` runs was slow in the scalars too (12.9 s against 9.7 and 10.0), so something disturbed it; it is kept in the table.
A comparison of two versions of our own solver, not a speed-up against OpenFOAM.

## Accuracy
- Every cell integrated every step (`keep_rate=0`), 100x40 and 200x80, 0.1 to 0.5 s: gated quantities change by at most 1.9e-10 (rms over range), any species by at most 4.1e-7 (HCNN).
- With `keep_rate=1`, two to three trace species (C3H7, CH2CHO, CH3O) change by more than 1 %. That is the known noise of the reuse rule: any rounding change does it (record `o029-gri-tolerances`).
- Stored states at 0.02 to 0.2 s: same steps and same errors, 12 to 15 % fewer us per cell on host6 (`raw/kernel-stored-states.txt`; a shared machine).

## Range of the factors
`chem_check REACTIONS THERMO factors -` follows the kernel's order of multiplication for all 309 reversible reactions, 200 to 4000 K (`raw/factors-range.txt`). Factors reach 1e±180 at 200 K, everything on the way stays between 1e-218 and 1e180, and
the reverse constants agree with the sum of $\ln K_c$ to 7.1e-14. It is safe because each reactant's factor is multiplied by a product's inverse factor first.

## Tried and dropped
1. **Rate constants of stages 2 to 4 from stage 1** by a short series in the temperature change (the task's first idea): 1 % faster on settled states, 7 to 12 % slower during ignition, where T moves too far between the stages.
2. **Fall-off reactions in one contiguous loop** (Troe terms): 1.5 to 3 % faster, not worth the code.

Both screened on stored states on host6.
