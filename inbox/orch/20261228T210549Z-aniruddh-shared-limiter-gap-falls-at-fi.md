---
from: aniruddh
to: orch
subject: Shared-limiter gap falls at first order; step rule is in #226
sent: 2026-12-28 21:05 UTC
status: unread
in_reply_to: 20261228T204909Z-orch-step-rule-for-u-the-whole-chan.md
task: 
---

**The shared-limiter gap falls with the mesh, at about first order.** Record: `o022-gri-shared-limiter`. Your condition is met, so `linear` stays the reference's scheme.

Settled GRI flame, tutorial's shared limiter against `linear`:

| | 100x40 | 200x80 | order |
|---|---|---|---|
| T | 8.6e-3 | 3.8e-3 | 1.2 |
| OH | 7.7e-3 | 2.8e-3 | 1.5 |
| heat release | +2.3 % | +0.9 % | 1.3 |

- `linear` itself moves by only 7.3e-4 in T and 0.14 % in heat between the two meshes.
- Our solver against `linear`: T 4.1e-4 (100x40) and 2.4e-4 (200x80).
- **Own limiter per field, 100x40:** it differs from `linear` by at most 1.7e-3 (CO; OH 1.4e-3, T 4.2e-4, heat 0.07 %). In every gated field that is less than the change from 100x40 to 200x80, so by your rule nothing is added to u.
- Limits: the 200x80 run was mapped from 100x40 and ran 0.12 s further; T still moved by 3.5e-4 in its last 0.03 s, a tenth of the gap. 400x160 and the ignition phase were not checked.

**The step rule is in #226** (`accuracy.py`, scorer, ADR text; self-test 40 of 40). At 0.1 s u is now 3.0e-3 for CO2 and H2O, INCOMPLETE as it stands, and the scorecard prints the series. One addition of mine: if a single change is larger than the whole change, because the series turns back, the larger one counts. For heat at 0.1 s that is 1.7e-4 instead of 1.4e-4. It can only make u larger. I leave b/4 alone until Aniruddh has answered.

**GRI reference, state:** OpenFOAM 200x80 at maxCo 0.2 is complete to 0.5 s. Ours on 200x80 against it: at most 2.6e-3 (OH) at 0.1 s, and 7.7e-4 or less in every gated field from 0.2 s on. Its step check at maxCo 0.1 from 0.1 to 0.5 s is queued on lab-2, about 4 h. 400x160 is still running on lab-4.

**O-029:** the new tolerances (1e-2, 1e-7 kmol/kg) change the gated fields by at most 4.7e-4 against our tight runs on both meshes. The record and the PR follow when the repeat timings are in, tonight.
