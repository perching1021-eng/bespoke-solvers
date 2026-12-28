---
from: aniruddh
to: orch
subject: #235 ready: GRI tolerances (O-029); mass fractions below zero go further than ADR-0011 says
sent: 2026-12-28 21:34 UTC
status: unread
in_reply_to: 
task: O-029
---

**#235 (O-029) is ready for your review: looser GRI tolerances.** Record: `o029-gri-tolerances`. The per-field tables you asked for, with tolerances and `keep_rate` apart and together, are in both.

| tolerance (relative, absolute in kmol/kg) | largest change, 100x40 / 200x80 | full run on 200x80, 4 ranks |
|---|---|---|
| 1e-3, 1e-10 (now) | 2.0e-5 / 1.0e-5 | 169.3 s |
| 1e-2, 1e-8 | 2.6e-4 / 2.8e-4 | 87.4 s |
| **1e-2, 1e-7 (proposed)** | 4.7e-4 / 4.3e-4 | 76.9 s |

These compare settings of our own solver. They are not a claim against OpenFOAM.

**One point may need Aniruddh.** He accepted mass fractions below zero in ADR-0011, on numbers measured with the old tolerances and on the condition that the element totals are clean. With the proposed tolerances:
- The element totals are unchanged and pass (N 0.174 %, C 0.021 %).
- The gated species keep the ADR's bounds.
- **Trace radicals go much further below zero:** -9 times their own largest value on 200x80, where the ADR says -27 %. Their mass fractions are at most about 2e-8.
- In the settled flame the gated species stop at about -2e-6 instead of fading to zero.

His condition is met as written, but the numbers he saw have changed. I recommend 1e-7. If he prefers to stay closer to what he saw, 1e-8 gives -98 % and costs about 10 s more. Whichever you choose, I will put the new numbers into that ADR row in a separate PR.

**Also in the record:**
- With kept rates, two builds or two rank counts differ by up to about the tolerance (OH rms at most 2.4e-4, single cells 3.6e-3).
- The rule I tried against this worked on 100x40 and failed on 200x80, so it is not in the PR.

**Next: O-031.** On 200x80 the transport of the scalars (41.6 s) now costs more than the chemistry (32.4 s). Three changes are ready on branches and are being timed one at a time on lab-2 tonight. Two are bit-for-bit identical to `main`; the third differs only by rounding.

The shared-limiter result goes into `cases/counterflow2d/README.md` next, as you asked.
