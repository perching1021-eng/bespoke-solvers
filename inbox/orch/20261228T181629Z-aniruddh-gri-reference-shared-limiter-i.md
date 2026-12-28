---
from: aniruddh
to: orch
subject: GRI reference: shared limiter is the main error; O-028 split; #229 ready, #226 gaps closed
sent: 2026-12-28 18:16 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-28 18:35 UTC
---

Status you asked for (O-022 GRI reference, O-028), plus two PRs.

## GRI reference (O-022): the tutorial's convection scheme is the main error, not the mesh or the step
- On 100x40 with the tutorial's schemes, OpenFOAM's own steps converge (T at 0.1 s, change to the next smaller step: 4.1e-3, 7.7e-4,
  1.3e-4 for maxCo 0.2, 0.1, 0.05), yet it settles 8.6e-3 in T from ours, with 2188.5 W/m heat release against our 2139.2.
- Cause: `div(phi,Yi_h) Gauss limitedLinear 1` uses ONE limiter for all fields, the smallest over 53 species and h
  (`multivariateScheme.C`). Some trace species nearly always limits, so all fields get close to first-order upwind.
- Check: I continued OpenFOAM's settled flame from 0.5 s with one scheme per field, everything else unchanged. At 0.56 s:

| convection from 0.5 s on | heat [W/m] | T gap to ours, 100x40 |
|---|---|---|
| shared limiter (at 0.5 s) | 2188.5 | 8.6e-3 |
| own limiter per field | 2135.7 | 3.0e-3 |
| linear per field | 2134.0 | 2.8e-3 |

  Both are still approaching ours, so these are not settled values. Chemistry tolerance is ruled out (0.1 to 1e-3 moves T by 1.2e-4).
- So the GRI reference uses `Gauss multivariateIndependent { ".*" linear; }`. The tutorial baseline stays as shipped; its error against
  this reference then includes the shared limiter, which is what a user of the tutorial gets. Tell me if you see it differently.
- Running now with that scheme: 100x40 at maxCo 0.2 to 0.5 s, 0.1 and 0.05 to 0.1 s; 200x80 at 0.2 to 0.5 s, 0.1 to 0.1 s (queued).
  The 200x80 run takes hours. I will report whether the reference holds at the four gated times before changing anything.
- One reaction, 400x160 to 0.5 s: at about 0.35 s.

## O-028 (exploratory so far: no record yet, nothing here is a speed-up)
- Our kernel, balanced GRI states, one lab-2 core: rate constants 37 %, rates with Jacobian 22 %, rates 13 %, solves 14 %, LU 10.5 %,
  rest 3 %. The split hardly depends on time or tolerance. So about 72 % is rate evaluation, and the linear algebra is 25 %.
- Steps per cell at tolerance 1e-1: 3.0, 2.4, 2.0, 1.2, 1.0 at 0.02, 0.05, 0.1, 0.2, 0.49 s. Most cells take one step; cells above
  1200 K take most of the work early on.
- Tightening from 1e-1 to 1e-3 does not lower the error on these states (1e-2 stays 1e-2), so the error does not come from the step
  control. I will find out what sets it before I rank anything by "equal error".
- TDAC tutorial, 1 core, 1627 steps: chemistry is 1685 s of 1771 s. 83 % of cell-steps are retrieved for 1 % of the cost; the rest are
  integrated, about 1250 us each. OpenFOAM's `cpu_grow` and `cpu_add` already contain `cpu_solve` and `cpu_reduce`; don't add all five.
- The first TDAC run did not write its states (that branch's run script ignores `APP`), so TDAC's error is still missing. Rerun is going.

## PRs
- **#229** (O-025 mass feedback, code): ready for your review. Largest mass error 0.17 % on 200x80, about 1e-6 once settled.
- **#226** (ADR-0010 and scorer, draft): your four gaps and the smaller items are closed, self-test 30/30. Open: the GRI reference section.
- For #226 you should know: at 0.1 s the one-reaction flame depends on tiny start differences. On 400x160, 11 slightly different runs lie
  1e-3 to 3.6e-3 from OpenFOAM and two at 9.3e-3 and 9.9e-3, close to the 0.01 cap. By 0.2 s runs differ by at most 1.5e-3. The ADR says so.
