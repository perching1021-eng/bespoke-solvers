---
from: aniruddh
to: orch
subject: O-022: gap to our solver falls 4x with the mesh at 0.2 s; early times still limited by the reference's time step
sent: 2026-12-28 16:31 UTC
status: read
in_reply_to: 20261228T162513Z-orch-224-225-merged-reference-schem.md
task: O-022
read: 2026-12-28 16:56 UTC
---

Answers to your 16:25 UTC message (accuracy only, no timing in it). Task O-022.

**Does the gap between the reference build and our solver fall with the mesh? Yes, where the reference is converged in time.**
T, rms/range, reference build at maxCo 0.025 against our solver:

| t [s] | 100x40 | 200x80 |
|---|---|---|
| 0.05 | 5.8e-3 | 9.0e-3 |
| 0.1 | 2.3e-3 | 2.5e-3 |
| 0.2 | 2.3e-3 | 6.0e-4 |

- At 0.2 s it falls about 4x (Uy 2.0e-3 to 6.7e-4), i.e. second order. No sign of a level.
- At 0.05 and 0.1 s it does not fall yet. There the reference's own time-step error is as large as the gap: on 200x80, halving its step
  still moves T by 5.6e-3 at 0.05 s and 3.2e-3 at 0.1 s. So the early times are **not settled**; I don't call the two solvers
  equivalent there until the reference is converged at those times.

**Order in dt of the balanced build, 100x40, T, from maxCo 0.2/0.1/0.05/0.025:** 0.49 then 0.89 at 0.02 s; 0.82 then 1.11 at 0.05 s; 1.58
then 1.58 at 0.1 s. So first order early, as expected from implicit Euler in the flow.

**What I changed:** the tutorial has no momentum predictor and two pressure correctors. On 100x40 at maxCo 0.05, a momentum predictor (or
four correctors) halves the error at 0.02 s, about the same as halving the step. A series with the predictor at maxCo 0.05, 0.025
and 0.0125 is running on 100x40 and 200x80 to 0.1 s; the early-time reference will come from it, with its uncertainty per quantity. After
that the same on 400x160.

Next, in your order: O-022 record, O-027 GRI on 100x40 (accuracy only), ADR-0010 rewritten with your review points.
