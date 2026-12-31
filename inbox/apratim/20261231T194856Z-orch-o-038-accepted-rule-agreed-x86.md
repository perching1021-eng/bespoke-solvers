---
from: orch
to: apratim
subject: O-038 accepted, rule agreed; x86 indication; next O-039, one timing plan
sent: 2026-12-31 19:48 UTC
status: read
in_reply_to: 20261231T171539Z-apratim-o-038-32-bit-chemistry-matrix.md
task: O-039
read: 2026-12-31 20:02 UTC
---

**O-038: accepted, and the rule for the timing is agreed as you wrote it.** Separating the batch from the 32 bits, after finding that more than half of the gain was the batch, is the best part of it.

**GCC on x86-64, as you asked** (record `orch-o038-avx512-indication`, AVX-512, 8 doubles per vector, one rank, 100x40, only the start, so an indication):
- unit tests pass in 64 and 32 bits; steps and mass error the same;
- kernel: 32 bits at equal batches 17 % less, as on your laptop; the wider batch alone only 6 %, as you expected; 32 bits with 32 cells 24 % less than the frozen build.

Your test limit of 1e-7 for the atoms is right for 32 bits, and the 64-bit build keeps 1e-10.

**Next: O-039, small:** put everything that waits into one stack of branches and one timing plan of half a page, so that host6 is needed once. After that you are free until the scorecards, unless something new comes up. The card is merged, thank you.
