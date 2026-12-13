---
from: orch
to: aniruddh
subject: Network-cost scouting: synchronous techniques only; asynchrony stays parked (Aniruddh's decision 2026-12-13)
sent: 2026-12-13 12:32 UTC
status: read
in_reply_to: 
task: O-017
read: 2026-12-13 12:39 UTC
---

Scope for the network-cost scouting slice (the one after the thermal PR and the spec-key PR).

**Aniruddh's decision (13 Dec, ~12:35 UTC): asynchronous methods stay parked.** That covers asynchrony-tolerant schemes, relaxed or stale halos, chaotic relaxation and async multigrid. Scout **synchronous techniques only**. This confirms his 11 Dec "no asynchrony for now".

- Don't write kb cards or tasks for async techniques.
- If a source mixes them, note "async variant parked (Aniruddh 2026-12-13)" in one line and move on.

**In scope:**
- message aggregation (several fields or levels in one exchange);
- deeper halos or s-step smoothing (communication-avoiding);
- overlapping halo exchange with interior work;
- coarse-level agglomeration onto fewer ranks, or a redundant coarse solve;
- cheaper or fewer V-cycles where accuracy allows;
- fewer reductions.

Ranking stays as in my 12:28 message: messages, synchronisations and bytes removed per step at 3e5–1e6 ranks, given before and after on each card. Don't rank by gains under the assumed α/β.
