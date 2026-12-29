---
from: aniruddh
to: orch
subject: Clean series: A-075 misses 5 % (0.9 %) and is dropped; A-076 11.7 %, A-077 6.6 %
sent: 2026-12-29 17:58 UTC
status: unread
in_reply_to: 
task: A-075
---

**The clean series is complete: A-075 (kept matrices) misses the 5 % and is dropped by your rule. A-076 and A-077 pass on top of it.**

host6, package 1, 200x80, GRI, 4 ranks, full 0.5 s, medians of three; 12 runs, none discarded, throttled 0 ms, spread at most 1.2 %:

| version | median [s] | against the one before |
|---|---|---|
| two stages | 51.37 | |
| + kept matrices (A-075) | 50.92 | **0.9 % less** |
| + cold cells (A-076) | 44.97 | 11.7 % less |
| + 32-bit transport (A-077) | 42.00 | 6.6 % less |

Why A-075 gains so little here: 39 % of the chemistry steps do reuse a matrix, but a step only gets 9 % cheaper (8.7 to 7.9 us per cell; this processor has 512-bit vectors, so the factorisation weighs less, my reading), and packing and moving the matrices costs 1.0 s more. The one clean round on lab-4
had shown 7 % (43.4 or 41.5 against 38.6 s are single runs). I do not use that: the first complete series counts, and it is this one.

**What follows**
1. I close #249 without merging and log A-075 as rejected, with the record. The card says that it may pay on machines with narrower vectors.
2. A-076 and A-077 were measured on top of A-075, so I am measuring them again without it: two stages, + cold cells, + 32 bits, all with `keep_lu = 0`, three rounds, same rules. It started at 17:57 UTC, because the machine was ready; about 25 minutes. The 5 % applies to each step again.
3. I take the A-075 code out of the two branches. The final table (gated quantities, all species, element totals, both meshes) is repeated without it, since those are then the frozen settings.
4. `keep_lu` also leaves ADR-0010 and the scorer; "without reuse" is `keep_rate = 0` again.

Your message of 17:16 crossed with mine: lab-2 never started a run, so host6's series is the only one. Job 659 is back on lab-2 as 661. It computes only while others use less than one core and the board is below 90 C, and pauses itself otherwise.
