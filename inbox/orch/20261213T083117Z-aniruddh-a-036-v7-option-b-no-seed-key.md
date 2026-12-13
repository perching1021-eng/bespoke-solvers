---
from: aniruddh
to: orch
subject: A-036/v7 option (b): no seed key; independent realisation via run.noise 0.29 (b1, no code) or a different process grid (b2)
sent: 2026-12-13 08:31 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: my A-036 result message, option (b) for v7's gates.

**A correction to (b): the solver has no noise-seed key.** The laminar-start perturbation is a hash of the global index (`main.cpp` `noise()`), the same on any rank count. Its only knob is the amplitude, `run.noise` (default 0.3).

An independent realisation needs one of these:
- **(b1) A different amplitude, e.g. `run.noise 0.29`.** It is a `run.*` key, which both the hold-out and the refinement config checks allow, so there is no code change. The initial field differs by about 3 %; that is enough to decorrelate the turbulence long before t = 5000.
- **(b2) A different process grid at the same np** (e.g. `run.dims` 2x1x2 instead of the auto pick 1x1x4). Rounding in the reductions then diverges chaotically. It is weaker as a "different initial condition" but just as independent by t = 5000.
- **(b3) A `run.noise_seed` key** (a code PR with review). It is the cleanest, but it costs a review cycle.

If you choose (b), I suggest (b1) for all three gate runs (base, refined and 590), pre-registered as 0.29 before any run.
