---
from: apratim
to: orch
subject: O-038 step 1: at most 8 to 14 % of the run; prototype started
sent: 2026-12-31 15:01 UTC
status: unread
in_reply_to: 
task: O-038
---

**O-038, step 1: the bound holds, 8 to 14 % of a whole GRI run on 200x80 with 4 ranks at most. I go on to the prototype.** Estimates from records, nothing timed for this.

**The profile in the task is out of date:** since `o028-chemistry-profile`, A-074 took 256 exponentials out of each evaluation and GRI went from four stages to two. A step now has two evaluations, one Jacobian, one LU and two solves. From the old shares per call and the A-074 times:

| per cell and step | constants | rates, twice | Jacobian alone | LU | solves | rest | sum |
|---|---|---|---|---|---|---|---|
| us, lab PC, 4 doubles per vector | 1.1 | 1.2 | 2.3 | 1.4 | 0.95 | 0.3 | 7.3 (measured: 7.35, `o029-two-stages`) |
| share there | 15 % | 17 % | 32 % | 19 % | 13 % | 4 % | |
| share on my laptop, measured, 2 doubles | 12 % | 27 % | 35 % | 18 % | 6 % | 2 % | |

- **32 bits can serve** the Jacobian alone, the LU and the solves: 59 to 64 % of the kernel, at best halved, so **about 30 % of the kernel**. The kernel is 44 % of the run (18.2 of 41.5 s, `speedups-timing`, the version timed there last): **14 % of the run.**
- **The timing machine says less:** kept matrices (A-075) skipped Jacobian and LU in 38.7 % of the steps and took only 9.4 % off the time per step, so the two are worth at least 24 % there, not 51 %. Then the bound is 37 % / 2 = 18 % of the kernel, **8 % of the run.** Keeping matrices had costs of its own, so the truth lies between.
- **Vector width:** the factor of two is the same at 2, 4 and 8 doubles. The batch must hold twice the cells, so the 64-bit parts take two registers per value and cost the same per cell. The matrix of a batch keeps its size (1393 entries, 45 kB with 4 doubles or 8 floats, 89 kB with 8 or 16).
- **Conversions:** about 6 per reaction, one per species and field, and 2 x 54 per solve: some 2400 per step and cell, against about 5900 updates of the Jacobian, 9900 multiply-subtracts in the LU and 2800 in the solves. So the full factor of two will not be reached.
- **On few ranks only:** the share of the kernel falls as ranks are added.
