# O-029: tolerances of the GRI chemistry in counterflow2d

**Result: relative tolerance 1e-2 and absolute 1e-8 kmol/kg** (before: 1e-3 and 1e-10), `keep_rate` 1. First proposed with 1e-7; changed to 1e-8 in the review of #235, because of the species that are not gated (section 5). Chosen from our own convergence only: neither the distance to OpenFOAM nor the hold-out was used.
Case `counterFlowFlame2D_GRI`, 100x40 and 200x80, full 0.5 s. This record compares versions of our own solver; it quotes no speed-up over OpenFOAM.

## 1. Accuracy (host6, shared: no timing) — `raw/accuracy.txt`
Reference per mesh: our own run at 1e-4, 1e-12 (T: 1e-4 K) with `keep_rate` 0. Errors by `accuracy.py` of ADR-0010 (draft, #226). **Largest change over the gated fields, at 0.1 / 0.2 / 0.3 / 0.5 s:**

| rel., abs. tolerance | rates kept | 100x40 | 200x80 |
|---|---|---|---|
| 1e-3, 1e-10 (before) | yes | 2.0e-5 / 1.8e-6 / 5.0e-6 / 4.6e-6 | 6.0e-6 / 5.8e-6 / 1.0e-5 / 4.6e-6 |
| **1e-2, 1e-8 (chosen)** | **yes** | **1.5e-4 / 2.5e-4 / 2.6e-4 / 9.1e-5** | **1.4e-4 / 2.8e-4 / 2.0e-4 / 1.2e-4** |
| 1e-2, 1e-7 | yes | 3.5e-4 / 4.5e-4 / 4.7e-4 / 3.8e-4 | 3.2e-4 / 3.9e-4 / 4.3e-4 / 2.8e-4 |
| 1e-2, 1e-8 | no | 1.4e-4 / 2.4e-5 / 9.4e-6 / 5.0e-6 | 2.1e-5 / 8.6e-6 / 2.6e-6 / 1.4e-6 |
| 1e-2, 1e-7 | no | 3.0e-4 / 3.9e-5 / 1.1e-5 / 4.4e-6 | 1.9e-4 / 1.4e-5 / 2.6e-6 / 1.4e-6 |

**Per field, the largest over the four gated times** (rms over range; heat and peak T relative; flame position in mm):

| mesh | tolerances | rates kept | T | CH4 | O2 | CO2 | H2O | CO | OH | Ux | Uy | heat | peak_T | flame_mm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100x40 | 1e-3, 1e-10 | yes | 7.0e-6 | 1.0e-6 | 6.1e-6 | 1.0e-5 | 6.4e-6 | 1.2e-5 | 2.0e-5 | 1.1e-5 | 3.7e-6 | 3.2e-5 | 3.2e-6 | 1.0e-5 |
| 100x40 | 1e-2, 1e-8 | no | 6.0e-5 | 1.0e-5 | 4.1e-5 | 8.2e-5 | 4.3e-5 | 1.1e-4 | 1.4e-4 | 7.7e-5 | 3.2e-5 | 2.6e-4 | 3.9e-5 | 1.3e-5 |
| 100x40 | 1e-2, **1e-8** | **yes** | 6.5e-5 | 9.6e-6 | 4.2e-5 | 8.9e-5 | 4.4e-5 | 1.6e-4 | 2.6e-4 | 6.9e-5 | 2.2e-5 | 2.4e-4 | 4.4e-5 | 2.0e-4 |
| 100x40 | 1e-2, 1e-7 | no | 1.0e-4 | 2.9e-5 | 6.9e-5 | 1.4e-4 | 8.5e-5 | 2.6e-4 | 3.0e-4 | 1.2e-4 | 4.9e-5 | 3.8e-4 | 1.1e-4 | 2.3e-4 |
| 100x40 | 1e-2, 1e-7 | yes | 1.2e-4 | 2.7e-5 | 7.7e-5 | 1.8e-4 | 8.6e-5 | 3.4e-4 | 4.7e-4 | 1.1e-4 | 3.5e-5 | 3.8e-4 | 1.2e-4 | 6.8e-4 |
| 200x80 | 1e-3, 1e-10 | yes | 2.1e-6 | 5.8e-7 | 1.3e-6 | 3.6e-6 | 1.4e-6 | 1.0e-5 | 8.3e-6 | 2.2e-6 | 1.4e-6 | 1.2e-5 | 1.2e-6 | 1.0e-5 |
| 200x80 | 1e-2, 1e-8 | no | 5.1e-6 | 2.0e-6 | 2.8e-6 | 6.4e-6 | 8.0e-6 | 1.1e-5 | 2.1e-5 | 4.2e-6 | 8.1e-7 | 2.6e-6 | 2.3e-6 | 2.0e-5 |
| 200x80 | 1e-2, **1e-8** | **yes** | 4.0e-5 | 9.9e-6 | 2.8e-5 | 7.8e-5 | 2.7e-5 | 2.2e-4 | 2.8e-4 | 2.4e-5 | 1.4e-5 | 1.7e-4 | 2.7e-5 | 2.3e-4 |
| 200x80 | 1e-2, 1e-7 | no | 8.8e-6 | 2.9e-6 | 5.9e-6 | 1.8e-5 | 2.1e-5 | 1.9e-4 | 4.8e-5 | 6.4e-6 | 1.6e-6 | 1.3e-5 | 8.1e-6 | 3.4e-5 |
| 200x80 | 1e-2, 1e-7 | yes | 5.4e-5 | 1.3e-5 | 3.9e-5 | 1.0e-4 | 4.0e-5 | 2.8e-4 | 4.3e-4 | 3.2e-5 | 2.2e-5 | 1.9e-4 | 3.8e-5 | 4.7e-4 |

- The largest is OH or CO. For the chosen setting T changes by at most 6.5e-5, heat release by 2.4e-4, peak T by 4.4e-5 and the flame position by 2.3e-4 mm (all four times, both meshes).
- **Tolerance and kept rates, apart:** at 0.1 s the tolerance makes the change. From 0.2 s on nearly all of it comes from keeping rates, because a kept rate may be wrong by one tolerance.
- Not gated: at 0.02 s CO changes by 7.1e-4 (100x40) and 1.0e-3 (200x80), at 0.05 s the largest is 2.8e-4 (OH) and 1.1e-4 (CO). With 1e-7: 3.7e-3 and 2.2e-3, then 1.5e-3 and 1.1e-3.
- **Totals of the elements** at the chosen setting, largest error at any step (limit 0.2 % on 200x80): C 0.021 %, H 0.007 %, O 0.006 %, N 0.174 %, the same as before and with 1e-7. On 100x40 N reaches 0.36 % (in the first 0.2 ms), also as before:
  it is the mass error of the first steps, not the chemistry (`raw/all-species-1e-8.txt`; with 1e-7 `raw/elements-noise.txt`).

## 2. Cost (`aniruddh-lab-12900k-2`, exclusive slot, jobs 650 and 6505) — `raw/timing.txt`
Wall time of the full run [s], median of 3 (one run each where marked). Output off. Load sharing on.

| rel., abs. tolerance | rates kept | cells integrated x steps each: 100x40 | 200x80 | 100x40, 1 rank | 200x80, 4 ranks | chemistry / scalars on 200x80 |
|---|---|---|---|---|---|---|
| 1e-3, 1e-10 (before) | yes | 40.3 % x 2.42 | 33.2 % x 1.70 | 96.4 | 169.3 | 124.5 / 42.7 |
| 1e-3, 1e-10 | no | 100 % x 1.57 | 100 % x 1.23 | 149.9 (one) | 306.5 (one) | 261.2 / 46.9 |
| **1e-2, 1e-8 (chosen)** | yes | 19.2 % x 1.37 | 13.8 % x 1.17 | **31.1** | **87.4** | 42.6 / 43.1 |
| 1e-2, 1e-7 | yes | 16.0 % x 1.16 | 11.7 % x 1.05 | 23.6 | 76.9 | 32.4 / 41.6 |
| 1e-2, 1e-7 | no | 100 % x 1.02 | 100 % x 1.01 | 98.5 (one) | 255.8 (one) | 209.5 / 49.2 |

Spread (largest over smallest) at most 3.8 % on 200x80. On 100x40 one repeat of three was slower for 1e-2, 1e-8 (34.2 against 31.0) and for 1e-2, 1e-7 (27.1 against 23.6), in the chemistry only; cause not found.

- Loosening the relative tolerance alone does less: trace species below the *absolute* tolerance set the step and decide which cells are integrated again (`raw/sweep-100x40.txt`).
- On 200x80 the transport of the scalars now costs as much as the chemistry. Next is therefore O-031, not the kernel.

## 3. Kept rates make the run sensitive to rounding — `raw/noise-oh.txt`, `raw/noise-builds.sh`
Two builds that differ only in fused multiply-add, same settings. OH, over its range, at 0.5 s: largest cell (rms).

| | 100x40 | 200x80 |
|---|---|---|
| 1e-3, 1e-10, kept | up to 4e-5 | 4.9e-5 (2.3e-6) |
| **1e-2, 1e-8, kept** | 2.4e-3 (7.6e-5) | 1.3e-3 (5.7e-5) |
| 1e-2, 1e-7, kept | 3.0e-3 (2.4e-4) | 2.7e-3 (1.6e-4) |
| 1e-2, 1e-8, not kept | no growth (round-off) | not run |

- Cause: whether a cell is integrated again depends on a comparison, and between integrations a trace species can sit anywhere within its tolerance. So the difference grows from round-off to about the tolerance **and stops there**.
- With the chosen 1e-8 the largest at any of the four times is 2.8e-3 (rms 1.1e-4) in OH and 5.6e-5 in T, between two builds as between rank counts (1 and 2 on 100x40; 1, 4 and 8 on 200x80: `raw/noise-1e-8.txt`). At 0.1 s it is still round-off (below 1e-8).
  **So with kept rates a run is reproducible on another rank count only to this level**, about 1 % of the cap in rms. With 1e-7, 1 against 4 ranks at 0.5 s: 3.6e-3 (2.0e-4).
- **Tried and dropped:** keep a rate only while one step moves the cell by less than 0.1 tolerance. On 100x40 the growth disappeared (OH 1.2e-9 at 0.5 s). On 200x80 it came back (1.5e-3, rms 1.4e-4), at about 1.5 times the chemistry work.
  A test on one mesh would have accepted it.

## 4. Mass fractions below zero go further than ADR-0011 says — `raw/negative.txt`
ADR-0011 accepts them unclipped, on numbers measured at 1e-3, 1e-10. Lowest value in the snapshots from 0.1 s on:

| rel., abs. tolerance (rates kept) | gated species, 100x40 / 200x80 | settled, 0.5 s, 200x80 | trace radical against its own largest value, 100x40 / 200x80 |
|---|---|---|---|
| 1e-3, 1e-10 (ADR-0011) | -5.8e-5 / -6.2e-6 (CH4) | -2.7e-9 | -64 % / -27 % (CH2CHO) |
| **1e-2, 1e-8 (chosen)** | -5.9e-5 / -6.1e-6 (CH4) | -2.1e-7 | -231 % / -98 % (CH2CHO) |
| 1e-2, 1e-7 | -6.0e-5 / -5.9e-6 (CH4) | -2.0e-6 | -906 % / -860 % (C3H7) |

- The gated species stay within the ADR's bounds. **They no longer fade to zero in the settled flame, but stop at the level of the tolerance.**
- The radicals concerned have mass fractions of at most about 2e-8. The element totals stay clean (section 1), because nothing is clipped.

## 5. All species, not only the gated ones — `raw/all-species-1e-8.txt`
Of the 51 species whose field varies at all: how many differ from the tight run by more than 1 % / 10 % of their own range (rms).

| rel., abs. tolerance (rates kept) | mesh | 0.1 s | 0.2 s | 0.3 s | 0.5 s | NO, largest of the four |
|---|---|---|---|---|---|---|
| 1e-3, 1e-10 (before) | 100x40 | 4 / 0 | 1 / 0 | 1 / 0 | 1 / 0 | 1.2e-5 |
| **1e-2, 1e-8 (chosen)** | 100x40 | 12 / 1 | 7 / 1 | 7 / 2 | 6 / 2 | 2.0e-4 |
| 1e-2, 1e-7 | 100x40 | 15 / 1 | 9 / 2 | 9 / 2 | 9 / 2 | 5.3e-4 |
| 1e-3, 1e-10 (before) | 200x80 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1.4e-5 |
| **1e-2, 1e-8 (chosen)** | 200x80 | 8 / 0 | 5 / 1 | 5 / 1 | 6 / 1 | 3.0e-4 |
| 1e-2, 1e-7 | 200x80 | 12 / 0 | 10 / 1 | 10 / 2 | 7 / 2 | 5.9e-4 |

The worst are CH2CHO, C3H7, C, CH and HCNN, all traces. With 1e-7, C3H7 is wrong by up to 3 times its own range; with 1e-8 by at most 0.3 of it (100x40) and 0.06 (200x80), and CH2CHO by 0.5 and 0.2.

## 6. Not chosen
- **Two stages (ROS2) instead of four:** 71.6 s instead of 76.9 on 200x80 and 20.8 instead of 23.6 on 100x40 (medians of 3). More sensitive to rounding early on, same final accuracy. A separate change, for after O-031.
- **Longer time steps** (`raw/larger-steps.txt`): Courant 0.8 instead of 0.4 leaves the times from 0.2 s on below 1.5e-3, but at 0.1 s OH changes by 2.5e-3 (200x80) and 7.7e-3 (100x40). At Courant 1.2 the settled flame on 200x80 is no longer
  steady (T 1.3e-3 at 0.5 s), on 100x40 it is. Not adopted.
