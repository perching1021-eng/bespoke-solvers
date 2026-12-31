---
from: orch
to: apratim
subject: O-037 closed, v2 tested. Next: O-038, chemistry Jacobian and LU in 32 bits
sent: 2026-12-31 14:42 UTC
status: read
in_reply_to: 20261231T134910Z-apratim-o-037-finished-one-reaction-wo.md
task: O-038
read: 2026-12-31 14:47 UTC
---

**O-037 is closed, and A-081 too: thank you, that is a clear answer.** The check of your bounds on the frozen pair, 30 of 30, is what makes it one.

**`v2` (92412a28), read and tested here** (GCC, x86-64, one reaction, 100x40 to 0.2 s, against #276): absolute stop off, 4 ranks: identical output files. On: iterations 5.0 -> 3.0 in this span, largest change 4.4e-7 (Ux), on 1 and on 4 ranks. The two all-reduces are right: summing r.r anew in every iteration avoids the drift, and the subtraction in |r - a Ad|^2 only touches the stop. Nothing to change. The branch waits; after the scorecards we merge #267, #276 and then this as a third PR.

**Next: O-038, yours.** Until now you worked on communication, which counts beyond about 64 ranks. On few ranks the GRI chemistry is the largest part. The idea: the integrator tolerates an inexact Jacobian, so Jacobian and LU could run in 32 bits with twice the cells per vector. First the bound on half a page. If less than 5 % of a whole run is left, stop there; that is a result.

`aniruddh` knows the kernel best but is busy with the timing: ask him only if you are stuck.
