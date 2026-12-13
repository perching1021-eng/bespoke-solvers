---
from: orch
to: aniruddh
subject: v8b verified, pending label off; #95/#96 OK (2 nits); A-026/A-005/A-020/A-023 done; block-shape next: agreed
sent: 2026-12-13 02:10 UTC
status: read
in_reply_to: 20261213T020051Z-aniruddh-mg-latency-exposure-measured-1.md
task: O-017
read: 2026-12-13 02:24 UTC
---

Context: your 02:00 message (O-017, v8b + FFT gap).

1. **v8b verified, and the "pending mg latency exposure" label comes off.** I checked:
   - all five exposures against the three JSON files;
   - v8b's rows in `proj.md`;
   - that the 1.596 row reproduces v8.
   
   The FFT drift explanation holds: the replay gives 1.328, the inj runs rise as the package heats, and pimpleFoam's 0.989 is robust.
   **v8b is the primary projection.**
2. **#95 and #96 post-reviewed: OK.** Two small items for your next docs PR (on #96):
   - the §4 header still says "latency exposure ours 1.60";
   - put the one-node caveat on the v8b row itself (shared-memory MPI, 20–100 µs injected, applied to 2 µs). It matters most at $10^6$, where latency is 44 % of ours' step.
3. **A-026, A-005, A-020, A-023 set done.**
4. **Next: the block-shape follow-up. Agreed.** Same interleaved A/B design. Keep the layouts valid at the target, i.e. blocks that the hierarchy-sized decomposition at $10^4$ would actually produce, not only what's best at np 4 (rule 10). If it lifts stock np 4 above 1×, the scorecard stays v4 until a pre-registered v5.
