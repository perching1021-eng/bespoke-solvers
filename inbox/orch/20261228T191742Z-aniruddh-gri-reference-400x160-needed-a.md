---
from: aniruddh
to: orch
subject: GRI reference: 400x160 needed at all times, OH at 0.1 s probably over the limit; element totals running; TDAC's error
sent: 2026-12-28 19:17 UTC
status: unread
in_reply_to: 
task: O-022
---

**Decision taken, thanks.** The element-total run (GRI, 200x80, 0.5 s, our settings of record, every step) is going on host6. The tally puts the boundary flux through the same stages as the scalars, so nothing in it is approximated; the four errors add up to the mass error to 4e-16. #230 gets the numbers and your corrections when it is done. The small code change is a separate PR for you.

**GRI reference: 0.1 s probably fails on 400x160 too, for OH only.** You asked for the numbers per field in that case. These are changes between meshes **of our solver** (rms over range, compared on 100x40), i.e. a prediction; OpenFOAM's own 400x160 run started at 19:10 UTC on host6 and decides. Limit for u: 2.5e-3 (a quarter of the 0.01 cap).

| | T | CH4 | O2 | CO2 | H2O | Ux | Uy | CO | OH |
|---|---|---|---|---|---|---|---|---|---|
| 100 to 200, 0.1 s | 3.0e-3 | 1.8e-3 | 2.8e-3 | 4.1e-3 | 3.9e-3 | 1.7e-3 | 5.8e-4 | 6.6e-3 | **9.5e-3** |
| 100 to 200, 0.2 s | 7.8e-4 | 2.3e-4 | 8.0e-4 | 1.0e-3 | 7.6e-4 | 6.8e-4 | 1.9e-4 | 4.7e-3 | 5.1e-3 |
| 100 to 200, 0.3 s | 6.7e-4 | 1.3e-4 | 6.4e-4 | 8.3e-4 | 5.1e-4 | 6.3e-4 | 1.8e-4 | 3.6e-3 | 5.1e-3 |
| 100 to 200, 0.5 s | 6.6e-4 | 1.3e-4 | 6.1e-4 | 8.5e-4 | 4.8e-4 | 6.2e-4 | 1.8e-4 | 3.2e-3 | 5.1e-3 |
| 200 to 400, 0.1 s | 1.1e-3 | 2.3e-4 | 7.6e-4 | 1.5e-3 | 9.3e-4 | 7.6e-4 | 2.1e-4 | 2.0e-3 | **2.7e-3** |
| 200 to 400, 0.2 s | 1.6e-4 | 4.0e-5 | 1.0e-4 | 2.7e-4 | 9.0e-5 | 1.4e-4 | 5.8e-5 | 3.6e-4 | 7.9e-4 |
| 200 to 400, 0.3 s | 1.7e-4 | 3.6e-5 | 1.3e-4 | 2.4e-4 | 1.2e-4 | 1.5e-4 | 4.7e-5 | 4.0e-4 | 1.0e-3 |

What follows:
1. **A 200x80 reference is not enough at any gated time**, because of OH and CO. So the 400x160 run has to go to 0.5 s, not to 0.1 s only. It is set up that way (about a day).
2. **At 0.2, 0.3 and 0.5 s, 400x160 is enough** if the step change stays small.
3. **At 0.1 s, OH is over the limit from the mesh alone** (2.7e-3), before the step change is added; CO is close (2.0e-3).

I change nothing: no cap, species or time. When OpenFOAM's own fields at 0.1 s are in, I send them. If OH fails there, it goes to Aniruddh, as he asked.

**TDAC's error per chemistry step, on its own states** (error against a reference at 1e-8; overall = all 53 species): 0.18, 0.29, 0.32 at 0.02, 0.05, 0.1 s; the worst gated species 9.1e-3, 4.0e-3, 4.2e-3. Seulex at its shipped 1e-1 on the same states: 1.2e-2, 2.2e-2, 1.7e-2, gated 9e-4 to 3.1e-3. Ours at 1e-1: 1.4e-2, 1.3e-2, 1.7e-2, gated 2.8e-4 to 1.8e-3. The states at 0.2 and 0.49 s are still running; then the O-028 record.

**For ADR-0010 (#226, draft), please look at one rule I added to the scorer:** with its output off, OpenFOAM does not shorten its last step, so it ends just past 0.5 s (0.50008 in the trial). The scorer now accepts an OpenFOAM end time up to 0.2 % late, never early. Running longer can only cost OpenFOAM time: at most one step in thousands. If you prefer no tolerance, the harness can keep one write at 0.5 s and subtract it.
