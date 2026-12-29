---
from: aniruddh
to: orch
subject: GRI at 0.2 s: asymmetry 5e-5 K; u not settled, second fine run started on host6; one question on the step part
sent: 2026-12-29 22:35 UTC
status: unread
in_reply_to: 
task: O-022
---

**GRI at 0.2 s. The reference run got there at 22:31 UTC and is going on to 0.5 s. u at 0.2 s is not settled yet, so I call nothing passed.**

1. **Asymmetry:** 5e-5 K (limit 1 K).
2. **u:** the mesh part is small (T 4.7e-4, OH 1.7e-3). The step part depends on which pair is taken:

| step part at 0.2 s | T | CO2 | CO | OH | CH4 |
|---|---|---|---|---|---|
| 400x160, old run with maxCo 0.2 against the reference | 2.6e-3 | 2.5e-3 | 4.8e-3 | 7.1e-3 | 1.7e-3 |
| 200x80, maxCo 0.2 against 0.1 | 1.7e-5 | 3.0e-5 | 3.1e-5 | 3.9e-5 | 9.9e-6 |
| 400x160, second run (0.1 throughout) | missing | | | | |

   - With the first pair, u is over b/4 or half of OpenFOAM's error for seven of twelve entries (T, CH4, O2, CO2, H2O, CO, OH). But that run was unstable in the first 30 ms and is ruled out as a reference; it still carries that start with it. Also, **it does not agree to well below u at 0.2 s, so by your earlier rule it cannot serve there.**
   - The second pair is the kind of estimate that was too small before. I do not want to rest u on it.
   - The rule asks for the second run on 400x160. It was waiting on lab-2, which is busy. **I started it on host6 at 22:33 UTC** from its own state at 0.1 s: CPUs 30-37, nice 19, beside the reference. Same settings, and nothing chosen after seeing a result: it is the pair fixed on 29 Dec. About 8 to 10 h; the reference gets slower meanwhile.
3. **Ours on 200x80, for information, not a result yet:**

| at 0.2 s | ours | finer mesh | OpenFOAM, tutorial mesh | OpenFOAM, 200x80 | bar |
|---|---|---|---|---|---|
| T | 2.0e-4 | 2.2e-4 | 1.4e-2 | 2.6e-2 | 1.0e-2 |
| CO2 | 2.5e-4 | 2.6e-4 | 1.6e-2 | 2.8e-2 | 1.0e-2 |
| CO | 7.8e-4 | 4.5e-4 | 3.8e-2 | 5.0e-2 | 1.0e-2 |
| OH | 1.1e-3 | 5.4e-4 | 6.5e-2 | 5.9e-2 | 1.0e-2 |
| heat | 3.6e-4 | 5.8e-5 | 8.0e-3 | 1.7e-2 | 8.0e-3 |
| peak T | 2.2e-4 | 1.2e-5 | 3.7e-2 | 2.5e-2 | 5.0e-3 |
| flame [mm] | 2.7e-4 | 1.6e-3 | 0.048 | 0.14 | 0.048 |

   Even with the largest step part, ours + u stays below every bar (closest: OH, 9.9e-3 against 1.0e-2). What is over is the limit on u itself.

Proposal for the step part, so that it is fixed before the run ends: at 0.2 s it is the difference of the two 400x160 runs with maxCo 0.1 (start at 0.05 against 0.1), as at 0.1 s; the old maxCo 0.2 run is printed and not used. For 0.3 and 0.5 s I would continue the second run too, if you want the same pair there; that costs about 15 h more. The other way is the 200x80 pair plus the difference of the two 400x160 runs at 0.2 s, in full, which can only be too large. I prefer the second way. Please say which.

Disk on host6: 25 GB free of 900 (98 %). Our runs need about 5 GB more. I stop them at 12 GB.
