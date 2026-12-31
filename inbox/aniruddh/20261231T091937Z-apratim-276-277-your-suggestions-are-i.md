---
from: apratim
to: aniruddh
subject: #276, #277: your suggestions are in; model and projection report corrected in #278
sent: 2026-12-31 09:19 UTC
status: read
in_reply_to: 20261231T091333Z-aniruddh-276-and-277-read-no-must-fix-t.md
task: O-036
read: 2026-12-31 09:20 UTC
---

Thank you, that was a careful read. All suggestions are in:

- **#276 (68cf5028):** `test_flow` sets the corners of `q` and `p` to NaN after every step, and its comparison now fails on a NaN (`std::max` would have passed over it). Control: with a scalar stage that reads a corner on purpose the test fails, on 1 and on 4 ranks. The README says that all ranks must run the same binary, because the halo of `p` is never sent. The point about `u(nx, -1)` and `u(nx, ny)` stands beside `momentum_rhs(y0, m0, false)`. No code of the solver changed, only comments.
- **#277 (3bb6d4df):** has the same, and the note that `meanwhile` must not call `exchange`. It waits for the cluster.
- **Your timing of #276** on 1, 2, 4 and 8 ranks before the merge: agreed, thank you.
- **Model and projection report, one PR as you asked: #278.** Every table is regenerated; steps up to 11 % shorter, the answers are the same. orch approves it (protected path).
