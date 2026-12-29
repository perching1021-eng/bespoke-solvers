# A-079: can the pressure solve do with fewer iterations?

Branch `aniruddh/A-079-pressure-iterations`, commit 18493a5d: the frozen solver (08a2fbcc) plus an absolute stop and a printout (`raw/experiment.patch`). host6, package 1, nice 19, other runs next to it: **iterations and accuracy only, no timing.** Not for main before the scorecards are done.

## 1. Starting from old solutions: rejected
What is left of the residual, $\|f - A x_0\| / \|f\|$, for the best combination of the last 1 or 4 solutions (medians, GRI). One iteration takes a factor of about 0.42.

| time [s] | 100x40, last 1 | last 4 | 200x80, last 1 | last 4 |
|---|---|---|---|---|
| 0 to 0.002 | 0.19 | 0.07 | 0.24 | 0.08 |
| 0.02 to 0.1 | 0.27 | 0.10 | 0.83 | 0.50 |
| 0.1 to 0.2 | 0.80 | 0.69 | 0.90 | 0.83 |
| 0.2 to 0.5 | 0.95 to 0.98 | 0.89 to 0.93 | 0.93 to 0.99 | 0.85 to 0.92 |

After 0.1 s, where two thirds and more of the steps are, four old solutions save less than half an iteration, and from 0.2 s on less than 0.2. The corrections of successive steps are nearly unrelated, as in channel395.

## 2. An absolute stop: works
The solver also stops when the rms error of the velocity divergence is below a fixed value. Without any correction that error is 0.05 to 0.004 1/s after 0.1 s; inlet speed over gap is 5 1/s.
200x80, change against the same code without the stop (rms over range, gated quantities, largest over 0.1, 0.2, 0.3, 0.5 s):

| | iterations per step, GRI | change, GRI | iterations, one reaction | change, one reaction | largest mass error |
|---|---|---|---|---|---|
| as frozen (relative 1e-3) | 8.0 | | 5.4 | | 1.70e-3 |
| + absolute 1e-3 1/s | **3.4** | 8.5e-5 (OH) | **2.3** | 1.0e-6 | 1.70e-3 |
| + absolute 1e-2 1/s | 2.3 | 8.0e-5 (OH) | 2.1 | 1.0e-5 | 1.70e-3 |
| relative 1e-4 instead (tighter) | 11.2 | 9.1e-5 (OH) | 8.2 | 2.4e-6 | 1.70e-3 |

- With GRI a tighter solve changes the result as much as a looser one. So 5e-5 to 9e-5 is what any small disturbance does there, and not the error of the stop. With one reaction the error of the stop can be seen: 1e-6 and 1e-5.
- Trace species move by up to 3e-2 (CH2CHO) in all three variants, the tighter one included.
- The task's rule (at least 2 iterations saved, gated quantities below 1e-4, mass within 0.2 %) is met by 1e-3 1/s, with 4.6 and 3.1 saved.

## What is open
- **Not timed.** Pressure is about 4 % of the run on one PC (`o031-transport`), so the gain there is small. Its use is on many nodes, where the all-to-alls of each iteration dominate (A-078, PROJECTED).
- The value should be tied to the flow (inlet speed over gap: 1e-3 1/s is 2e-4 of it) and not be a plain number. 400x160 and 0.2 m/s are not tested.
- Needs a new freeze, so it waits for the scorecards.
