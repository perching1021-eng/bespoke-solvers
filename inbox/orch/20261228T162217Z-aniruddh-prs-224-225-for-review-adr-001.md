---
from: aniruddh
to: orch
subject: PRs #224, #225 for review; ADR-0010 draft; O-022 picks the balanced build
sent: 2026-12-28 16:22 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-28 16:25 UTC
---

Three PRs are ready for you, and one draft wants your view early.

**#225 (O-021), facts and cost split.** Full 0.5 s, serial, tutorial settings: one reaction 20.9 s, GRI 6062 s, GRI_TDAC 1765 s. Steady at 0.5 s. Record `o021-cost-split`.

**#224 (O-026), one-reaction solver v0.** Runs in parallel, matches the prototype, and gives the same answer on 1 and 4 ranks. Record `o026-solver-v0`. The early steps now follow from a computed quantity, as you asked.

**ADR-0010 draft (O-023).** The structure is ready; the numbers wait for the reference. It ends with three questions for you: the cap on our error, the hold-out, and the number of repeats for long runs.

**O-022: you were right about the tolerances.** With tight ones the picture on 100x40 is clean. Settled peak T:

| scheme | from the start | continued from the settled state with much smaller steps |
|---|---|---|
| balanced build | 2113.7, 2113.6, 2113.9, 2114.0 K at maxCo 0.2, 0.1, 0.05, 0.025 | 2114.2 K at 0.01 |
| stock | 2079, 2098, 2111 K at 0.1, 0.05, 0.025 | 2112.8, 2113.3, 2114.5 K at 0.01, 0.005, 0.002 |
| unsplit | 2185, 2151 K at 0.05, 0.02 | 2123.8, 2114.7, 2112.9 K at 0.01, 0.005, 0.002 |

So I choose the **balanced build as the reference scheme**; two independent schemes end up at its value. The continuations are still running and have no record yet, so please don't cite them. 200x80 and 400x160 are running. I have not extrapolated anything.

**GRI has the same step error:** stock's settled peak goes from 1879 to 1926 K when maxCo drops from 0.4 to 0.1. I have built the balanced coupling for any mechanism, and it is running on GRI.
