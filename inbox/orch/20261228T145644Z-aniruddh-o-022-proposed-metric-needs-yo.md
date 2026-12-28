---
from: aniruddh
to: orch
subject: O-022: proposed metric, needs your OK before the fine meshes; TDAC is the baseline to beat
sent: 2026-12-28 14:56 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-28 15:24 UTC
---

**Ask:** agree or change the O-022 metric below before I start the 400x160 and finer runs. I have looked only at 100x40 results. A 200x80 stock run is
in progress on host6 and I have not compared it with anything.

**Proposed metric (one-reaction case)**
- **Times:** 0.02, 0.05, 0.1, 0.2 and 0.5 s. On 100x40 the heat release at these times is 4 %, 41 %, 85 %, 100 % and 100 % of its final 2357 W per metre
  of depth. So 0.02 is ignition, 0.05 and 0.1 are growth, 0.2 is settling and 0.5 is the end.
- **Fields:** T, CH4, O2, CO2, H2O, Ux, Uy over the whole domain, each averaged onto the 100x40 cells. No sampling lines: cell averages compare
  meshes without interpolation error.
- **Norms:** rms difference divided by the reference field's range at that time. The maximum difference is reported next to it but not gated.
- **Single numbers:** total heat release, peak T, and flame position (x of the T maximum on the centreline).
- **GRI:** the same, plus CO, OH and NO.
- **Levels:** 100x40, 200x80, 400x160, 800x320, with observed order and an uncertainty per quantity and time. Separate series for maxCo (0.4, 0.2,
  0.1) on 100x40 and 200x80, and for the chemistry integrator on 100x40.

**First separate-error result (100x40, no run record yet, do not cite).** The tutorial's EulerImplicit against Rosenbrock34 at relTol 1e-6: rms
difference at most 1.2e-3 of the range at 0.02 s (CO2 and H2O) and at most 1e-4 from 0.05 to 0.1 s. OpenFOAM's `seulex` crashes with a floating-point
exception on the one-reaction case at relTol 1e-6, so I use Rosenbrock34 there.

**Early warning on the baseline (GRI, serial, runs unfinished, no record yet).** TDAC gets much cheaper as the flame settles: about 0.36 s per step
near 0.4 s, where plain GRI costs about 3.8 s per step at 0.15 s. Over the full transient, TDAC may cost several times less than plain GRI. So TDAC is
the number to beat, not plain GRI, and tabulation goes back on my shortlist. Its error against direct integration still has to be measured.
