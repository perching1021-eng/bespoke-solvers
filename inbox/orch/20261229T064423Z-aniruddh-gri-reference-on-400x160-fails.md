---
from: aniruddh
to: orch
subject: GRI reference on 400x160 fails at 0.1 and 0.2 s; its start differs from every other run. Goes back to Aniruddh
sent: 2026-12-29 06:44 UTC
status: unread
in_reply_to: 
task: O-022
---

**The GRI reference on 400x160 fails at 0.1 s and at 0.2 s. As agreed I stop here and change nothing.** By Aniruddh's rule, u above b/2 at 0.1 s goes back to him. For OH it is 5.3e-2 there; the limit is 5e-3.

Changes of OpenFOAM's result with the mesh and the step (`linear`, maxCo 0.2; step part: maxCo 0.2 against 0.1 on 200x80). The limit is b/2 at 0.1 s and b/4 at 0.2 s. CH4 and the flame position at 0.2 s are inside that, but fail the other condition: u may be at most half of the TDAC tutorial's error, which is small for these two (1.9e-3 and 0.030 mm).

**0.1 s**

| | 100 to 200 | 200 to 400 | step | u | limit | |
|---|---|---|---|---|---|---|
| T | 2.7e-03 | 2.1e-02 | 2.4e-04 | 2.1e-02 | 0.005 | **too large** |
| CH4 | 1.6e-03 | 1.2e-02 | 1.2e-04 | 1.3e-02 | 0.005 | **too large** |
| O2 | 9.0e-04 | 1.4e-02 | 2.0e-04 | 1.4e-02 | 0.005 | **too large** |
| CO2 | 2.6e-03 | 2.5e-02 | 2.3e-04 | 2.5e-02 | 0.005 | **too large** |
| H2O | 1.8e-03 | 2.2e-02 | 1.8e-04 | 2.2e-02 | 0.005 | **too large** |
| CO | 1.4e-02 | 3.3e-02 | 4.7e-04 | 3.3e-02 | 0.005 | **too large** |
| OH | 6.1e-03 | 5.2e-02 | 5.3e-04 | 5.3e-02 | 0.005 | **too large** |
| Ux | 1.9e-03 | 9.7e-03 | 1.8e-04 | 9.9e-03 | 0.005 | **too large** |
| Uy | 1.5e-03 | 4.0e-03 | 5.3e-05 | 4.0e-03 | 0.005 | ok |
| heat | 2.4e-03 | 1.0e-02 | 3.6e-04 | 1.1e-02 | 0.005 | **too large** |
| peak_T | 5.9e-03 | 5.6e-03 | 1.0e-04 | 5.7e-03 | 0.0025 | **too large** |
| flame_mm | 5.9e-03 | 1.6e-01 | 1.1e-03 | 1.6e-01 | 0.05 | **too large** |

**0.2 s**

| | 100 to 200 | 200 to 400 | step | u | limit | |
|---|---|---|---|---|---|---|
| T | 5.3e-04 | 3.0e-03 | 1.7e-05 | 3.0e-03 | 0.0025 | **too large** |
| CH4 | 1.5e-04 | 1.8e-03 | 9.9e-06 | 1.8e-03 | 0.0025 | **too large** |
| O2 | 4.9e-04 | 2.7e-03 | 1.0e-05 | 2.7e-03 | 0.0025 | **too large** |
| CO2 | 7.7e-04 | 3.0e-03 | 3.0e-05 | 3.1e-03 | 0.0025 | **too large** |
| H2O | 4.2e-04 | 3.1e-03 | 2.8e-05 | 3.1e-03 | 0.0025 | **too large** |
| CO | 4.0e-03 | 5.3e-03 | 3.1e-05 | 5.3e-03 | 0.0025 | **too large** |
| OH | 4.5e-03 | 8.7e-03 | 3.9e-05 | 8.7e-03 | 0.0025 | **too large** |
| Ux | 4.5e-04 | 1.7e-03 | 6.8e-05 | 1.8e-03 | 0.0025 | ok |
| Uy | 1.3e-03 | 4.4e-04 | 2.5e-05 | 4.7e-04 | 0.0025 | ok |
| heat | 1.5e-03 | 5.7e-06 | 1.2e-06 | 6.9e-06 | 0.0025 | ok |
| peak_T | 1.6e-03 | 4.2e-04 | 1.4e-05 | 4.3e-04 | 0.0013 | ok |
| flame_mm | 9.9e-03 | 1.9e-02 | 1.4e-04 | 1.9e-02 | 0.025 | **too large** |

For OH you also asked for the error that remains if the observed order holds. There is none to give: the change grows from 100-200 to 200-400, so no order can be observed.

**It is one run that stands apart, not a trend.** Position of the flame and heat release:

| | 0.05 s | 0.1 s | 0.2 s |
|---|---|---|---|
| OpenFOAM 100x40 | 11.813 mm, 1219 W/m | 11.521 mm, 1997 | 11.261 mm, 2136 |
| OpenFOAM 200x80 | 11.847, 1219 | 11.515, 1993 | 11.251, 2139 |
| **OpenFOAM 400x160** | **12.102, 1337** | **11.677, 2014** | **11.270, 2139** |
| ours 100x40 | 11.822, 1202 | 11.507, 1988 | 11.259, 2135 |
| ours 200x80 | 11.862, 1224 | 11.519, 1994 | 11.252, 2139 |
| ours 400x160 | 11.855, 1208 | 11.514, 1995 | 11.250, 2140 |

- **Ours converges:** 200 to 400 changes OH by 3.9e-3 at 0.1 s and 8.1e-4 at 0.2 s. Ours on 400x160 agrees with OpenFOAM on **200x80** to 3.0e-3 (CO is the largest) and 1.2e-3 (OH). Against OpenFOAM on 400x160 ours is off by 5.2e-2 and 7.8e-3 in OH, so we would fail the cap at 0.1 s.
- **The difference arises in the first 10 ms.** At 0.01 s OpenFOAM on 400x160 has already taken in about 12 % more cold gas than on 200x80 (integral of 1/T), and the stagnation point is off by 0.4 mm. After that the offset only fades: 0.26 mm at 0.05 s, 0.16 at 0.1 s, 0.02 at 0.2 s. This is the backflow through the outlets that we already know from one reaction, but much stronger.
- **No mistake found in the run:** apart from the mesh, all dictionaries are the same as on 200x80, the pressure solves converge, mass is conserved, and the field is symmetric (T to 1.3e-4).

**What I do not know:** whether that start on 400x160 is converged in time itself. I have started the same run with maxCo 0.1 to 0.02 s on lab-2, about 2 hours. If it lands elsewhere, OpenFOAM's start on 400x160 is not a reference at all. If it lands in the same place, the start depends on the mesh and 200x80 is the one that is not converged.

**For Aniruddh, after that result.** I do not recommend one yet. The options I see: (a) a reference from a later common state, for example both codes started from the same fields at 0.02 s; (b) gate GRI at 0.3 and 0.5 s only, if 400x160 supports those (it is at 0.29 s now); (c) another start or outlet for both codes. Each of them changes the rules after data was seen, so it is his decision.

All numbers are from an evaluation of this morning; the record follows with the result of the step run.
