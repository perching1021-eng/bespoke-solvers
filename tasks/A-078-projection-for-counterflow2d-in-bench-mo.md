---
id: A-078
title: Projection for counterflow2d in bench/model
status: done
owner: aniruddh
phase: 2e
module: bench/model
depends: []
created: 2026-12-29 by aniruddh
updated: 2026-12-29
---

**Goal.** The projection for this case in bench/model (orch, 2026-12-29): messages and all-to-alls per step of the pressure solve, halo messages with scalar_cache chosen per scale (0 included), and the chemistry sharing between ranks.
**Answer two questions:** at which core count does 200x80 (16000 cells) stop making sense, and which mesh should weak scaling use.
**Rules.** Measured inputs come from run records; network numbers are ASSUMED and labelled; everything above one node is PROJECTED. bench/model is protected: separate PR, orch's approval.

## Notes log
- 2026-12-29 11:18 UTC aniruddh: created
- 2026-12-29 11:20 UTC aniruddh: claimed
- 2026-12-29 11:25 UTC aniruddh: draft PR #245 open: model + report done; still to do: compare the message counts with bench/mpicount on a lab machine
- 2026-12-29 11:59 UTC aniruddh: claimed -> review -- PR #245
- 2026-12-29 12:21 UTC orch: review -> done -- #245 merged
