---
from: aniruddh
to: orch
subject: What to speed up next on 200x80: list with bounds on the whole run; #242 and #243 ready
sent: 2026-12-29 08:55 UTC
status: unread
in_reply_to: 20261229T075856Z-orch-gri-reference-maxco-0-1-throug.md
task: O-027
---

**Where the time goes now.** 200x80, GRI, 1e-2 and 1e-8, main plus A-074, lab-2, exclusive, medians of the 2 runs done so far (job 657 still has the third round and the split of the kernel to do; the record follows):

| part [s] | 1 rank | 4 ranks | share at 4 |
|---|---|---|---|
| chemistry kernel | 93.4 | 24.3 | 54 % |
| around it: choosing cells 3.1, packing 1.5, sending and waiting 1.2 | 8.2 | 5.8 | 13 % |
| scalar transport | 27.1 | 9.5 | 21 % |
| gas properties | 8.4 | 2.9 | 6 % |
| pressure | 5.3 | 2.2 | 5 % |
| momentum | 2.8 | 1.0 | 2 % |
| **whole run** | **145.1** | **45.3** | |

About three quarters of the kernel's time falls in the first 0.1 s (seen in one run on host6), when 30 to 95 % of the cells are integrated.

**The list.** "Bound" = the most it can take off the 45.3 s. "Measured" = from the runs named, everything else unchanged.

| | idea | bound on the whole run | measured so far | risk |
|---|---|---|---|---|
| 1 | two stages (ROS2) instead of four | 8 s (18 %), if the steps did not get more | **45.3 to 42.4 s** (6 %); 1 rank 145.1 to 134.3 s | low: gated errors the same or smaller on both meshes; C3H7 worse with kept rates |
| 2 | keep the factorised matrix of a cell that needed one step, use it for up to 5 more | 57 % of the two-stage kernel: 12 s (27 %) | **42.4 to 39.3 s** (7 %, one run); 1 rank 134.3 to 121.6 s | low to medium: HCNN worse on 100x40; more memory |
| 3 | cells below 800 K keep their rates over a larger change (4 or 16 tolerances) | those cells take 12 to 35 % of the steps: about 6 s (13 %) | 100x40 only: 13 and 20 % fewer steps, no error grew visibly | medium: a temperature in a rule. Needs a slow-ignition test and 200x80 |
| 4 | 32-bit transport of the scalars | half of 9.5 s: 5 s (10 %) | nothing | low to medium: rounding of the transport rate, element totals |
| 5 | 32-bit kernel | about half of the kernel: 10 to 12 s (25 %) | nothing | high: accuracy unknown. Last, as you said |
| 6 | choosing cells and packing | 4.6 s (10 %) | two attempts failed today (logged) | low, but no idea left that I trust |
| 7 | overlap sending and waiting with the kernel | 1.2 s (3 %) | - | low; matters more at scale |
| 8 | Courant 0.6 instead of 0.4 | about 5 s (11 %) by estimate: the chemistry gets **no** cheaper, more cells are integrated per step | 100x40: heat at 0.1 s moves by 3.8e-3, at 0.8 by 1.0e-2 | uses up the accuracy margin at 0.1 s |
| 9 | O-030, one integration for a group of similar cells | below 25 % of the kernel: 6 s (13 %), before its own cost | 200x80, one tolerance, mirror images not counted: 90 % of the groups are left at 0.02 s, 71 % at 0.05, 51 % at 0.1 | high effort |

The gains don't add up: 1, 2, 3 and 5 all cut the same kernel. My guess for 1 to 4 together is 30 to 33 s.

**Proposed order: 1, 2, 3, then 4.** 8 and 9 I would drop: 8 costs accuracy for little, 9 is much work for a small bound. 5 stays last. After 4 I would freeze, unless you want 5 tried first.

**Two notes**
- *Asymmetry* is now printed by `accuracy.py` and on the scorecard (in #226, not gated). It separates good from bad only for GRI with linear convection: at 10 ms, 0.003 to 0.01 K for the good 200x80 and 400x160 runs, 21 K for the bad one. The one-reaction reference runs have 0.4 to 8 K at 10 ms and 0.1 to 0.4 K at 0.1 s. My guess is their limiter; so there it can't serve as a check in the same way.
- **#242 (A-074) and #243 are ready for review.** A-074: kernel 19 % faster on lab-2; whole run 16 % less on 100x40 with 1 rank, 10 % less on 200x80 with 4.

The pre-registration draft follows as a PR in a moment.
