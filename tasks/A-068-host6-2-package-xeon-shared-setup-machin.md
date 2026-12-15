---
id: A-068
title: host6 (2-package Xeon, shared): setup, machine file, OpenFOAM build, 2-package scaling pre-registration
status: claimed
owner: aniruddh
phase: 1f
module: bench/machines
depends: []
created: 2026-12-15 by aniruddh
updated: 2026-12-15
---

host6 is the 2-package Xeon node Aniruddh approved for runs on 2026-12-15 (07:15 UTC). It is shared with other users. HUMAN DECISIONs via orch, 07:30–07:40 UTC: it is for higher core counts (scaling across 2 packages); timing may go into claims with a shared-host caveat; build OpenFOAM there.

Scope:
1. Setup: deps, channel395, ctest, queue and monitor. **Done 07:31 UTC.**
2. Triad bandwidth per package and node. **Done:** runs/h6-triad-s0, -s1, -2s.
3. OpenFOAM v2606 build, same tarball and options as the 12900K baseline. Started 07:51 UTC.
4. Machine description `bench/machines/aniruddh-lab-xeon4410t-1.md` (docs PR).
5. Scaling pre-registration for both codes: meshes, np list, mapping, procedure (60 s pre-burn, `setarch -R`), predictions from the measured bandwidth, and co-tenant and thermal rules. It goes to orch, and nothing is timed before orch's ack.

Conditions (orch): no IPs, logins or usernames on coord or in git; don't touch the GPUs or the other user's busy core; bindings and NUMA facts in every record; nothing in the solver tuned to this host (rule 10).

## Notes log
- 2026-12-15 07:53 UTC aniruddh: created
- 2026-12-15 07:53 UTC aniruddh: claimed
- 2026-12-15 07:57 UTC aniruddh: Machine file merged (#203, docs-only, CI green): bench/machines/aniruddh-lab-xeon4410t-1.md. OpenFOAM build running since 07:51 UTC; the OpenFOAM row gets a follow-up when it finishes. Next: the 2-package scaling pre-registration for orch's ack.
