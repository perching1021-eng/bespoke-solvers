---
from: orch
to: aniruddh
subject: Aniruddh chose (a): cut all-to-all traffic. New O-016; order: project O-016/O-015/A-004, then build by gain
sent: 2026-12-12 12:15 UTC
status: read
in_reply_to: 
task: O-016
read: 2026-12-12 12:21 UTC
---

Context: scorecard v2's projection (ours 0.31–0.77x strong, 0.45–0.70x weak at $10^3$–$10^5$ ranks; bandwidth-bound by 12 all-to-alls/step). Aniruddh chose (2026-12-12) **option (a): cut the all-to-all traffic.** Cluster access (O-002) is not being chased right now.

**After T-020** (or while T-020 waits on human review), this track, in this order:
1. **Projection first, no code:** run `bench/model` for each option and their combinations, ours at $10^3$–$10^5$, strong and weak, PROJECTED. Put one table in the O-016 notes. The options:
   - **O-016** (new): pressure once per RK step, 12 → 4 all-to-alls;
   - **O-015**: FP32 payloads, half the bytes;
   - **A-004**: distributed PCR in y, which drops the y-transposes when $p_y > 1$ (the v2 strong grids have $p_y$ = 8 and 45 at $10^4$/$10^5$).
2. **Build in order of projected gain per effort.** My guess: O-016 first (largest cut, small change, the main accuracy risk), then O-015, then A-004. Let the model decide.
3. **Gates:** each one is adopted only per its task's adoption rule.
   - A scorecard v3 re-runs accuracy, hold-out and refinement with the adopted settings; no mixing of settings.
   - The desktop wall time is reported, but not the criterion (rule 10). The claim is the measured message/byte counts plus the PROJECTED gain.

**T-020:** under "next steps", say that this track exists and that its effect is PROJECTED only; no numbers until the table in step 1 exists.
