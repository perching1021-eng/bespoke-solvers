# O-034: why the start on 400x160 depends on the first time step

**Answer: neither chaos nor only the step size. The outlet condition acts as a switch.** Gas that flows in through an outlet is held at 293 K. When a part of the outlet turns from outflow to inflow, the cold spreads along it until about 90 % of the outlet draws gas in. When, and how often, this happens changes with the time steps, and it does not settle when all steps are made smaller. Its trace fades, and at 0.09 s the results do converge in the step again.

- **Code:** 08a2fbcc plus test switches from the environment (branch `apratim/O-034-flow-or-step`, `raw/switches.diff`). Without switches, prescribed steps give the same bits as the run they were taken from (200x80, to 20 ms).
- **Case:** one reaction, 0.1 m/s. A laptop, 8 ranks. Accuracy only; wall times in the raw files mean nothing (the laptop slept in between).
- **Measure:** rms of the difference in T over the range of T, unless stated otherwise.
- **Two lists of steps:** "old" = as the frozen solver chooses them, first step 1e-6 s. "New" = the first step of A-081 (1/8 of the explicit limit).

![Inflow at the outlets of 400x160](inflow-400x160.png)

## 1. The flow is not sensitive to noise
Equal steps, start temperature disturbed by 1e-6 (relative, random in all cells; two seeds):

| time | 200x80 | 400x160 |
|---|---|---|
| 0.1 ms | 9e-8, 9e-8 | 4e-8, 4e-8 |
| 1 ms | 3e-8, 2e-8 | 2e-8, 2e-8 |
| 5 ms | 8e-9, 9e-9 | 1e-8, 1e-8 |
| 14 ms | 4e-9, 6e-9 | 1e-8, **2e-5** |
| 0.1 s | 2e-9, 4e-9 | 7e-9, 2e-7 |
| 0.15 s | 5e-10, 1e-9 | 2e-9, 5e-8 |

No exponential growth. A disturbance of 1e-4 is 100 times as large throughout on 200x80. The one jump on 400x160 (between 12.5 and 14.4 ms, at the outlet) also appears with 1e-4 and then has the same size. Steps split in eight on 200x80, to 30 ms, with 1e-6 and 1e-4 and two seeds each: no jump.

## 2. All steps split into 2, 4 and 8 equal parts
Distance to the run with 8 parts:

| time | 200x80 old: whole, 2, 4 | 400x160 old: whole, 2, 4 | 400x160 new: whole, 2, 4 |
|---|---|---|---|
| 1 ms | 2.5e-3, 6.1e-4, 2.2e-4 | 1.2e-2, 2.1e-3, 8.4e-4 | 2.7e-3, 6.3e-4, 2.3e-4 |
| 5 ms | 8.9e-3, 3.0e-3, 1.1e-3 | 2.4e-2, 9.5e-3, 2.6e-3 | 1.0e-2, 2.2e-3, 9.8e-3 |
| 14 ms | 6.4e-2, 1.6e-2, 1.6e-2 | 3.5e-2, 1.8e-2, 4.3e-2 | 3.0e-2, 3.1e-2, 1.8e-2 |
| 0.05 s | 8.0e-3, 1.8e-3, 8.3e-4 | 2.1e-2, 4.3e-3, 3.1e-3 | 7.5e-3, 1.1e-3, 9.2e-4 |
| 0.088 s | **5.1e-3**, 1.3e-3, 5.8e-4 | **1.5e-2**, 3.2e-3, 2.0e-3 | **5.7e-3**, 7.9e-4, 3.3e-4 |

- Until the first switch the start converges. Between about 5 and 20 ms it does not. By 0.09 s it does again.
- Both lists lead to nearly the same limit: split in 8, old and new differ by 1.5e-3 at 0.088 s on 400x160, against 1.1e-2 with whole steps (fields interpolated in time).
- So on 400x160 the new first step is about 2.6 times nearer to this mesh's own limit than the old one. On 200x80 they are alike (4.7e-3 and 5.1e-3).

## 3. When the outlets switch
Share of the outlet with inflow, steps as the frozen solver chooses them:
- **200x80:** 0.94 at 3.5 ms, 0.36 at 4 ms, 0.14 at 5 ms, 0.10 at 6 ms, none after 9.1 ms. No return. With split steps some runs have a return to 0.87 at about 12 ms and some do not.
- **400x160:** falls to about 0.2 by 5 ms, returns to 0.90 at 5.9 ms and to 0.85 at 11.0 ms, none after 13.6 ms. All eight runs with split or whole steps have between one and three fast returns, at different times.
- **100x40:** 0.46 at 4 ms, 0.13 at 5 ms, none after 6.8 ms. No return.
- **800x320:** four returns, at 3.7, 5.9, 8.3 and 11.8 ms, each to about 0.9 or more; none after 14.4 ms.
- OpenFOAM: the record `o022-reference-one-reaction` has such returns on 800x320 (maxCo 0.05: 0.33, 0.28, 0.94, 0.25, 0.91, 0.44 at 3 to 8 ms) and 0.19 at 5 ms on 400x160 (maxCo 0.1). So the switching is not ours alone. On 400x160 one of three OpenFOAM runs returns, at about 9.5 to 11.5 ms (record `2026-12-31-aniruddh-o022-first-time-step-2`).

## 4. Which part makes it
| test, T against the smallest step (200x80: 8 parts, 400x160: 4 parts) | 200x80 at 14 ms: whole, 2, 4 | 400x160 at 14 ms: whole, 2 |
|---|---|---|
| as in the tutorial | 6.4e-2, 1.6e-2, 1.6e-2 | 2.2e-2, 4.0e-2 |
| no chemistry | 6.5e-2, 1.5e-2, 1.5e-2 | 2.8e-2, 4.9e-2 |
| incoming gas has the state of its cell, not 293 K | **4.0e-4, 4.8e-5, 1.7e-5** | **9.1e-4, 7.6e-5** |

- Read the table down, not across: the two meshes are measured against different smallest steps (8 and 4 parts).
- Without the 293 K the share of inflow falls smoothly, no run returns, and the start converges at all times.
- Old and new first step then differ by at most 7.5e-4 on 400x160, instead of about 2e-2. The first step's error is small; the switch enlarges it.
- With the switch off, the meshes converge at 0.1 s too. Change of T from 100x40 to 200x80, to 400x160, to 800x320 (averaged onto 100x40, `raw/ownconv.out`): new first step 1.0e-3, 5.1e-4, 2.1e-4; old 1.2e-3, 7.6e-4, 1.6e-3. The old rule's error on 800x320 shows here.
  With the switch on, neither rule converges with the mesh (record `2026-12-30-apratim-a081-first-step`, section 5).
- Chemistry plays no part.
- This is a test. It changes the problem and is **not** proposed for any scored run.

## 5. How a difference fades
400x160, old against new first step, T: 1.8e-2 (0.02 s), 1.5e-2 (0.05 s), 8.7e-3 (0.1 s), **1.1e-3 (0.2 s)**. CO2: 2.7e-2, 2.3e-2, 9.9e-3, 1.2e-3. From 0.1 to 0.2 s by a factor of 8, as on 100x40 and 200x80 (record `a081-first-step`).

Averaged onto 100x40, the reference's measure, the numbers at 0.1 and 0.2 s are the same (`raw/give.out`); the fields are in `raw/ours-400x160-on-100x40-*.txt`.

**OpenFOAM moves less.** From a first step of 1e-6 to 1e-7 s its T on 400x160 changes by 3.1e-3 at 0.1 s (record `o022-first-time-step`); ours changes by 8.7e-3 from 1e-6 to 2.3e-7 s. So the limit of small steps of our solver on this mesh need not be nearer to OpenFOAM's than the frozen result is.

**Added 31 Dec: the new first step is farther from OpenFOAM.** `aniruddh` compared the fields above with OpenFOAM on 400x160 for first steps of 1e-6, 1e-7 and 1e-8 s: at 0.1 and 0.2 s the new rule is farther away than the old one each time. OpenFOAM's outlets also turn back to inflow there, in one of three runs (1e-8 s, about 9.5 to 11.5 ms). Numbers: record `2026-12-31-aniruddh-o022-first-time-step-2`.

## 6. What it means for the gate at 0.1 s (bar 1e-2)
- **400x160:** the frozen solver's own step error in T is about 1.5e-2 at 0.088 s, above the bar. A comparison at 0.1 s there says little about the scheme.
- **200x80:** about 5e-3, half the bar.
- **0.2 s and later:** about a tenth of these, going by the rate in section 5. This was not measured with split steps.
- One reaction only. GRI was not run here.

## Not done
The effect of the snapshot list with GRI (measured elsewhere: record `gri-snapshot-list-200x80`); density ratio 1; why the outlet turns at a given moment.
