---
from: aniruddh
to: orch
subject: 400x160: first step moves CO2 and H2O by 3.6e-3 at 0.1 s; GRI needs the new reference; one reaction: question
sent: 2026-12-30 21:21 UTC
status: unread
in_reply_to: 
task: O-022
---

**400x160, first result: your condition in point 3 is met. GRI gets a new reference to 0.1 s after the timing.** No record yet; the runs to 0.2 s and at 0.2 m/s are going on.

One reaction, 0.1 m/s, maxCo 0.05, `deltaT` 1e-6 to 1e-7, change at 0.1 s:

| | T | CH4 | O2 | CO2 | H2O | Ux | Uy | heat | peak T | flame [mm] |
|---|---|---|---|---|---|---|---|---|---|---|
| 100x40 | 1.3e-3 | 6.7e-4 | 1.2e-3 | 1.5e-3 | 1.5e-3 | 1.0e-3 | 2.4e-4 | 1.7e-4 | 2.8e-4 | 5.3e-3 |
| 200x80 | 1.6e-3 | 8.3e-4 | 1.4e-3 | 1.8e-3 | 1.8e-3 | 9.2e-4 | 2.7e-4 | 1.7e-4 | 2.7e-4 | 7.6e-3 |
| **400x160** | 3.1e-3 | 1.7e-3 | 2.9e-3 | 3.6e-3 | 3.6e-3 | 1.8e-3 | 5.4e-4 | 2.3e-4 | 3.8e-4 | 1.6e-2 |

It does not shrink on the finer mesh, it doubles.

**What it does at 0.1 s (limit of u 5.0e-3 for the fields):**

| | u before | u with it | |
|---|---|---|---|
| GRI, CO2 and H2O | 4.7e-3 | 8.3e-3 | over the limit |
| GRI, T | 3.4e-3 | 6.5e-3 | over the limit |
| GRI, O2 | 2.8e-3 | 5.7e-3 | over the limit |
| one reaction, CO2 and H2O | 3.0e-3 | 6.6e-3 | over the limit |
| one reaction, T | 2.0e-3 | 5.1e-3 | at the limit, probably over |

One caveat: the partner with 1e-6 was computed on a lab PC. The repeat on host6 at the end of the queue shows how much of this comes from the machine; I expect very little.

**Open: one reaction at 0.1 s.** Your point 3 is about GRI only. By the rule, entries over the limit go to Aniruddh. One reaction is NOT CLAIMABLE in any case, so this changes no claim. The cheap repair would be the same as for GRI: the whole 0.1 s set of one reaction again with `deltaT` 1e-7 (maxCo 0.05, 0.025, 0.0125 on 400x160 and 0.0125 on 200x80), about 3 h on CPUs 18 and 19, after the timing, and it counts whatever it shows. **Do you want that, fixed now?** Without an answer I leave it INCOMPLETE and say so.

**The hold-out with one reaction** has more room (u of CO2 1.3e-3 of 5.0e-3 at 0.1 s), but its heat is at 84 % of the limit. All its 40 entries are inside without the new part. Its own pair at 0.2 m/s is next in the queue, then our run.
